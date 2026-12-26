"""Speaker-held-out Student mixtures and separate acoustic blocks. No trend prefilter."""

import numpy as np
from r46_fair import positive
from r46_lock import seed
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from scipy.special import gammaln, logsumexp


def dens(x, c, s, nu=5):
    p = x.shape[1]
    q = cdist(x, c, "sqeuclidean") / s
    return (
        gammaln((nu + p) / 2)
        - gammaln(nu / 2)
        - p / 2 * np.log(nu * np.pi * s)
        - (nu + p) / 2 * np.log1p(q / nu)
    )


def centers(x, k):
    # Agglomerate overcomplete centres. No initial label, preferred K or lagged target.
    from scipy.cluster.hierarchy import fcluster, linkage

    groups = fcluster(linkage(x, method="ward"), k, criterion="maxclust")
    return np.stack([x[groups == j].mean(0) for j in np.unique(groups)])


def select(x, y, ks=range(8, 19)):
    from scipy.cluster.hierarchy import fcluster, linkage

    # Shared train-only whitening for each candidate and its matched continuum.
    p = x.shape[1]
    mu = x.mean(0)
    cov = np.cov(x.T) + np.eye(p) * 1e-6
    vals, vec = np.linalg.eigh(cov)
    scale = vec / np.sqrt(vals)
    a = (x - mu) @ scale
    b = (y - mu) @ scale

    def baseline():
        s = 0.6
        for _ in range(8):
            radius = np.square(a).sum(1)
            s = np.mean(radius * (5 + p) / (5 + radius / s)) / p
        return dens(b, np.zeros((1, p)), s)[:, 0]

    ref = baseline()
    n = len(a)
    tree = linkage(a, method="ward")
    curves = []
    for k in ks:
        labels = fcluster(tree, k, criterion="maxclust") - 1
        prob = np.eye(k)[labels]
        c = (prob.T @ a) / prob.sum(0)[:, None]
        s = np.mean((a - c[labels]) ** 2) * 0.8
        for _ in range(9):
            old = c
            s = max(s, 1e-6)
            q = dens(a, c, s)
            prob = np.exp(q - logsumexp(q, axis=1, keepdims=True))
            wt = prob * (5 + p) / (5 + cdist(a, c, "sqeuclidean") / s)
            c = (wt.T @ a) / wt.sum(0)[:, None].clip(1e-10)
            s = (wt * cdist(a, c, "sqeuclidean")).sum() / (n * p)
            if np.max(abs(old - c)) < 1e-5:
                break
        gain = logsumexp(dens(b, c, max(s, 1e-6)), axis=1) - np.log(k) - ref
        curves.append((k, gain, c @ np.linalg.inv(scale) + mu))
    return max(curves, key=lambda x: x[1].mean()), curves


def stability(a, b):
    cosine = 1 - cdist(a, b, "cosine")
    u, v = linear_sum_assignment(-cosine)
    return float(cosine[u, v].mean())


def ridge(x, y, train, test, blocks):
    # One variance component per block. Optimize the held validation error, never test.
    pos = np.flatnonzero(train)
    fit = pos[: len(pos) * 2 // 3]
    valid = pos[len(fit) :]
    lams = [100.0] * len(blocks)

    def solve(ix, hold):
        z = (x - x[ix].mean(0)) / x[ix].std(0).clip(1e-8)
        mu = y[ix].mean()
        b = np.linalg.solve(
            z[ix].T @ z[ix] + np.diag(np.repeat(lams, blocks)), z[ix].T @ (y[ix] - mu)
        )
        return z[hold] @ b + mu

    for j in range(len(lams)):
        scores = []
        for penalty in (1.0, 10.0, 100.0, 1000.0, 1e5, 1e10):
            lams[j] = penalty
            scores.append((np.mean((solve(fit, valid) - y[valid]) ** 2), penalty))
        lams[j] = min(scores)[1]
    return solve(train, test)


def voice(r, dose):
    n = 2400
    x = r.normal(size=(n, 12))
    nuisance = r.normal(size=(n // 8, 2))[np.arange(n) // 8]
    a = r.standard_t(6, size=(n, 26))
    a[:, :2] += nuisance + np.array([1.0, 2.0])
    a[:, 4:] += 0.32 * a[:, 2:3]
    z = r.standard_t(6, size=(n, 12))
    partner = r.standard_t(6, size=(n, 8))
    full = np.column_stack((x, a, z, partner))
    signal = a[:, 2] - a[:, 3] + partner[:, 0] + z[:, 1]
    y = x[:, :4].mean(1) + dose * signal / signal.std() + r.normal(size=n)
    train = np.arange(n) < 1600
    baseline = ridge(x, y, train, ~train, [12])
    dual = ridge(full, y, train, ~train, [12, 26, 12, 8])
    gain = ((y[~train] - baseline) ** 2 - (y[~train] - dual) ** 2) / 2
    return positive(gain.reshape(-1, 8).mean(1), 0.005), gain.mean()


def geometry(r, k, ks):
    n = 900
    # The same ten-dimensional observation space in both worlds.
    noise = r.normal(size=(n, 10)) / np.sqrt(r.chisquare(5, (n, 1)) / 5)
    if k:
        means = r.normal(size=(k, 10))
        means /= np.linalg.norm(means, axis=1, keepdims=True)
        memberships = r.dirichlet(np.full(k, 0.008), size=n)
        x = memberships @ means + 0.105 * noise
    else:
        x = noise
    (best, gain, _c), _ = select(x[:600], x[600:], ks)
    return int(best), bool(positive(gain.reshape(-1, 3).mean(1), 0.005))


def audit(i, deep=False):
    r = np.random.default_rng(seed(f"270:acoustic:{i}"))
    k = (9, 10, 13, 16)[i % 4]
    ks = range(6, 25) if deep else range(8, 19)
    a = voice(r, 0)
    null, hit = geometry(r, 0, ks)
    b = voice(r, 0.25)
    estimate, beats = geometry(r, k, ks)
    return [a, (hit, null), b, (abs(estimate - k) <= 1 and beats, estimate)]
