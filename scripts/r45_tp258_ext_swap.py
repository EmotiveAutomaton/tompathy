"""Separate the starting logit and the change using existing held predictions."""

import numpy as np
import word_table_lane as lane
from r45_stats import compare, interval
from r45_tp258_ext_within import shift

HOST = "B"
NEEDS = ("TP258-ext-within", "TP258-order", "TP258-in-domain")


def cross(start, delta, y, g, check):
    xx = start[:, [0, 1, 0, 1]]
    dd = delta[:, [0, 0, 1, 1]]
    val = shift(xx, xx + dd, y, g, check)
    a, b, c, d = val.T
    starts = ((a - b) + (c - d)) / 2
    changes = ((a - c) + (b - d)) / 2
    assert np.allclose(starts + changes, a - d, atol=1e-12, rtol=0)
    return np.column_stack((val, starts, changes))


def fixture():
    rng = np.random.default_rng(4258)
    x = rng.normal(size=(40, 2))
    y = (x[:, 0] > 0).astype(float)
    g = np.arange(40) % 20
    for start, diff, j in [(x[:, [0, 0]], x, 4), (x, x[:, [0, 0]], 5)]:
        v = cross(start, diff, y, g, lambda: None)
        assert np.max(abs(v[:, j])) < 1e-12


def run(w, root, check):
    fixture()
    old = root / "258-held.npz"
    new = root / "258-order.npz"
    ref = lane.read(root / "results/TP258-ext-within.json")["result"]
    assert ref["pins"] == [lane.pin(old), lane.pin(new)]
    with np.load(old, allow_pickle=False) as a, np.load(new, allow_pickle=False) as b:
        assert np.array_equal(a["idx"], b["idx"])
        y, g = a["y"], a["groups"]
        s = np.column_stack((a["logits"][:, 1], b["logits"][:, 0]))
        h = np.column_stack((a["logits"][:, 2], b["logits"][:, 1]))
    assert len(y) == 6369 and len(set(g)) == 1418
    z = cross(s, h - s, y, g, check)
    m, b = compare(z, g, "TP258:ext-swap")
    error = float(max(abs(m[[0, 3]] - ref["estimate"][:2])))
    assert error < 1e-10
    return {
        "eligible": True,
        "rows": len(g),
        "threads": len(set(g)),
        "pins": ref["pins"],
        "draws": len(b),
        "parity": error,
        "mean": m.tolist(),
        "bounds": interval(m, b)[0].T.tolist(),
        "order": [
            "original",
            "replace starting score",
            "replace change",
            "adjusted",
            "start contribution",
            "change contribution",
        ],
    }
