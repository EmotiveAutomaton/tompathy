"""Logit-scale sensitivity on the already verified Wikipedia forecasts."""

import hashlib

import numpy as np
import word_table_lane as lane
from r45_stats import compare, interval
from r45_tp258_ext_speakers import PLAN, TAGS
from scipy.special import expit

HOST = "W"
NEEDS = ("TP258-wiki-layers", "TP258-wiki-audit", "TP258-cal")
NAMES = ("accuracy", "confidence", "gap", "gainPlain")
EXTRA = ("gainHalf", "gainQuarter", "halfMinusLinear", "quarterMinusLinear")
ORDER = [
    f"{w}.{a}.{m}"
    for w in ("38", "full")
    for a in ("linear", "network")
    for m in NAMES + (EXTRA if a == "network" else ())
] + ["networkAccuracyDifference"]


def score(y, base, pred):
    sign = 2 * y.astype(float) - 1
    ref = -np.logaddexp(0, -sign * base)
    v = []
    accuracy = []
    for rank in (2, 5):
        linear = None
        for j in range(2):
            z = sign * pred[:, rank, j]
            acc = (z > 0) + 0.5 * (z == 0)
            conf = expit(abs(z))
            ll = -np.logaddexp(0, -z)
            v.extend((acc, conf, conf - acc, ll - ref))
            if j == 0:
                linear = ll
            else:
                accuracy.append(acc)
                assert np.array_equal(np.sign(z), np.sign(z / 4))
                half = -np.logaddexp(0, -z / 2)
                quarter = -np.logaddexp(0, -z / 4)
                v.extend((half - ll, quarter - ll, half - linear, quarter - linear))
    v.append(accuracy[1] - accuracy[0])
    return np.column_stack(v)


def fixture():
    y = np.arange(20) % 2
    base = np.zeros(20)
    p = np.zeros((20, 6, 2))
    v = score(y, base, p)
    assert v.shape == (20, len(ORDER)) and (v[:, [0, 4, 12, 16]] == 0.5).all()
    assert not v[:, [2, 3, 6, 7, 8, 9, 10, 11, 24]].any()
    p[:, 2, 1] = 8 * (2 * y - 1)
    p[:, 5, 1] = p[:, 2, 1]
    p[:5, 5, 1] *= -1
    v = score(y, base, p)
    assert np.allclose(v, score(1 - y, -base, -p))
    assert v[:, 8].mean() < 0 and v[:, 20].mean() > 0 and v[:, 24].mean() == -0.25


def run(w, root, check):
    fixture()
    src = root / "results/TP258-wiki-layers.json"
    parent = lane.read(src)
    proof = lane.read(root / "dec23a-w15-ordered.json")
    assert proof["verified"] and proof["plan"] == parent["plan"] == PLAN
    assert proof["sourceReceiptPin"] == lane.pin(src) and proof["folds"] == 730
    audit = lane.read(root / "results/TP258-wiki-audit.json")["result"]
    keys = root / "wiki-pair-keys.npz"
    assert lane.pin(keys) == audit["pin"] and audit["speakerMin"] >= 11
    with np.load(keys, allow_pickle=False) as f:
        idx, fold, y = f["indices"], f["fold"], f["y"]
        assert np.array_equal(idx, 2 * np.arange(1714))
    dest = root / "wiki-probes"
    assert lane.pin(dest / "plain.npz") == proof["plain"]
    with np.load(dest / "plain.npz", allow_pickle=False) as f:
        base = f["values"]
    models = parent["result"]["models"]
    assert set(models) == set(TAGS)
    total = np.zeros((len(y), len(ORDER)))
    err = 0.0
    for name in TAGS:
        model = models[name]
        assert model["ranks"][2] == 38 and len(model["ranks"]) == 6
        pins = []
        for k, layer in enumerate(model["layers"], 1):
            check()
            assert layer["layer"] == k
            pred = np.full((len(y), 6, 2), np.nan)
            for i in range(5):
                path = dest / f"{name}-{k}-{i}.npz"
                pins.append(lane.pin(path))
                with np.load(path, allow_pickle=False) as f:
                    assert np.array_equal(f["idx"], idx[fold == i])
                    pred[fold == i] = f["prediction"]
            assert np.isfinite(pred).all()
            table = score(y, base, pred)
            ref = np.asarray(layer["statistics"])[[2, 8, 5, 11], 0]
            err = max(err, float(np.max(abs(table[:, [3, 7, 15, 19]].mean(0) - ref))))
            total += table / (len(model["layers"]) * len(TAGS))
        assert hashlib.sha256("".join(pins).encode()).hexdigest() == model["output"]
    assert err < 1e-10
    m, b = compare(total, idx, "TP258:ext-scale")
    return {
        "eligible": True,
        "pairs": len(idx),
        "draws": len(b),
        "parentPin": proof["sourceReceiptPin"],
        "parity": err,
        "metrics": ORDER,
        "mean": m.tolist(),
        "interval": interval(m, b)[0].T.tolist(),
    }
