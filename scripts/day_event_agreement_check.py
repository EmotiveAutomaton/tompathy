"""Independent report-weighted kappa and midrank correlations for five response levels."""

import numpy as np
from tompathy_engine.eval.readers.person_halves import summary


def statistics(a, b, weights):
    total = weights.sum()
    ca = np.bincount(a, weights, minlength=5)
    cb = np.bincount(b, weights, minlength=5)
    expected = ca @ cb / total
    k = (
        (weights[a == b].sum() - expected) / (total - expected)
        if total > expected
        else np.nan
    )
    # Mean rank of all observations tied on each level, centred on its weighted mean.
    ranks_a = np.cumsum(ca) - 0.5 * (ca + total)
    ranks_b = np.cumsum(cb) - 0.5 * (cb + total)
    u, v = ranks_a[a], ranks_b[b]
    norm = np.sqrt((weights @ (u * u)) * (weights @ (v * v)))
    rho = (weights @ (u * v)) / norm if norm else np.nan
    return k, rho


def compare(left, right, authors, check):
    mask = np.isfinite(left) & np.isfinite(right)
    a, b = left[mask].astype(int) - 1, right[mask].astype(int) - 1
    people, owner = np.unique(authors[mask], return_inverse=True)
    n = len(people)
    point = statistics(a, b, np.ones(len(a)))
    rng = np.random.default_rng(23)
    draws = []
    if n >= 2:
        for _ in range(40):
            check()
            for freq in rng.multinomial(n, np.full(n, 1 / n), size=50):
                draws.append(statistics(a, b, freq[owner].astype(float)))
    samples = np.asarray(draws).reshape(-1, 2)
    rho = summary(point[1], samples[:, 1])
    rho.update(reports=len(a), writers=n)
    return {
        "submitted": len(left),
        "paired": len(a),
        "writers": n,
        "counts": np.bincount(a * 5 + b, minlength=25).reshape(5, 5).tolist(),
        "kappa": summary(point[0], samples[:, 0]),
        "rank": rho,
        "exactAgreement": float(np.count_nonzero(a == b) / len(a)),
    }
