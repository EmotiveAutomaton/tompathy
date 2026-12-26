"""Nested train-only projections, ridge tuning and held-out temperature selection."""

import numpy as np
from r46_fair import positive
from scipy.special import expit

GRID = (0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0, 100000.0)
ORTHO = (1.0, 10.0, 100.0, 1000.0, 10000.0, 100000.0, np.inf)


def project(x, y, train):
    design = np.column_stack((np.ones(len(x)), x))
    coef = np.linalg.lstsq(design[train], y[train], rcond=None)[0]
    residual = y - design @ coef
    cov = np.max(np.abs(design[train].T @ residual[train])) / train.sum()
    assert cov < 1e-7
    return residual, coef, cov


def loss(y, t):
    return np.logaddexp(0, t) - t * y


def norm(x, train):
    return (x - x[train].mean(0)) / np.maximum(1e-8, x[train].std(0))


def path(x, y, train, test):
    x = norm(x, train)
    a = x[train]
    mu = y[train].mean().clip(0.001, 0.999)
    w, v = np.linalg.eigh(a.T @ a)
    b = v @ ((v.T @ (a.T @ (y[train] - mu)))[:, None] / (w[:, None] + GRID))
    logits = (x[test] @ b) / (mu * (1 - mu))
    temps = np.array([0.125, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2, 3, 4, 6, 8, 16])
    return np.log(mu / (1 - mu)) + (logits[:, :, None] / temps).reshape(len(logits), -1)


def nested(x, y, train, test, fold):
    scores = []
    for i in np.unique(fold[train]):
        v = train & (fold == i)
        logits = path(x, y, train & ~v, v)
        scores.append(loss(y[v, None], logits).sum(0))
    col = int(np.argmin(sum(scores)))
    return path(x, y, train, test)[:, col]


def calibration_error(y, p):
    return sum(abs((y - p)[k].sum()) for k in np.array_split(np.argsort(p), 10)) / len(
        y
    )


def room_panel(r, dose, world):
    # Three inner folds and a disjoint validation panel. The target is a binary event.
    # 640 observations per equal-frequency validation bin, separate from inner fits.
    n = 16000
    a = r.normal(size=(n, 38))
    raw = 0.55 * a[:, :5] + r.normal(size=(n, 5))
    d = raw * a[:, 5:10]
    style = r.normal(size=(n, 10))
    signal = a[:, :4].mean(1)
    if world == 1:
        group = np.arange(n) // 8
        style = r.normal(size=(n // 8, 10))[group]
        signal = signal + r.normal(0, 0.5, n // 8)[group]
    elif world == 2:
        t = d.sum(1)
        signal = signal + dose * t / t.std()
    y = (r.random(n) < expit(signal)).astype(float)
    train = np.arange(n) < 9600
    test = ~train
    fold = (np.arange(n) // 8) % 3
    x = np.column_stack((a, style))
    full = np.column_stack((x, raw, d))
    _, _, cov = project(full, np.column_stack((raw, style)), train)
    b = nested(x, y, train, test, fold)
    m = nested(full, y, train, test, fold)
    gain = loss(y[test], b) - loss(y[test], m)
    return (
        positive(gain.reshape(-1, 8).mean(1), 0.005),
        calibration_error(y[test], expit(m)),
        cov,
    )
