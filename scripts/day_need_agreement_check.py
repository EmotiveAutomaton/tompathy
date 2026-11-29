"""Independent nominal agreement from per-writer marginals and numbers of matches."""

from fractions import Fraction

import numpy as np


def verify(a, b, writer, size, check):
    keys, index = np.unique(writer, return_inverse=True)
    n = len(keys)
    obs = np.bincount(index[a == b], minlength=n)
    left = np.bincount(index * size + a, minlength=n * size).reshape(n, size)
    right = np.bincount(index * size + b, minlength=n * size).reshape(n, size)
    matrix = np.bincount(size * a + b, minlength=size * size).reshape(size, size)
    rng = np.random.default_rng(23)

    def score(weight):
        l, r = weight @ left, weight @ right
        count = l.sum(axis=1)
        expected = (l * r).sum(axis=1) / count**2
        agreement = weight @ obs / count
        return np.divide(
            agreement - expected,
            1 - expected,
            out=np.full(len(count), np.nan),
            where=expected != 1,
        )

    point = score(np.ones((1, n)))[0]
    draws = []
    for _ in range(40):
        check()
        draws.extend(score(rng.multinomial(n, np.full(n, 1 / n), size=50)))
    kept = np.asarray(draws)[np.isfinite(draws)]
    tier = "unavailable"
    if np.isfinite(point):
        tier = "unused" if point < 0.4 else "descriptive" if point < 0.6 else "usable"
    return {
        "n": len(index),
        "writers": len(keys),
        "confusion": matrix.tolist(),
        "tier": tier,
        "kappa": {
            "value": float(point) if np.isfinite(point) else None,
            "interval": np.percentile(kept, [2.5, 97.5]).tolist()
            if len(kept)
            else None,
            "validDraws": len(kept),
        },
    }


def verify_bw(a, b, writer, size, check):
    result = verify(a, b, writer, size, check)
    n = len(a)
    expected = sum(
        Fraction(int(np.sum(a == level)), n) * Fraction(int(np.sum(b == level)), n)
        for level in range(size)
    )
    if expected == 1:
        result["tier"] = "unavailable"
    else:
        k = (Fraction(int(np.count_nonzero(a == b)), n) - expected) / (1 - expected)
        result["tier"] = (
            "unused"
            if k < Fraction(2, 5)
            else "descriptive"
            if k < Fraction(3, 5)
            else "usable"
        )
    return result
