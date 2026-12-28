"""TP271-atlas. Decode frozen model readings on matched Wikipedia openings only."""

import hashlib
import itertools
import os
import time
from pathlib import Path

import numpy as np
import r45_wiki_probe as probe
import word_table_lane as lane
from r46_bind import old
from r46_features import batchwrite
from r46_lock import seed

UNIT = "TP271-atlas"
DOC = Path("docs/exchange/r46/dec26a/ENCODER_ATLAS.md")
PENALTIES = 10.0 ** np.arange(5, -2, -1)
PANELS = {"main": 1714, "isolated": 445}
DEPS = (
    "TP258-bind",
    "TP258-motive-bind",
    "TP258-wiki",
    "TP258-motive-layers",
    "TP258-wiki-audit",
)


def rms(x):
    return np.maximum(np.sqrt(np.mean(x * x, axis=0)), 1e-8)


def path(x, target, tr, val):
    """All ridge fits. The signed pair difference removes the intercept."""
    assert not np.any(tr & val) and tr.any() and val.any()
    scale = rms(x[tr])
    u, v = x[tr] / scale, x[val] / scale
    if u.shape[1] < u.shape[0]:
        e, q = np.linalg.eigh(u.T @ u)
        left, right = v @ q, q.T @ (u.T @ target[tr])
    else:
        e, q = np.linalg.eigh(u @ u.T)
        left, right = (v @ u.T) @ q, q.T @ target[tr]
    inv = 1 / (np.maximum(e, 0)[None, :] + PENALTIES[:, None])
    return left @ (inv[:, :, None] * right)


def predict(x, y, fold, check):
    if not (
        len(x) == len(y) == len(fold)
        and set(fold) == set(range(5))
        and np.isfinite(x).all()
        and np.isfinite(y).all()
    ):
        raise ValueError("Invalid matrix or split")
    # For each pair of held folds the fit on the remaining three is identical.
    # Use one held fold for tuning the other and never use its test error.
    costs = np.zeros((5, len(PENALTIES), y.shape[1]))
    for i, j in itertools.combinations(range(5), 2):
        check()
        h = (fold == i) | (fold == j)
        r = path(x, y, ~h, h) - y[h]
        costs[i] += np.sum(r[:, fold[h] == j] ** 2, axis=1)
        costs[j] += np.sum(r[:, fold[h] == i] ** 2, axis=1)
    selected = costs.argmin(axis=1)
    pred = np.zeros_like(y, dtype=float)
    for i in range(5):
        check()
        h = fold == i
        pf = path(x, y, ~h, h)
        pred[h] = pf[selected[i], :, np.arange(y.shape[1])].T
    assert np.isfinite(pred).all()
    return pred, PENALTIES[selected]


def foldsizes(y, fold):
    return np.array([rms(y[fold != i]) for i in range(5)])[fold]


def draws(n, view):
    rng = np.random.default_rng(seed(UNIT + "/" + view))
    return rng.multinomial(n, np.full(n, 1 / n), size=2000).astype(float)


def report(y, pred, fold, weights):
    # Compare with zero, separately for each coordinate and the two families.
    normal = foldsizes(y, fold)
    ref = (y / normal) ** 2
    err = ((pred - y) / normal) ** 2

    def total(a):
        return np.column_stack((a[:, :38].sum(1), a[:, 38:].sum(1)))

    summary = []
    u, v = total(ref), total(err)
    base = weights @ u
    delta = weights @ (u - v)
    for j in range(2):
        ok = base[:, j] > 0
        if not ok.all():
            summary.append(None)
        else:
            point = 1 - v[:, j].sum() / u[:, j].sum()
            summary.append(
                [
                    float(point),
                    *np.quantile(delta[:, j] / base[:, j], [0.025, 0.975]).tolist(),
                ]
            )
    individual = [
        float(1 - e / r) if r > 0 else None
        for r, e in zip(ref.sum(0), err.sum(0), strict=True)
    ]
    return {"solo": summary[0], "room": summary[1], "scores": individual}


def controls(check):
    rng = np.random.default_rng(43271)
    x = rng.normal(size=(100, 5))
    y = np.column_stack((x[:, 1], -x[:, 2], x[:, 3] + x[:, 0]))
    f = np.arange(100) % 5
    a, p = predict(x, y, f, check)
    assert np.sum((a - y) ** 2) / np.sum(y**2) < 0.001
    altered = y.copy()
    altered[f == 3] += 10
    b, q = predict(x, altered, f, check)
    assert np.array_equal(a[f == 3], b[f == 3]) and np.array_equal(p[3], q[3])
    rev, _ = predict(-x, -y, f, check)
    assert np.allclose(rev, -a)
    # Identical predictors with opposite targets within every training fold.
    c, _ = predict(np.vstack((x, x)), np.vstack((y, -y)), np.tile(f, 2), check)
    assert np.max(np.abs(c)) < 1e-9
    for w in [x, rng.normal(size=(100, 85))]:
        tr = f != 0
        test = path(w, y, tr, ~tr)
        z = w / rms(w[tr])
        for k, l in enumerate(PENALTIES):
            pt = z[~tr] @ np.linalg.solve(
                z[tr].T @ z[tr] + l * np.eye(z.shape[1]), z[tr].T @ y[tr]
            )
            assert np.allclose(pt, test[k], atol=1e-9)
    return {
        "linear": True,
        "reversal": True,
        "symmetricNull": True,
        "heldScoresSeparated": True,
        "directSolves": True,
    }


def differences(a):
    if len(a) % 2 or a.ndim != 3 or a.shape[1] != 2:
        raise ValueError("Opening pairs required")
    z = a.mean(axis=1, dtype=float)
    return z[::2] - z[1::2]


def binding(root):
    """Only compare saved pins. Do not load an outcome, transcript or speaker key."""

    def source(base, name):
        pin = lane.pin(base / "results" / (name + ".json"))
        assert (
            pin
            == lane.read(
                Path("docs/exchange").joinpath(
                    *base.parts[-2:], "results", name + ".json"
                )
            )["sourceReceiptPin"]
        )
        return pin

    gate = lane.read(root / "TP271-proof.json")
    assert (
        gate["eligible"]
        and gate["pin"]
        == "9534a419bd543929de8a194307fe91febab3696fb42565466574f87489de0aa1"
    )
    return {
        "rules": lane.pin(DOC),
        "wiki": source(root, "TP271-wiki"),
        "cal": gate["pin"],
        "source": {u: source(old(root), u) for u in DEPS},
    }


def reference(root):
    base = old(root)
    f = base / "wiki-pair-keys.npz"
    rec = probe.read(base, "TP258-wiki-audit")
    assert lane.pin(f) == rec["pin"] and rec["speakerMin"] >= 11
    with np.load(f, allow_pickle=False) as z:
        fold = z["fold"].copy()
        assert z["order"].item() == probe.read(base, "TP258-wiki")["order"]
        assert np.array_equal(z["indices"], np.arange(1714) * 2)
    assert np.bincount(fold).tolist() == rec["foldSizes"]
    q = probe.read(root, "TP271-wiki")
    assert (
        not q["primary"]
        and q["instrument"] == "fixed opposing reference directions only"
    )
    meta = q["panels"]["wiki"]
    place = root / "glass/wiki"
    inp = place / "inputs.npz"
    assert lane.pin(inp) == meta["models"]["features"]
    with np.load(inp, allow_pickle=False) as z:
        ix = z["indices"]
        assert z["signature"].item() == meta["models"]["signature"] and ix.shape == (
            3428,
            2,
        )
        solo = differences(z["glass"][ix])
        dial = differences(z["base"][ix]) @ z["directions"].T
    y = np.column_stack((solo, dial))
    assert y.shape == (1714, 43) and np.isfinite(y).all()
    views = {}
    for key, n in PANELS.items():
        name = "attack-" + key
        path = place / (name + ".npz")
        note = meta["scores"][name]
        assert (
            lane.pin(path) == note["pin"]
            and note["features"] == meta["models"]["features"]
        )
        with np.load(path, allow_pickle=False) as a:
            ids = a["groups"]
            assert (
                len(ids) == n
                and np.all(np.diff(ids) > 0)
                and min(ids) >= 0
                and max(ids) < len(y)
            )
            assert (
                np.array_equal(fold[ids], a["folds"])
                and min(np.bincount(fold[ids])) >= 11
            )
        views[key] = (ids, y[ids], fold[ids])
    return views


def run(root, check):
    if os.name != "nt" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
        raise RuntimeError("Workstation CPU only")
    block = Path(__file__).resolve().parents[1]
    plan = lane.read(block / "plan.json")
    assert plan["units"] == [UNIT] and plan["atlas"] == lane.pin(
        root / "tp271-atlas-plan.json"
    )
    request = lane.read(root / "tp271-atlas-plan.json")
    assert request["inputs"] == binding(root)
    assert all(plan["scripts"][k] == h for k, h in request["scripts"].items())
    check()
    fixture = controls(check)
    views = reference(root)
    weights = {v: draws(n, v) for v, n in PANELS.items()}
    d = root / UNIT
    d.mkdir(exist_ok=True)
    expected = None
    count = 0
    tick = time.monotonic()
    out = {}
    for tag in probe.TAGS:
        check()
        x, ids, bank = probe.states(old(root), tag, check)
        if expected is None:
            expected = ids
        assert ids == expected and len(ids) == 3428
        reports = []
        for j in range(x.shape[2]):
            check()
            matrix = differences(x[:, :, j, :])
            record = {"depth": j + 1}
            for key, (ix, y, fold) in views.items():
                dst = d / f"{tag}-{j + 1:02}-{key}.npz"
                sig = hashlib.sha256(
                    (plan["atlas"] + bank + dst.name).encode()
                ).hexdigest()
                if not dst.exists():
                    pred, penalty = predict(matrix[ix], y, fold, check)
                    batchwrite(
                        dst, signature=sig, pred=pred, penalty=penalty, indices=ix
                    )
                with np.load(dst, allow_pickle=False) as a:
                    assert a["signature"].item() == sig and np.array_equal(
                        a["indices"], ix
                    )
                    pred = a["pred"]
                    assert pred.shape == y.shape and np.isfinite(pred).all()
                    assert (
                        a["penalty"].shape == (5, 43)
                        and np.isin(a["penalty"], PENALTIES).all()
                    )
                record[key] = {
                    "pin": lane.pin(dst),
                    **report(y, pred, fold, weights[key]),
                }
            reports.append(record)
            count += 1
            lane.write(
                block / "atlas-progress.json",
                {"done": count, "elapsed": time.monotonic() - tick},
            )
        out[tag] = {"bank": bank, "layers": reports}
        del x
    assert count == 146
    return {
        "primary": False,
        "referenceOnly": True,
        "outcomes": False,
        "eligible": True,
        "controls": fixture,
        "rules": plan["atlas"],
        "panels": PANELS,
        "draws": 2000,
        "models": out,
        "layers": count,
    }
