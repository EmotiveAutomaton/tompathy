"""Fit anonymous speech maps without opening partner responses or distillation scores."""

import hashlib

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r49_studio import TESS_LIST, readcols
from r49_ticks import identify, partition
from r49_units import source
from r50_diagnostics import signed
from r50_dual_input import progress
from r50_fit import clips, draw, transform, verify_bank
from r50_lock import seed
from r50_search import METHODS, search
from r50_speech import receipt
from scipy.special import softmax

K = (10, 13)
TRANSFER = ("C3b", "crema", "speech")
STEPS = 32


def windowed(x, s):
    """One independent source window at a time. No recording-wide mean."""
    assert s in (2, 3)
    out = np.empty_like(x)
    for a in range(0, len(x), STEPS):
        block = x[a : a + STEPS]
        if s == 2:
            out[a : a + STEPS] = block - block.mean(0, keepdims=True)
        else:
            out[a] = 0
            out[a + 1 : a + STEPS] = np.diff(block, axis=0)
    return out


def fixtures():
    x = np.random.default_rng(23).normal(size=(71, 21))
    for s in (2, 3):
        y = x.copy()
        y[32:] += np.arange(len(y) - 32)[:, None]
        np.testing.assert_array_equal(windowed(x, s)[:32], windowed(y, s)[:32])
        np.testing.assert_array_equal(windowed(x, s)[:64], windowed(x[:64], s))
        assert np.isfinite(windowed(x[:1], s)).all()
    script = np.arange(200) % 10
    v = np.eye(10)[script]
    tr = np.arange(200) < 100
    assert abs(leakage(v, script, tr, ~tr) - 1) < 1e-12


def samples(bank, table, role, key, check):
    picks = draw(table, role, key)
    signal = []
    split = []
    for i, raw in clips(bank, picks, check):
        for a in picks[i]:
            start = a // STEPS * STEPS
            window = raw[start : start + STEPS]
            piece = slice(a - start, a - start + 4)
            s2, s3 = [windowed(window[:, :6144], s)[piece] for s in (2, 3)]
            ff = raw[a : a + 4, 6148:6151]
            split.extend([len(signal)] * len(ff))
            signal.append((s2, s3, ff))
    parts = np.asarray(split)
    a, b, ff = [np.vstack(u) for u in zip(*signal, strict=True)]
    return {
        s: {"low": x[:, :3072], "high": x[:, 3072:], "form": ff, "part": parts}
        for s, x in ((2, a), (3, b))
    }


def fit_maps(train, tune, key, check):
    center, matrix, error = transform(train, key, check)
    x = (train["low"] - center) @ matrix
    z = (tune["low"] - center) @ matrix
    model = {"center": center, "matrix": matrix, "error": error}
    scores = []
    for k in K:
        eligible = {(k, name) for name in METHODS if name != "dtm-persistence"}
        best, mu, scale, grid = search(
            x,
            train["part"],
            np.linalg.norm(x, axis=1),
            z,
            np.random.default_rng(seed(key + ":selection")),
            check,
            retain=eligible,
        )
        if best is None:
            return None
        assert len(grid) == 9 and len(best[2]) == k
        if "mu" in model:
            assert np.array_equal(mu, model["mu"]) and np.array_equal(
                scale, model["scale"]
            )
        model.update(mu=mu, scale=scale)
        model[f"rays{k}"] = best[2]
        model[f"method{k}"] = best[1]
        scores.append(float(best[0]))
    model["tuneScore"] = float(np.mean(scores))
    return model


def project(raw, s, model):
    x = windowed(raw[:, :3072], s)
    z = ((x - model["center"]) @ model["matrix"] - model["mu"]) / model["scale"]
    return [softmax(z @ model[f"rays{k}"].T, axis=1) for k in K]


def leakage(values, script, train, held):
    assert train.any() and held.any() and not (train & held).any()
    means = values[train].mean(0)
    centers = np.tile(means, (int(script.max() + 1), 1))
    for label in np.unique(script[train]):
        centers[label] = values[train & (script == label)].mean(0)
    null = np.sum((values[held] - means) ** 2)
    assert null > 0 and set(script[held]) <= set(script[train])
    return float(1 - np.sum((values[held] - centers[script[held]]) ** 2) / null)


def tess(bank, extract):
    path = source() / "tess-e8h2mf/wav_manifest.csv"
    assert lane.pin(path) == TESS_LIST
    records = readcols(path, ["word", "member", "sha256"])
    prefix = extract["operator"] + extract["weights"] + "tess"
    assert len(records) == len(bank[2]) == 2800
    assert all(
        hashlib.sha256((prefix + a["sha256"] + a["member"]).encode()).hexdigest()
        == b[0]
        for a, b in zip(records, bank[2], strict=True)
    )
    good = np.array([i for i, r in enumerate(bank[2]) if r[2] >= 4000])
    words = np.unique(
        [records[i]["word"].casefold() for i in good], return_inverse=True
    )[1]
    train = np.zeros(len(words), bool)
    rng = np.random.default_rng(seed("TP293:tess:repetitions"))
    assert len(set(words)) == 200
    for k in np.unique(words):
        ix = rng.permutation(np.flatnonzero(words == k))
        assert len(ix) >= 2
        train[ix[: len(ix) // 2]] = True
    return good, words, train


def carrier(bank, ix, script, train, held, s, model, check):
    locate = {int(k): i for i, k in enumerate(ix)}
    reps = [np.full((len(ix), k * 3), np.nan) for k in K]
    for idx, raw in clips(bank, locate, check):
        pos = locate[idx]
        if not (train[pos] or held[pos]):
            continue
        for dest, a in zip(reps, project(raw, s, model), strict=True):
            dest[pos] = np.r_[a.mean(0), a.max(0), a[-1]]
    assert all(np.isfinite(v[train | held]).all() for v in reps)
    return [leakage(v, script, train, held) for v in reps]


def screen(studios, banks, fold, s, model, check, outer):
    result = {}
    for tag in TRANSFER:
        tab = studios[tag]
        fit = (tab.folds != fold) & (tab.folds != (fold + 1) % 5)
        test = tab.folds == (fold if outer else (fold + 1) % 5)
        assert not np.intersect1d(tab.groups[fit], tab.groups[test]).size
        result[tag] = carrier(
            banks[tag], tab.rows, tab.scripts, fit, test, s, model, check
        )
    return result


def maximum(leaks):
    return float(np.max(list(leaks.values())))


def choose(bank, table, studios, banks, external, fold, check):
    fit, tune, test = partition(table, fold)
    assert np.all(table.folds[fit] != fold) and not (test & (fit | tune)).any()
    key = f"TP293:continuous:{fold}"
    x = samples(bank, table, fit, key + ":fit", check)
    z = samples(bank, table, tune, key + ":tune", check)
    eligible = []
    record = {
        "fold": fold,
        "roles": [len(np.unique(table.groups[p])) for p in (fit, tune, test)],
        "inner": {},
    }
    for s in (2, 3):
        model = fit_maps(x[s], z[s], key + f":S{s}", check)
        if model is None:
            record["inner"][str(s)] = None
            continue
        inner = screen(studios, banks, fold, s, model, check, False)
        record["inner"][str(s)] = {
            "leaks": inner,
            "score": model["tuneScore"],
            "error": model["error"],
        }
        if maximum(inner) < 0.15:
            eligible.append((model["tuneScore"], -s, model))
    if not eligible:
        return {**record, "passed": False, "selected": None}, None
    _, negative, best = max(eligible)
    s = -negative
    external_rows, words, training = external
    held = screen(studios, banks, fold, s, best, check, True)
    held["tess"] = carrier(
        banks["tess"], external_rows, words, training, ~training, s, best, check
    )
    return {**record, "held": held, "selected": s, "passed": maximum(held) < 0.15}, best


def represent(bank, keys, idx, closed, model, s, check):
    """The two clocks use distinct arrays. No turn label or raw audio."""
    side = {}
    for n, clip in enumerate(keys[:, 0]):
        side.setdefault(int(clip), []).append(n)
    where = np.full(len(keys), -1, dtype=int)
    where[idx] = np.arange(len(idx))
    result = {}
    for k in K:
        result[f"target{k}"] = np.full((len(keys), k + 1), np.nan)
        result[f"prefix{k}"] = np.full((len(idx), 2 * k + 1), np.nan)
    for i, raw in clips(bank, side, check):
        paths = project(raw, s, model)
        for n in side[i]:
            _, _, a, b = keys[n]
            assert 0 <= a < b <= len(raw)
            for k, p in zip(K, paths, strict=True):
                group = p[a:b]
                labels = group.argmax(1)
                changes = np.count_nonzero(np.diff(labels)) / max(1, len(group) - 1)
                result[f"target{k}"][n] = np.r_[group.mean(0), changes]
                if where[n] < 0:
                    continue
                stop = closed[n]
                assert a < stop <= b and (
                    stop % STEPS == 0
                    or stop == len(raw)
                    and len(raw) * 4000 == bank[2][i][2]
                )
                short = p[a:stop]
                count = np.count_nonzero(np.diff(short.argmax(1)))
                result[f"prefix{k}"][where[n]] = np.r_[
                    short.max(0), short[-1], count / max(1, len(short) - 1)
                ]
    for v in result.values():
        assert np.isfinite(v).all() and v.min() >= 0 and v.max() <= 1 + 1e-10
    return result


def run(root, out, check):
    check()
    fixtures()
    audit = lane.read(root / "jan01a-w14-audit.json")
    parent = signed(root, 14, "TP293-dual", audit["receipt"])
    assert audit["checked"] == 51 and not parent["outcomeRead"]
    path = root / "jan01a-w14/aligned.npz"
    assert lane.pin(path) == parent["manifest"]
    with np.load(path, allow_pickle=False) as saved:
        keys, idx, closed, g, f = [
            saved[k] for k in ("keys", "eligible", "closed", "groups", "folds")
        ]
    progress(out, "signed quarter bank", 0, 5)
    old = root.parents[1] / "r49/dec30a"
    studios, banks, meta, bank_pin = verify_bank(root, check)
    bank = banks["seamless"]
    table = identify(
        old, "seamless", bank[2], receipt(old, "TP287-infoloss-audit"), check
    )
    table.validate()
    assign = dict(
        zip(
            map(int, table.rows),
            zip(table.groups, table.folds, strict=True),
            strict=True,
        )
    )
    assert np.array_equal(np.array([assign[i] for i in keys[:, 0]]), np.c_[g, f])
    assert len(set(g)) == 27 and len(set(g[idx])) == 26
    external = tess(banks["tess"], receipt(old, "TP287-extract"))
    rows = []
    teachers = []
    for j in range(5):
        progress(out, "inner selection and transfer", j, 5)
        rec, model = choose(bank, table, studios, banks, external, j, check)
        if model is not None:
            path = out / f"map-{j}.npz"
            batchwrite(path, **model, selected=rec["selected"])
            rec["pin"] = lane.pin(path)
        lane.write(out / f"selection-{j}.json", rec)
        rows.append(rec)
    success = all(row["passed"] for row in rows)
    if success:
        for j, row in enumerate(rows):
            progress(out, "closed windows and offline targets", j, 5)
            path = out / f"map-{j}.npz"
            assert lane.pin(path) == row["pin"]
            with np.load(path, allow_pickle=False) as z:
                model = {k: z[k] for k in z.files}
            values = represent(bank, keys, idx, closed, model, row["selected"], check)
            dest = out / f"teacher-{j}.npz"
            batchwrite(dest, **values)
            teachers.append(lane.pin(dest))
    progress(out, "transfer disposition", 5, 5)
    return {
        "source": audit["receipt"],
        "bank": bank_pin,
        "chain": meta["chain"],
        "folds": rows,
        "qualified": success,
        "projections": teachers,
        "timing": len(idx),
        "texts": len(keys),
        "external": len(external[0]),
        "routes": "continuous",
        "outcomeRead": False,
        "live": False,
    }
