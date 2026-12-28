"""TP271-ext-training. Compare matched, previously held predictions without refitting."""

import os
from pathlib import Path

import numpy as np
import r46_atlas as atlas
import word_table_lane as lane
from r46_lock import seed

UNIT = "TP271-ext-training"
DOC = atlas.DOC.with_name("TRAINING_COMPARISON.md")
RULES = "e05029f67e55e8e7ad562042330ec5857b369cdf3492087a2bc5d515d9170a38"
PARENT = "c9c78d19e4047f5a0be512a23619533050d2942c328ae3f3856b19cf87a912e4"
OPERATOR = "9ddcf4051cb3519dd6e140a7e69cce951296e79eae00cebfe3ddfaca7064f837"


def binding(root):
    proof = root / "dec26a-w10-atlas-verified.json"
    audit = lane.read(proof)
    parent = root / "results" / (atlas.UNIT + ".json")
    plan = root / "dec26a-w10" / "plan.json"
    assert audit["verified"] and audit["files"] == 292
    assert audit["block"] == "dec26a-w10" and audit["unit"] == atlas.UNIT
    assert audit["plan"] == lane.pin(plan)
    assert lane.pin(parent) == audit["receipt"] == PARENT
    assert lane.read(DOC.parent / "results" / parent.name)["sourceReceiptPin"] == PARENT
    assert (
        lane.pin(Path(atlas.__file__))
        == lane.read(plan)["scripts"]["r46_atlas.py"]
        == OPERATOR
    )
    assert lane.pin(DOC) == RULES
    request = root / "tp271-atlas-plan.json"
    assert lane.pin(request) == lane.read(plan)["atlas"]
    assert lane.read(request)["inputs"] == atlas.binding(root)
    return {
        "rules": RULES,
        "receipt": PARENT,
        "operator": OPERATOR,
        "audit": lane.pin(proof),
    }


def match(views):
    ix, y, fold = views["main"]
    ids, sub, f = views["isolated"]
    if not (
        np.array_equal(ix, np.arange(len(y)))
        and ids.ndim == 1
        and ids.dtype.kind in "iu"
        and 0 < len(ids) < len(y)
        and np.all(ids[1:] > ids[:-1])
        and ids[0] >= 0
        and ids[-1] < len(y)
        and np.array_equal(f, fold[ids])
        and np.array_equal(sub, y[ids])
    ):
        raise ValueError("Mismatched pair, target or fold")
    return ids


def draws(n, ids, count=2000):
    rng = np.random.default_rng(seed(UNIT))
    w = np.ones((count + 1, n))
    for idx in (ids, np.setdiff1d(np.arange(n), ids)):
        k = len(idx)
        w[1:, idx] = rng.multinomial(k, np.full(k, 1 / k), size=count)
    return w, w[:, ids]


def score(y, p, scale, weights):
    if not (
        p.shape == y.shape == scale.shape and np.isfinite(p).all() and np.all(scale > 0)
    ):
        raise ValueError("Invalid forecasts or scales")
    denom = weights @ np.square(y / scale).sum(axis=1)
    if np.any(denom <= 0):
        return None
    z = 1 - (weights @ np.square((p - y) / scale).sum(axis=1)) / denom
    assert np.isfinite(z).all()
    return z


def compare(y, p, q, ids, full, isolated, weights):
    allw, selw = weights
    a = score(y, p, full, allw)
    b = score(y[ids], p[ids], full[ids], selw)
    c = score(y[ids], q, full[ids], selw)
    d = score(y[ids], q, isolated, selw)
    if any(x is None for x in (a, b, c, d)):
        return None
    roster, fit, scale, total = a - b, b - c, c - d, a - d
    np.testing.assert_allclose(roster + fit + scale, total, rtol=1e-12, atol=1e-12)
    return {
        k: [float(v[0]), *np.quantile(v[1:], [0.025, 0.975]).tolist()]
        for k, v in (
            ("A", a),
            ("B", b),
            ("C", c),
            ("D", d),
            ("roster", roster),
            ("fit", fit),
            ("scale", scale),
            ("total", total),
        )
    }


def forecasts(root, tag, last, key, view):
    f = root / atlas.UNIT / f"{tag}-{last['depth']:02}-{key}.npz"
    assert lane.pin(f) == last[key]["pin"]
    with np.load(f, allow_pickle=False) as z:
        assert np.array_equal(z["indices"], view[0])
        p = z["pred"]
        assert p.shape == view[1].shape and np.isfinite(p).all()
        return p


def run(root, check):
    if os.name != "nt" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
        raise RuntimeError("Workstation CPU only")
    plan = lane.read(Path(__file__).resolve().parents[1] / "plan.json")
    assert plan["units"] == [UNIT] and plan["training"] == binding(root)
    check()
    parent = lane.read(root / "results" / (atlas.UNIT + ".json"))["result"]
    assert parent["referenceOnly"] and not parent["outcomes"] and not parent["primary"]
    assert set(parent["models"]) == set(atlas.probe.TAGS) and len(parent["models"]) == 7
    views = atlas.reference(root)
    ids = match(views)
    _, y, fold = views["main"]
    _, sub, f = views["isolated"]
    full = atlas.foldsizes(y, fold)
    isolated = atlas.foldsizes(sub, f)
    weights = draws(len(y), ids)
    out = {}
    for tag in atlas.probe.TAGS:
        check()
        layers = parent["models"][tag]["layers"]
        last = layers[-1]
        assert last["depth"] == len(layers)
        p, q = [forecasts(root, tag, last, k, views[k]) for k in ("main", "isolated")]
        model = {"depth": last["depth"]}
        for name, s in (("room", slice(38, None)), ("solo", slice(0, 38))):
            v = compare(
                y[:, s], p[:, s], q[:, s], ids, full[:, s], isolated[:, s], weights
            )
            if v is not None:
                for sym, key in [("A", "main"), ("D", "isolated")]:
                    np.testing.assert_allclose(
                        v[sym][0], last[key][name][0], rtol=0, atol=1e-12
                    )
            model[name] = v
        out[tag] = model
    return {
        "primary": False,
        "outcomes": False,
        "referenceOnly": True,
        "parent": PARENT,
        "rules": RULES,
        "draws": 2000,
        "strata": [len(ids), len(y) - len(ids)],
        "models": out,
    }
