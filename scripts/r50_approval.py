"""Portable aggregate ridge for C1. Keep all examples and individual predictions resident."""

import hashlib
import json

import numpy as np
import word_table_lane as lane

PARENT = "f4f5daede7925c02d1253dda1b3f42c9c2213a1179a24f0170c39ea7fff54f63"


def digest(model):
    raw = json.dumps(
        model, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    if len(raw) > 2400:
        raise ValueError("oversize head")
    return hashlib.sha256(raw).hexdigest()


def apply(head, x):
    if set(head) != {"source", "digest", "model"} or head["source"] != PARENT:
        raise ValueError("C1 approval source")
    model = head["model"]
    if digest(model) != head["digest"] or set(model) != {
        "mean",
        "scale",
        "coef",
        "intercept",
    }:
        raise ValueError("C1 approval integrity")
    mean, scale, coef = [np.asarray(model[k], float) for k in ("mean", "scale", "coef")]
    assert type(model["intercept"]) is float and all(
        v.shape == (22,) for v in (mean, scale, coef)
    )
    assert (scale >= 1e-6).all() and x.ndim == 2 and x.shape[1] == 22
    pred = ((x - mean) / scale).clip(-8, 8) @ coef + model["intercept"]
    assert np.isfinite(pred).all()
    return pred


def pack(x, y):
    from r50_c1 import regress

    eligible = np.isfinite(y)
    assert x.shape == (len(y), 22) and np.isfinite(x).all() and eligible.sum() > 100
    x, y = x[eligible], y[eligible]
    mean = x.mean(0)
    scale = x.std(0).clip(1e-6)
    z = ((x - mean) / scale).clip(-8, 8)
    beta = np.linalg.solve(z.T @ z + np.eye(22), z.T @ (y - y.mean()))
    model = {
        "mean": mean.tolist(),
        "scale": scale.tolist(),
        "coef": beta.tolist(),
        "intercept": float(y.mean() - z.mean(0) @ beta),
    }
    head = {"source": PARENT, "model": model, "digest": digest(model)}
    test = np.vstack((np.zeros(22), np.eye(22), np.full(22, 1e6)))
    exp = regress(
        np.vstack((x, test)),
        y,
        np.arange(len(x)),
        np.arange(len(x), len(x) + len(test)),
    )
    np.testing.assert_allclose(exp, apply(head, test), rtol=0, atol=1e-11)
    return head


def run(root, plan, unit, controls):
    assert unit == "TP296-awry" and plan["component"] == "approval-head"
    src = root / "jan01a-b05"
    p = src / "components/TP296-cheng.json"
    assert lane.pin(p) == PARENT
    studies = lane.read(p)["result"]["studies"]
    assert set(studies) == {"S2", "S3"}
    xx, yy = [], []
    for key, n in (("S2", 804), ("S3", 800)):
        controls.check()
        path = src / (key + ".npz")
        assert lane.pin(path) == studies[key]["pin"]
        with np.load(path, allow_pickle=False) as z:
            x, y = z["inputs"], z["returns"]
            assert x.shape == (n, 22) and y.shape == (n,)
            xx.append(x)
            yy.append(y)
    return pack(np.vstack(xx), np.concatenate(yy))
