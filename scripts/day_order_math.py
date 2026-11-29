"""Numerical primitives for the registered report-order comparisons on either host."""

import numpy as np


def centres(scores, position):
    weights = scores - scores.min(1, keepdims=True)
    total = weights.sum(1)
    return np.divide(
        (weights * position[None, :, None]).sum(1),
        total,
        out=np.full_like(total, 0.5),
        where=total > 0,
    )


def ratios(numerator, denominator):
    return np.divide(
        numerator,
        denominator,
        out=np.full_like(numerator, np.nan, dtype=float),
        where=denominator > 0,
    )


def draws(n):
    return np.vstack(
        (
            np.ones(n),
            np.random.default_rng(23).multinomial(n, np.full(n, 1 / n), size=2000),
        )
    )


def estimate(values):
    value = values[0]
    draws = values[1:]
    valid = draws[np.isfinite(draws)]
    interval = np.quantile(valid, [0.025, 0.975]).tolist() if len(valid) else None
    result = {
        "value": float(value) if np.isfinite(value) else None,
        "interval": interval,
        "validDraws": len(valid),
    }
    if len(valid) > 1:
        se = float(np.std(valid, ddof=1))
        result.update(
            standardError=se,
            nearBar=min(abs(v) for v in interval) <= se,
            pAboveBar=float((1 + np.sum(valid - value >= value)) / (len(valid) + 1)),
        )
    return result
