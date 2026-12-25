"""Compare circular within-discussion rotations of saved held logit changes."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r45_stats import compare, interval

HOST = "B"
NEEDS = ("TP258-ext-negative", "TP258-order", "TP258-in-domain")


def logp(y, a):
    return y * a - np.logaddexp(0, a)


def shift(x, z, y, group, check):
    # Over all nonidentity rotations, each destination receives every other donor once.
    order = defaultdict(list)
    for i, g in enumerate(group):
        order[g].append(i)
    change = z - x
    out = np.empty_like(x)
    for j, ix in enumerate(order.values()):
        if j % 50 == 0:
            check()
        if len(ix) == 1:
            out[ix] = 0
            continue
        for i in ix:
            alt = logp(y[i], x[i] + change[ix])
            out[i] = logp(y[i], z[i]) - np.mean(alt[np.asarray(ix) != i], axis=0)
    return out


def fixture():
    a = np.zeros((5, 2))
    x = np.array([[-1.0, 1.0], [0.0, -1.0], [1.0, 0.0], [1.0, 1.0], [3.0, -1.0]])
    y = np.array([0.0, 0.0, 1.0, 1.0, 1.0])
    val = shift(a, x, y, [2, 3, 2, 2, 4], lambda: None)
    sub = [0, 2, 3]
    old = logp(y[sub, None], x[sub])
    naive = old - np.mean(
        [logp(y[sub, None], np.roll(x[sub], n, axis=0)) for n in (1, 2)], axis=0
    )
    assert np.allclose(val[sub], naive, rtol=0, atol=1e-12)
    assert (val[[1, 4]] == 0).all() and val[:, 0].mean() > 0


def run(w, root, check):
    fixture()

    def parent(unit):
        return lane.read(root / "results" / (unit + ".json"))["result"]

    p = parent("TP258-in-domain")
    q = parent("TP258-order")
    old = root / "258-held.npz"
    adj = root / "258-order.npz"
    assert (
        lane.pin(old)
        == p["predictions"]
        == q["source"]
        == parent("TP258-ext-negative")["parentPin"]
    )
    assert lane.pin(adj) == q["pin"] and q["fields"][:2] == ["scores", "hybrid"]
    with (
        np.load(old, allow_pickle=False) as src,
        np.load(adj, allow_pickle=False) as other,
    ):
        assert np.array_equal(src["idx"], other["idx"])
        g, fold, y, raw, meter = (
            src["groups"],
            src["fold"],
            src["y"],
            src["logits"],
            other["logits"],
        )
    assert len(g) == 6369 and len(set(g)) == 1418 and len(set(zip(g, fold))) == 1418
    scores = np.column_stack((raw[:, 1], meter[:, 0]))
    hybrid = np.column_stack((raw[:, 2], meter[:, 1]))
    gains = logp(y[:, None], hybrid) - logp(y[:, None], scores)
    parity = max(
        abs(
            gains.mean(0)
            - np.array(
                [v["estimates"][v["fields"].index("hybrid-scores")] for v in [p, q]]
            )
        )
    )
    assert parity < 1e-10
    d = shift(scores, hybrid, y, g, check)
    m, b = compare(
        np.column_stack((d, d[:, 0] - d[:, 1], gains)), g, "TP258:ext-within"
    )
    return {
        "eligible": True,
        "rows": len(g),
        "threads": len(set(g)),
        "draws": len(b),
        "labels": [
            "original shift",
            "equal controls shift",
            "difference of shifts",
            "original vs scores",
            "equal controls vs scores",
        ],
        "parity": float(parity),
        "estimate": m.tolist(),
        "interval": interval(m, b)[0].T.tolist(),
        "pins": [p["predictions"], q["pin"]],
    }
