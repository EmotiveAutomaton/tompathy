"""Coordinate-order invariant diagnostics on unselected simplex ticks."""
import numpy as np
from scipy.linalg import helmert
from scipy.special import softmax


def scores(p):
    x = np.asarray(p, dtype=float)
    if x.ndim != 3 or x.shape[-1] < 6 or not (np.all(x > 0) and np.allclose(x.sum(-1), 1)):
        raise ValueError("Expected positive simplexes, at least six coordinates")
    worlds, n, k = x.shape
    purity = (x.max(-1) / np.linalg.norm(x, axis=-1)).mean(-1)
    i, j = np.triu_indices(k, 1)
    cross = np.sort((x.transpose(0, 2, 1) @ x)[:, i, j] / n, axis=1)
    head = cross[:, -int(np.ceil(len(i) * .20)):].mean(1)
    tail = cross[:, :len(i)//2].mean(1)
    cavity = np.log2((1e-4 + head) / (1e-4 + tail))
    active = x > .15
    # Independent Bernoulli marginals. Keep only masses at 0, 1 and 2.
    pmf = np.zeros((worlds, 3))
    pmf[:, 0] = 1.
    for rate in active.mean(axis=1).T:
        prior = pmf * rate[:, None]
        pmf -= prior
        pmf[:, 1:] += prior[:, :-1]
    deficit = 1 - pmf.sum(1) - (active.sum(-1) >= 3).mean(1)
    return np.stack([purity, cavity, deficit], axis=1)


def rivals(train):
    x = np.asarray(train)
    h = helmert(x.shape[1])
    z = np.log(x) @ h.T
    cov = np.cov(z, rowvar=False)
    values, axes = np.linalg.eigh(cov)
    if values[0] <= 0:
        raise ValueError("Singular full-rank rival")
    compact = values.copy()
    compact[:-4] = values[:-4].mean()
    return h, z.mean(0), [np.sqrt(d)[:, None] * axes.T for d in (values, compact)]


def qualify(train, test, rng):
    h, mu, factors = rivals(train)
    observed = scores(test[None])[0]
    margins = []
    for factor in factors:
        ref = rng.standard_normal((39, len(test), len(mu))) @ factor
        distribution = scores(softmax((ref + mu) @ h, axis=-1))
        # 2/40 upper tail: the maximum or second largest observed rank.
        margins.append(observed - np.sort(distribution, axis=0)[-2])
    return bool(np.min(margins) > 0), np.array(margins)
