"""Registered fixed-forecast confidence audit. No model selection or refitting."""

import numpy as np
from r45_lock import seed
from scipy.special import expit


def values(z, y):
    assert (
        z.ndim == 2 and len(z) == len(y) and set(y) == {0, 1} and np.isfinite(z).all()
    )
    chosen = (z > 0) == y[:, None]
    accuracy = np.where(z == 0, 0.5, chosen).astype(float)

    def loss(a):
        return np.logaddexp(0, a) - y[:, None] * a

    before = loss(z)
    after = loss(z / 4)
    assert np.array_equal(np.sign(z), np.sign(z / 4))
    return before, after, accuracy, expit(abs(z))


def compare(z, y, names, ref, parts, tag, check):
    full, quarter, acc, confidence = values(z, y)
    ix = names.index(ref)
    stats = []
    names_out = []
    for arm, name in enumerate(names):
        stats.extend(
            [
                acc[:, arm],
                confidence[:, arm],
                confidence[:, arm] - acc[:, arm],
                full[:, ix] - full[:, arm],
                quarter[:, ix] - quarter[:, arm],
                full[:, arm] - quarter[:, arm],
                acc[:, arm] - acc[:, ix],
                np.log(2) - quarter[:, arm],
            ]
        )
        names_out.extend(
            name + "_" + key
            for key in (
                "accuracy",
                "confidence",
                "gap",
                "gain",
                "gainQuarter",
                "shrink",
                "accDelta",
                "vsChanceQuarter",
            )
        )
    x = np.column_stack(stats)
    draws = np.zeros((2000, len(names_out)))
    rng = np.random.default_rng(seed("fixed-calibration:" + tag))
    for block in np.unique(parts):
        g = x[parts == block]
        for i in range(0, 2000, 50):
            check()
            rows = rng.integers(0, len(g), size=(50, len(g)))
            draws[i : i + 50] += g[rows].sum(axis=1) / len(y)
    center = x.mean(axis=0)
    stats = np.stack((center, *np.quantile(draws, [0.025, 0.975], axis=0)), axis=1)
    assert np.isfinite(stats).all() and np.max(np.abs(draws.mean(0) - center)) < 0.02
    return dict(zip(names_out, stats.tolist(), strict=True)), draws


def fixture():
    y = np.array([1, 0, 1, 0] * 50)
    high = 4 * (2 * y - 1)
    z = np.column_stack([np.zeros(len(y)), high, -high])
    a, b, c, _ = values(z, y)
    assert np.allclose(c.mean(0), [0.5, 1, 0])
    assert (
        np.allclose(a[:, 0], np.log(2))
        and (b[:, 1] > a[:, 1]).all()
        and (b[:, 2] < a[:, 2]).all()
    )
    assert np.allclose(
        -np.log(np.where(y[:, None] == 1, expit(z), expit(-z))), a, atol=1e-12, rtol=0
    )
    assert all(
        np.allclose(a, b) for a, b in zip(values(z, y), values(-z, 1 - y), strict=True)
    )
    t, d = compare(
        z,
        y,
        ["flat", "right", "wrong"],
        "flat",
        np.arange(len(y)) % 2,
        "unit",
        lambda: None,
    )
    assert (
        np.allclose(d.std(axis=0), 0)
        and t["wrong_shrink"][1] > 0
        and t["right_shrink"][2] < 0
    )
    return {
        "reversal": True,
        "null": 0.5,
        "plant": 1.0,
        "opposite": 0.0,
        "parity": True,
    }
