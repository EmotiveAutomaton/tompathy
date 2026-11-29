"""Two rank calculations for TP76 with a shared, reproducible null design."""

import numpy as np
from day_order_math import draws, estimate
from rapid_nulls import heads

NAMES = ("curiosity", "SEEKING")


def ranks(x):
    order = np.argsort(x, kind="stable")
    s = x[order]
    starts = np.r_[0, np.flatnonzero(np.diff(s)) + 1]
    ends = np.r_[starts[1:], len(s)]
    out = np.empty(len(s))
    out[order] = np.repeat((starts + ends - 1) / 2, ends - starts)
    return out


def groups(x):
    return np.unique(x, return_inverse=True)[1]


def weighted_scores(codes, weights):
    freq = np.bincount(codes, weights=weights)
    return (np.cumsum(freq) - (freq + 1) / 2)[codes]


def rho(x, y, weights):
    a, b = x - np.average(x, weights=weights), y - np.average(y, weights=weights)
    den = np.sqrt((weights @ (a * a)) * (weights @ (b * b)))
    return (weights @ (a * b)) / den if den > 0 else np.nan


def interval(x, y, weights, independent, check):
    xc, yc = groups(x), groups(y)
    values = []
    for i, w in enumerate(weights):
        if i % 64 == 0:
            check()
        if independent:
            index = np.repeat(np.arange(len(x)), w)
            a, b = ranks(x[index]), ranks(y[index])
            val = np.corrcoef(a, b)[0, 1] if a.std() and b.std() else np.nan
        else:
            val = rho(weighted_scores(xc, w), weighted_scores(yc, w), w)
        values.append(val)
    return estimate(np.array(values))


def statistics(rating, trained, vectors, native_heads, check, count=1000):
    weights = draws(len(rating)).astype(np.int32)
    rg = groups(rating)
    ones = np.ones(len(rating))
    yr = ranks(rating)
    out = []
    for b in (False, True):
        out.append(
            {
                "trained": {
                    k: interval(trained[:, j], rating, weights, b, check)
                    for j, k in enumerate(NAMES)
                },
                "bands": {},
            }
        )
    for family in ("iso", "rot"):
        vals = np.empty((2, count, len(NAMES)))
        for i in range(count):
            if i % 5 == 0:
                check()
            for j, name in enumerate(NAMES):
                w = heads(native_heads[j][None, :], "TP76:" + name, family, i)[0]
                z = vectors[j] @ w
                vals[0, i, j] = rho(
                    weighted_scores(groups(z), ones), weighted_scores(rg, ones), ones
                )
                vals[1, i, j] = np.corrcoef(ranks(z), yr)[0, 1]
        if not np.isfinite(vals).all():
            raise ValueError("A null head or rating is constant")
        for b, v in enumerate(vals):
            v = np.abs(v)
            level = float(np.quantile(v.max(axis=1), 0.95))
            cell = float(np.quantile(v, 0.975))
            out[b]["bands"][family] = {
                "sets": count,
                "family95": level,
                "cell975": cell,
                "percentiles": {
                    k: float(np.mean(v[:, j] <= abs(out[b]["trained"][k]["value"])))
                    for j, k in enumerate(NAMES)
                },
            }
    return out
