"""Supplement the landed TP85 centres with TP66's two peak and shuffle comparisons."""

import numpy as np
from day_order_math import estimate, ratios


def indicators(z):
    k = z.shape[1]
    positions = np.arange(k) / (k - 1)
    third = np.where(positions < 1 / 3, 0, np.where(positions <= 2 / 3, 1, 2))
    best = np.stack(
        [z[:, third == j, :].mean(axis=1) for j in (0, 1, 2)], axis=1
    ).argmax(axis=1)
    return np.column_stack(
        ((best[:, 2] == 0) & (best[:, 3] == 2), (best[:, 1] == 0) & (best[:, 3] == 2))
    )


def calculate(data, check):
    length = data["length"]
    first = np.r_[0, length.cumsum()[:-1]]
    w = data["weights"].astype(float)
    n = w.shape[1]
    denom = np.zeros(len(w))
    plus = np.zeros((len(w), 2))
    other = np.zeros_like(plus)
    shuffle = np.zeros(100)
    total = 0
    for k in np.unique(length[length >= 3]):
        check()
        ix = np.flatnonzero(length == k)
        z = data["sentence"][first[ix, None] + np.arange(k)]
        mask = data["loss"][ix]
        writer = data["who"][ix]
        if mask.any():
            cases = z[mask]
            rng = np.random.default_rng([23, int(k), 2])
            for b in range(100):
                perm = np.argsort(rng.random((len(cases), k)), axis=1)
                shuffle[b] += indicators(cases[np.arange(len(cases))[:, None], perm])[
                    :, 0
                ].sum()
            total += len(cases)
        if not mask.any() or mask.all():
            continue
        flags = indicators(z)
        counts = []
        sums = []
        for take in (mask, ~mask):
            counts.append(w @ np.bincount(writer[take], minlength=n))
            v = np.zeros((n, 2))
            np.add.at(v, writer[take], flags[take])
            sums.append(w @ v)
        denom += counts[0]
        plus += sums[0]
        other += np.where(
            counts[0][:, None] == 0,
            0,
            counts[0][:, None] * ratios(sums[1], counts[1][:, None]),
        )
    x, y = (ratios(a, denom[:, None]) for a in (plus, other))
    return {
        "matched": int(denom[0]),
        "peaks": {
            k: {
                "loss": estimate(x[:, i]),
                "other": estimate(y[:, i]),
                "difference": estimate(x[:, i] - y[:, i]),
            }
            for i, k in enumerate(("fearEarlySadnessLate", "rageEarlySadnessLate"))
        },
        "shuffle": {
            "lossStories": total,
            "draws": 100,
            "mean": float(np.mean(shuffle / total)),
            "range": [float(shuffle.min() / total), float(shuffle.max() / total)],
        }
        if total
        else None,
    }
