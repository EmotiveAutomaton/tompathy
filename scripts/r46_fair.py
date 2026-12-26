"""Scale-aware selectors. Shape is room by participant by alternative."""

import numpy as np
from scipy.special import softmax


def winners(u, mu, sd, floor, kappa):
    z = (u - mu) / np.maximum(sd, 1e-9)
    _n, _, c = z.shape
    raw = u.sum(1)
    pair = (u[:, :, :, None] > u[:, :, None, :]).sum(1)
    win = np.where(pair > pair.transpose(0, 2, 1), pair, 0)
    for j in range(c):
        win = np.maximum(win, np.minimum(win[:, :, j, None], win[:, None, j, :]))
    unbeaten = (win >= win.transpose(0, 2, 1)).all(2)
    sch = unbeaten.argmax(1)
    lex = np.lexsort(np.sort(z, axis=1)[:, ::-1].transpose(1, 0, 2), axis=-1)
    a = lex[:, -1]
    feasible = (u > floor).all(1)
    scale = np.maximum(1e-9, (u - floor).max(2, keepdims=True))
    rel = np.maximum(1e-12, (u - floor) / scale)

    def guard(x):
        return np.where(feasible.any(1), np.where(feasible, x, -np.inf).argmax(1), a)

    b = guard(np.log(rel).sum(1))
    ks = guard(rel.min(1))
    kind = guard(((1 + kappa.sum(1))[:, :, None] * z).sum(1))
    return np.stack([raw.argmax(1), sch, a, b, kind, ks], axis=1)


def choice_loss(calls, truth, c):
    # Equal-strength smoothed categorical forecast for each decision rule.
    return -np.log(0.5 / c + 0.5 * (calls == truth[:, None]))


def positive(x, margin=0):
    x = np.asarray(x)
    return bool(
        x.mean() >= margin and x.mean() > 1.96 * x.std(ddof=1) / np.sqrt(len(x))
    )


def room(r, dose, world, amplify=3):
    n = 500
    common = r.normal(0.5, 0.35, (n, 1, 5))
    u = common + r.normal(0, 0.14, (n, 4, 5))
    k = r.uniform(0, 1, (n, 4, 4)) * (1 - np.eye(4))
    best = u[:, :3].sum(1).argmax(1)
    j = np.arange(n)
    if world == 0:
        u = np.repeat(common, 4, 1)
    if world == 2:
        # The minority rating is put below its floor on the actual majority leader.
        u[j, 3, best] = 0.3 - 0.35 * dose
    mu = np.full((n, 4, 1), 0.5)
    sd = np.full_like(mu, 0.35)
    floor = np.full_like(mu, 0.3)
    chosen = winners(u, mu, sd, floor, k)
    mult = np.ones_like(mu)
    mult[j, r.integers(4, size=n), 0] = amplify
    scaled = winners(mu + mult * (u - mu), mu, sd * mult, mu + mult * (floor - mu), k)
    assert np.array_equal(chosen[:, 1:], scaled[:, 1:])
    if world == 0:
        assert (chosen == chosen[:, :1]).all()
    held = u + r.normal(0, 0.045, u.shape)
    if world == 1:
        held = held[j[:, None], r.permuted(np.tile(np.arange(4), (n, 1)), axis=1)]
        held = np.take_along_axis(held, r.random((n, 1, 5)).argsort(-1), axis=2)
    ok = (held > 0.3).all(1)
    score = (held * (1 + k.sum(1)[:, :, None])).mean(1) + ok * (
        0.35 + 2 * dose if world == 2 else 0.35
    )
    y = (softmax(score * 5, axis=1).cumsum(1) < r.random((n, 1))).sum(1)
    loss = choice_loss(chosen, y, 5)
    hit = ok[j[:, None], chosen].astype(float)
    call = positive(loss[:, 0] - loss[:, 3:5].mean(1), 0.005) and positive(
        hit[:, 3:5].mean(1) - hit[:, 0], 0.02
    )
    return call, float((chosen[:, 0] != scaled[:, 0]).mean()), float((best == 0).mean())
