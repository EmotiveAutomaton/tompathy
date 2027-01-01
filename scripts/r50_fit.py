"""TP292 training-only fits, full unselected outer clocks, workstation CPU."""

import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r49_cones import InsufficientPanel
from r49_scrub import assign
from r49_ticks import Population, identify, partition
from r50_lock import seed
from r50_search import search
from r50_speech import ORDER, receipt
from sklearn.covariance import LedoitWolf
from sklearn.utils.extmath import randomized_svd


def basis(a, width, purpose):
    if min(a.shape) <= width:
        raise InsufficientPanel("too few rows for temporal reduction")
    _, _, vt = randomized_svd(
        a, n_components=width, n_iter=3, random_state=seed(purpose) % (2**32)
    )
    return vt.T.astype(float)


def transform(train, purpose, check):
    """Oblique upper-layer + formant erasure. Return the reusable affine map."""
    lo, hi, raw = (np.asarray(train[k], float) for k in ("low", "high", "form"))
    if (
        len(lo) != len(hi)
        or raw.shape != (len(lo), 3)
        or not all(np.isfinite(v).all() for v in (lo, hi, raw))
    ):
        raise ValueError("invalid signed frame matrix")
    form = raw.copy()
    for j in range(3):
        ok = form[:, j] > 0
        if not ok.any():
            raise InsufficientPanel("missing training formant")
        form[~ok, j] = np.median(form[ok, j])
    check()
    center = lo.mean(0)
    x = lo - center
    y = hi - hi.mean(0)
    lower = basis(x, 128, purpose + ":lower")
    check()
    high = basis(y, 32, purpose + ":upper")
    check()
    low = x @ lower
    nuisance = np.column_stack((y @ high, form))
    nuisance -= nuisance.mean(0)
    nuisance /= nuisance.std(0).clip(1e-8)
    cross = low.T @ nuisance / len(low)
    metric = LedoitWolf(assume_centered=True).fit(low).covariance_
    if np.linalg.matrix_rank(metric) < len(metric):
        raise InsufficientPanel("singular training metric")
    dual = np.linalg.solve(metric, cross)
    projection = (
        np.eye(128) - dual @ np.linalg.pinv(cross.T @ dual, rcond=1e-12) @ cross.T
    )
    residual = low @ projection
    # No division by singular values or ZCA. Fit only the training residual span.
    axes = basis(residual, 20, purpose + ":residual")
    matrix = lower @ projection @ axes
    final = x @ matrix
    if np.linalg.matrix_rank(final) < 20:
        raise InsufficientPanel("insufficient residual dimension")
    error = float(np.max(np.abs(final.T @ nuisance / len(final))))
    if not np.isfinite(error) or error >= 1e-6:
        raise ValueError("training erasure failed its covariance check")
    return center, matrix, error


def identity(old, extract, audit, w, check):
    """Use only grouping tokens, never the recording payload or category column."""
    from r46_audio import streams
    from r46_geometry import actor_key
    from r47_laugh import roster

    rows = {}
    indices = {}
    for tag in ORDER:
        f = old / "wave125" / tag / "index.json"
        assert lane.pin(f) == extract["panels"][tag]["index"]
        indices[tag] = lane.read(f)
    for tag in ("crema", "C3b", "C3"):
        rows[tag] = identify(old, tag, indices[tag], audit, check)
    label = {k: [] for k in ("speech", "song", "care", "seamless")}
    names = {k: [] for k in label}
    _, records, persons = roster(old, check)
    sessions = [persons[t["key"]][1] for t in records]
    assert len(sessions) == 1652 and len(set(sessions)) >= 27
    codes = {s: i for i, s in enumerate(sorted(set(sessions)))}
    for tag, member, _ in streams(w, check):
        if tag not in label:
            continue
        i = len(names[tag])
        sig = (
            extract["operator"]
            + extract["weights"]
            + tag
            + hashlib.sha256(member.encode()).hexdigest()
            + member
        )
        assert hashlib.sha256(sig.encode()).hexdigest() == indices[tag][i][0]
        stem = Path(member).stem
        if tag == "seamless":
            assert records[i]["files"]["audio"]["path"] == member
            who = codes[sessions[i]]
        elif tag == "care":
            who = stem[:-1]
        else:
            who = actor_key(tag, member)[1]
            label[tag].append(stem.split("-")[4])
        names[tag].append(who)
    for tag, people in names.items():
        assert len(people) == len(indices[tag])
        n = np.array([v[2] // 4000 for v in indices[tag]])
        keep = np.flatnonzero(n > 0)
        g = np.unique(people, return_inverse=True)[1][keep]
        carrier = half = None
        if tag in ("speech", "song"):
            carrier = np.unique(label[tag], return_inverse=True)[1][keep]
            assert len(set(carrier)) == 2
            half = carrier.copy()
        if tag == "care":
            assert len(set(people)) == 404 and set(Counter(people).values()) == {2}
        rows[tag] = Population(
            keep, n[keep], g, assign(g, 5, tag + ":component"), carrier, half
        )
    for tag, table in rows.items():
        table.validate()
        assert table.lengths.sum() == extract["panels"][tag]["ticks"]
    return indices, rows


def roles(table, fold, half):
    if half is not None and len(np.unique(table.scripts)) == 2:
        # Only one non-test script. Tune on new actors reading that script.
        outer = table.folds == fold
        inner = table.folds == (fold + 1) % 5
        keep = table.halves != half
        return (keep & ~(outer | inner), keep & inner, ~keep & outer)
    return partition(table, fold, half)


def draw(table, eligible, key):
    """Draw intact one-second blocks uniformly within each available component."""
    available = np.unique(table.groups[eligible])
    budget = max(1, 1024 // len(available))
    picked = {}
    for g in available:
        ix = np.flatnonzero(eligible & (table.groups == g))
        sizes = (table.lengths[ix] + 3) // 4
        ends = np.cumsum(sizes)
        rng = np.random.default_rng(seed(f"{key}:unit:{g}"))
        raw = np.sort(rng.choice(ends[-1], min(budget, ends[-1]), replace=False))
        pos = np.searchsorted(ends, raw, side="right")
        starts = (raw - np.r_[0, ends][pos]) * 4
        for j, start in zip(ix[pos], starts, strict=True):
            picked.setdefault(int(table.rows[j]), []).append(int(start))
    return picked


def source(root, tag, meta, inventory, check):
    folder = root / "quarters" / tag
    assert lane.pin(folder / "index.json") == meta["index"]
    entries = lane.read(folder / "index.json")
    last = 0
    for entry in entries:
        check()
        i, j = entry["first"], entry["end"]
        path = folder / f"{i:05}.npy"
        assert i == last and i < j and lane.pin(path) == entry["pin"]
        assert sum(v[2] // 4000 for v in inventory[i:j]) == entry["count"]
        last = j
    assert last == len(inventory)
    return folder, entries, inventory


def clips(bank, selected, check):
    folder, entries, inventory = bank
    for entry in entries:
        i, j = entry["first"], entry["end"]
        if not any(t in selected for t in range(i, j)):
            continue
        check()
        full = np.load(folder / f"{i:05}.npy", mmap_mode="r", allow_pickle=False)
        assert full.shape == (entry["count"], 6166)
        offset = 0
        for t in range(i, j):
            n = inventory[t][2] // 4000
            if t in selected:
                yield t, full[offset : offset + n]
            offset += n


def centered(a):
    # Retain singleton quarters as zero within-clip innovation.
    x = a[:, :6144]
    if not len(x):
        return x
    return x - x.mean(0, keepdims=True)


def sample(bank, table, eligible, key, check):
    chosen = draw(table, eligible, key)
    x, part, a = [], [], []
    for t, raw in clips(bank, chosen, check):
        buf = centered(raw)
        for start in chosen[t]:
            y = buf[start : start + 4].copy()
            x.append(y)
            part.extend([len(x) - 1] * len(y))
            a.append(raw[start : start + 4, 6144:].copy())
    z = np.vstack(x)
    motion = np.vstack(a)
    return {
        "low": z[:, :3072],
        "high": z[:, 3072:],
        "form": motion[:, 4:7],
        "part": np.asarray(part),
    }


def freeze_test(bank, table, test, center, matrix, check):
    members = {int(table.rows[j]): int(table.groups[j]) for j in np.flatnonzero(test)}
    n = table.lengths[test].sum()
    x = np.empty((n, 20), dtype="f")
    a = np.empty((n, 22), dtype="f")
    ix = np.empty((n, 3), dtype=np.int32)
    pos = 0
    for t, raw in clips(bank, members, check):
        seg = slice(pos, pos + len(raw))
        x[seg] = (centered(raw)[:, :3072] - center) @ matrix
        a[seg] = raw[:, 6144:]
        ix[seg] = np.column_stack(
            (np.full(len(raw), t), np.arange(len(raw)), np.full(len(raw), members[t]))
        )
        pos += len(raw)
    assert pos == n and np.isfinite(x).all()
    return x, a, ix


def learn(bank, tag, table, fold, half, key, check):
    fit, tune, test = roles(table, fold, half)
    for valid in (fit, tune):
        assert not set(table.groups[valid]) & set(table.groups[test])
        if half is not None:
            assert not set(table.scripts[valid]) & set(table.scripts[test])
    assert not set(table.groups[fit]) & set(table.groups[tune])
    train = sample(bank, table, fit, key + ":fit", check)
    validation = sample(bank, table, tune, key + ":tune", check)
    if np.count_nonzero(np.diff(train["part"]) == 0) < 36:
        raise InsufficientPanel("fewer than 36 consecutive training pairs")
    center, matrix, error = transform(train, key, check)
    x = (train["low"] - center) @ matrix
    z = (validation["low"] - center) @ matrix

    def fit_grid(only=None):
        rng = np.random.default_rng(seed(key + ":selection"))
        # Radius of the deconfounded quarter innovation. Acoustic level is not motion.
        return search(
            x, train["part"], np.linalg.norm(x, axis=1), z, rng, check, retain=only
        )

    best, mu, scale, grid = fit_grid()
    if best is None:
        return None, grid
    saved = {
        "mu": mu,
        "scale": scale,
        "center": center,
        "matrix": matrix,
        "error": error,
        "train": x,
        "fitBlocks": train["part"],
        "tuneRows": len(z),
        "selected": best[2],
        "method": best[1],
        "skill": best[0],
    }
    for k in [10, 13]:
        avail = [(s, n) for size, n, s in grid if size == k and isinstance(s, float)]
        if not avail:
            continue
        skill, method = max(avail, key=lambda t: t[0])
        if best[1] == method and len(best[2]) == k:
            rays = best[2]
        else:
            (s, n, rays), _, _, _ = fit_grid({(k, method)})
            assert method == n and abs(skill - s) < 1e-12
        saved["fixed" + str(k)] = rays
        saved["method" + str(k)] = method
    held, a, ix = freeze_test(bank, table, test, center, matrix, check)
    return dict(**saved, held=held, acoustic=a, addresses=ix), grid


def verify_bank(root, check):
    old = root.parents[1] / "r49/dec30a"
    w = root.parents[1] / "week-20261129"
    assert lane.pin(old / "continuation.json") == lane.read(root / "STAGE1")["previous"]
    extract = receipt(old, "TP287-extract")
    audit = receipt(old, "TP287-infoloss-audit")
    v = lane.read(root / "jan01a-w09-verified.json")
    prev = root / "jan01a-w09"
    assert v["ok"] and v["nativeExited"]
    assert v["released"]["native"] == lane.read(prev / "owner.json")["native"]
    row, pin = v["results"]["TP292-search"]
    assert lane.pin(prev / "components/TP292-search.json") == pin
    assert row["plan"] == lane.pin(prev / "plan.json")
    assert v["plan"]["registration"] == lane.pin(root / "STAGE1")
    meta = row["result"]
    assert (
        meta["sourceChain"]
        == lane.read(root / "results/TP292-bind.json")["result"]["proof"]["chain"]
    )
    indices, rows = identity(old, extract, audit, w, check)
    chain = hashlib.sha256()
    banks = {}
    for tag in ORDER:
        banks[tag] = source(root, tag, meta["panels"][tag], indices[tag], check)
        for entry in banks[tag][1]:
            chain.update(bytes.fromhex(entry["pin"]))
    assert chain.hexdigest() == meta["chain"]
    assert sum(len(a) for a in indices.values()) == meta["recordings"] == 23197
    assert (
        sum(sum(t[2] // 4000 for t in a) for a in indices.values())
        == meta["quarters"]
        == 2382706
    )
    return rows, banks, meta, pin


def run(root, out, check):
    check()
    rows, banks, meta, pin = verify_bank(root, check)
    schedule = [
        (tag, f, half)
        for tag in ORDER
        if tag in rows
        for f in range(5)
        for half in ((None,) if rows[tag].scripts is None else (0, 1))
    ]
    assert len(schedule) == 55
    tick_count = sum(int(x.lengths.sum()) for x in rows.values())
    assert tick_count + meta["panels"]["tess"]["ticks"] == 2382706
    folder = out / "fits"
    folder.mkdir()
    results = []
    used = 0
    covered = 0
    binding = lane.pin(out / "plan.json")
    for i, (tag, fold, half) in enumerate(schedule):
        check()
        table = rows[tag]
        key = f"TP292-search:{tag}:{fold}:{half}"
        _, _, test = roles(table, fold, half)
        expected = int(table.lengths[test].sum())
        covered += expected
        note = {
            "panel": tag,
            "fold": fold,
            "half": half,
            "available": expected,
            "groups": len(set(table.groups[test])),
            "plan": binding,
        }
        try:
            values, grid = learn(banks[tag], tag, table, fold, half, key, check)
        except InsufficientPanel as exc:
            note.update(held=str(exc))
        else:
            note.update(grid=grid)
            if values is None:
                note.update(held="no eligible direction fit")
            else:
                assert len(values["held"]) == expected
                path = folder / f"{i:02}.npz"
                batchwrite(path, **values, binding=binding, key=key)
                with np.load(path, allow_pickle=False) as verify:
                    assert (
                        verify["binding"].item() == binding
                        and verify["key"].item() == key
                    )
                    assert all(np.array_equal(verify[k], v) for k, v in values.items())
                note.update(
                    artifact=lane.pin(path),
                    dimensions=len(values["selected"]),
                    winner=values["method"],
                    training=len(values["train"]),
                    both="fixed10" in values and "fixed13" in values,
                    erasure=values["error"],
                )
                used += expected
        dst = folder / f"{i:02}.json"
        lane.write(dst, note)
        results.append(
            dict(
                index=i,
                pin=lane.pin(dst),
                **{k: v for k, v in note.items() if k not in ("grid", "plan")},
            )
        )
        lane.write(
            out / "progress.json",
            {
                "step": "training folds",
                "panel": tag,
                "done": i + 1,
                "total": len(schedule),
                "ticks": used,
                "available": covered,
            },
        )
    assert covered == tick_count
    return {
        "parent": pin,
        "chain": meta["chain"],
        "artifacts": results,
        "ticks": used,
        "available": covered,
        "external": meta["panels"]["tess"]["ticks"],
        "causal": False,
        "heldScored": False,
    }
