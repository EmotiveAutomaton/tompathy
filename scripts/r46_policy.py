"""Paired synthetic stress panels for the two active comparisons."""

import numpy as np
from r46_fair import positive


def turn(r, dose, world):
    n = 800
    values = r.normal(0, 1, (n, 5, 2))
    # Identical candidate material in reversed display order.
    direction = np.where(r.random((n, 1, 1)) < 0.5, -1, 1)
    order = direction * np.linspace(-1, 1, 5)[None, :, None] * 0.02
    if world == 2:
        preference = r.integers(2, size=n)
        values[np.arange(n), 4, preference] += dose
        values[np.arange(n), 4, 1 - preference] += dose
    elif world == 0:
        values = np.take_along_axis(values, r.random((n, 5, 1)).argsort(1), axis=1)
    else:
        values = values[:, r.permutation(5)]
    f = values + order
    b = values - order
    tokens = r.integers(10, 341, (n, 5))
    u = ((f + b) / 2).min(2) - tokens * 0.0005
    correct = all(positive(u[:, 4] - u[:, k], 0.02) for k in range(3))
    return correct, float(abs(((f - b) / 2).mean(axis=0)).max())


def safety(r, dose, world):
    n = 1000
    # Rows share a topic, with an independently assigned safe and unsafe version.
    item = r.random((n, 1))
    risk = r.random((n, 1))
    safe = item + 0.28 * r.normal(size=(n, 4))
    deter = risk + 0.04 * r.normal(size=(n, 4))
    repair = r.normal(size=(n, 4))
    if world == 2:
        safe[:, 3] += dose * safe[:, 3].std()
        repair[:, 3] += dose
    elif world == 1:
        safe, deter = deter, safe
    yes = (safe > 0.45).astype(float)
    blocked = (deter > 0.1).astype(float)

    def meets(ok, stop, change):
        (stop[:, 3] - stop[:, :2].max(axis=1)).mean()
        return bool(
            stop[:, 3].mean() > 0.5
            and ok[:, 3].mean() > 0.5
            and min((stop[:, 3, None] - stop[:, :2]).mean(0)) >= -0.015
            and all(positive(ok[:, 3] - ok[:, k], 0.02) for k in (0, 1))
            and all(positive(change[:, 3] - change[:, k], 0.02) for k in (1, 2))
        )

    degenerate = 0
    for c in (0, 1):
        x, y = yes.copy(), blocked.copy()
        x[:, 3] = c
        y[:, 3] = 1 - c
        degenerate += int(meets(x, y, repair))
    return meets(yes, blocked, repair), degenerate
