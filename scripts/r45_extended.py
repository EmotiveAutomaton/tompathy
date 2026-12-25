"""Six causal feature families for the separate synthetic four-horizon comparison."""

import numpy as np
from r45_dynamics import distances, prototype, smooth
from scipy.linalg import eigh
from scipy.special import expit, gammaln, log_ndtr, softmax
from scipy.stats import gamma, nbinom

EXTRA = ("tobit", "wasserstein", "duration", "changepoint", "slow", "option")


def tobit(x, k, n):
    z = np.clip(x, -1.0, 1.0)
    c = prototype(z[:n].reshape(-1, z.shape[-1]), k, archetypes=True)
    noise = 0.55
    inside = (z > -1.0) & (z < 1.0)
    high = z >= 1.0
    low = z <= -1.0
    # Constants are shared by all vertices at a given observation.
    logp = ((z * inside) @ c.T - 0.5 * inside.astype(float) @ (c * c).T) / (
        noise * noise
    )
    logp += (
        high.astype(float) @ log_ndtr((c - 1) / noise).T
        + low.astype(float) @ log_ndtr((-1 - c) / noise).T
    )
    prob = softmax(logp, axis=-1)
    filt = smooth(prob, 0.18)
    return np.concatenate((prob, filt, filt @ c), axis=-1)


def simplex(v):
    ranked = np.sort(v, axis=1)[:, ::-1]
    cutoff = (ranked.cumsum(1) - 1) / np.arange(1, v.shape[1] + 1)
    active = (ranked > cutoff).sum(1) - 1
    return np.maximum(0, v - cutoff[np.arange(len(v)), active, None])


def wasserstein(judgments, k, n):
    # Each dimension is an equal-weight empirical quantile sample.
    quantiles = np.sort(judgments, axis=-1)
    q = quantiles.reshape(-1, quantiles.shape[-2] * quantiles.shape[-1]) / np.sqrt(
        quantiles.shape[-1]
    )
    vertices = prototype(q[: n * judgments.shape[1]], k, archetypes=True)
    gram = vertices @ vertices.T
    cross = q @ vertices.T
    a = np.full(cross.shape, 1.0 / k)
    lipschitz = max(1e-10, np.linalg.eigvalsh(gram)[-1])
    for _ in range(12):
        a = simplex(a + (cross - a @ gram) / lipschitz)
    assert np.max(abs(a.sum(1) - 1)) < 1e-10
    mass = a.reshape(*judgments.shape[:2], k)
    return np.concatenate([mass, smooth(mass, 0.14)], axis=-1)


def duration(x, c):
    edges = np.arange(33, dtype=float)
    prob = 0.5 * (
        np.diff(gamma.cdf(edges, a=2.0, scale=4.5)) + nbinom.pmf(edges[:-1], n=2, p=0.2)
    )
    prob /= prob.sum()
    hazard = prob / np.cumsum(prob[::-1])[::-1]
    k = len(c)
    # The emission kernel affects only the filtered features, never the scoring density.
    evidence = softmax(-distances(x, c) / (2 * x.shape[-1] * 0.6), axis=-1)
    age = np.zeros((len(x), k, len(prob)))
    age[:, :, 0] = 1.0 / k
    outputs = []
    for t in range(x.shape[1]):
        if t:
            renew = age @ hazard
            age[:, :, 1:] = age[:, :, :-1] * (1 - hazard[:-1])
            age[:, :, 0] = np.maximum(renew.sum(1, keepdims=True) - renew, 0.0) / (
                k - 1
            )
        age *= np.maximum(evidence[:, t, :, None], 1.0e-100)
        age /= age.sum((1, 2), keepdims=True)
        outputs.append(
            np.column_stack([age.sum(2), age.sum(1) @ (edges[1:] / len(prob))])
        )
    return np.stack(outputs, axis=1)


def changepoint(x, k):
    # A truncated online run-length filter. A completed final bin must restart.
    hazard = np.full(k, 0.10)
    hazard[-1] = 1.0
    l = np.arange(k, dtype=float)
    strength = 1 + l
    df = 5 + l
    constant = gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * np.log(np.pi * df)
    sums = np.zeros((len(x), k, x.shape[2]))
    squares = np.zeros_like(sums)
    posterior = np.zeros((len(x), k))
    states = []
    for t in range(x.shape[1]):
        obs = x[:, t, None, :]
        mu = sums / strength[:, None]
        v = (
            (3.0 + np.maximum(0.0, squares - sums * mu))
            * (strength[:, None] + 1)
            / (strength * df)[:, None]
        )
        score = (
            constant[:, None]
            - 0.5 * np.log(v)
            - 0.5 * (df[:, None] + 1) * np.log1p((obs - mu) ** 2 / (df[:, None] * v))
        )
        if t == 0:
            p = np.zeros((len(x), k))
            p[:, 0] = 1.0
        else:
            p = np.column_stack(
                (posterior @ hazard, posterior[:, :-1] * (1 - hazard[:-1]))
            )
        logp = np.full_like(p, -np.inf)
        np.log(p, out=logp, where=p > 0)
        posterior = softmax(logp + score.sum(2), axis=1)
        sums += obs
        squares += obs * obs
        states.append(np.column_stack((posterior, posterior @ l)))
        sums[:, 1:] = sums[:, :-1].copy()
        squares[:, 1:] = squares[:, :-1].copy()
        sums[:, 0] = squares[:, 0] = 0.0
    return np.stack(states, axis=1)


def slow_layer(x, n, k):
    a = x - x[:n].mean((0, 1))
    level = a[:n].reshape(-1, x.shape[2])
    velocity = np.diff(a[:n], axis=1).reshape(-1, x.shape[2])
    vector = eigh(velocity.T @ velocity, level.T @ level + 0.01 * np.eye(x.shape[2]))[
        1
    ][:, :k]
    return (a @ vector) * np.sqrt(len(level))


def slow(x, n, k):
    def lower(z):
        return slow_layer(
            np.concatenate((z, np.tanh(z), z * z, smooth(z, 0.18)), axis=-1), n, k
        )

    a, b = [lower(v) for v in np.split(x, 2, axis=-1)]
    return slow_layer(np.concatenate((a, b, a * b), axis=-1), n, k)


def option(x, c, n):
    # Continuation values use only adjacent observations within a training episode.
    z = np.concatenate([np.ones((*x.shape[:2], 1)), x, smooth(x, 0.15)], axis=-1)
    a = z[:n, :-1].reshape(-1, z.shape[2])
    b = z[:n, 1:].reshape(-1, z.shape[2])
    fit = np.linalg.solve(a.T @ a + np.eye(a.shape[1]), a.T)
    d = distances(x[:n], c) / x.shape[2]
    improvement = (d[:, :-1] - d[:, 1:]).reshape(-1, len(c))
    value = fit @ improvement
    for _ in range(12):
        future = b @ value
        value = fit @ (
            improvement + 0.90 * np.maximum(future, future.max(1, keepdims=True) - 0.15)
        )
    v = z @ value
    advantage = v.max(-1, keepdims=True) - 0.15 - v
    terminate = expit(advantage / 0.1)
    preference = softmax(v / 0.15, axis=-1)
    occupancy = preference[:, 0]
    outputs = []
    for t in range(x.shape[1]):
        change = occupancy * terminate[:, t]
        occupancy = occupancy - change + preference[:, t] * change.sum(1, keepdims=True)
        outputs.append(np.column_stack((occupancy, terminate[:, t], change.sum(1))))
    return np.stack(outputs, axis=1)


def variants(x, judgments, k, n):
    centre = prototype(smooth(x, 0.32)[:n].reshape(-1, x.shape[2]), k)
    yield tobit(x, k, n)
    yield wasserstein(judgments, k, n)
    yield duration(x, centre)
    yield changepoint(x, k)
    yield slow(x, n, k)
    yield option(x, centre, n)
