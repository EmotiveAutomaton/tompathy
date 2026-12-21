"""TP238. Diagonal Gaussian emissions. All likelihoods filter forward, never smooth test rows."""

import time

import numpy as np
import word_table_lane as lane
from r43_lock import seed
from rapid_gpu import require_pin
from scipy.special import gammaln


def smooth(x, gap):
    live = gap >= 0
    n = np.arange(x.shape[1])[None, :, None]
    prev = np.roll(x, 1, axis=1)
    prev[:, 0] = 0
    mean = (x.cumsum(1) - x) / np.maximum(n, 1)
    return live, mean, prev


def student(x, gap, param=None):
    live, mean, prev = smooth(x, gap)
    y = x - mean
    z = prev - mean
    if param is None:
        r = np.clip(
            (z[live] * y[live]).sum(0) / (z[live] ** 2).sum(0).clip(1e-8), -0.95, 0.95
        )
        scale = np.mean((y[live] - r * z[live]) ** 2, axis=0).clip(0.01) * 0.8
        for _ in range(4):
            err = (y[live] - r * z[live]) ** 2
            weight = 6 / (5 + err / scale)
            r = np.clip(
                np.sum(weight * z[live] * y[live], 0)
                / np.sum(weight * z[live] ** 2, 0).clip(1e-8),
                -0.95,
                0.95,
            )
            scale = np.mean(weight * (y[live] - r * z[live]) ** 2, 0).clip(0.01)
        return r, scale
    r, scale = param
    return np.sum(
        0.5 * np.log(5 * np.pi * scale)
        + gammaln(2.5)
        - gammaln(3)
        + 3 * np.log1p((y - r * z) ** 2 / (5 * scale)),
        axis=2,
    )


def bands(gap):
    return np.searchsorted([1, 6, 24, 168], gap, side="right")


def model(x, gap, method, k, params=None, iterations=5):
    live, _, prev = smooth(x, gap)
    n, t, _d = x.shape
    ar = method in [4, 6]
    static = method in [0, 2]
    if method == 5:
        group = bands(gap)
        ng = 5
    elif method == 6:
        group = (prev[:, :, 0] > 0).astype(int)
        ng = 2
    else:
        group = np.zeros((n, t), int)
        ng = 1
    train = params is None
    if train:
        # Initialize from a leading principal direction on fitting writers only.
        v = x[live]
        direction = np.linalg.eigh(np.cov(v.T))[1][:, -1]
        q = np.quantile(v @ direction, (np.arange(k) + 0.5) / k)
        loc = v.mean(0) + q[:, None] * direction
        slope = np.zeros_like(loc)
        var = np.tile(v.var(0).clip(0.01), (k, 1))
        start = np.ones(k) / k
        trans = np.tile(np.eye(k) * 0.8 + 0.2 / k, (ng, 1, 1))
    else:
        loc, slope, var, start, trans = params
    for _ in range(iterations if train else 1):
        density = np.empty((n, t, k))
        for j in range(k):
            density[:, :, j] = -0.5 * (
                np.log(2 * np.pi * var[j])
                + np.square(x - loc[j] - prev * slope[j]) / var[j]
            ).sum(2)
        offset = density.max(-1)
        em = np.exp(density - offset[:, :, None])
        if static:
            post = em * start
            norm = post.sum(-1)
            post /= norm[:, :, None]
        else:
            post = np.empty_like(em)
            norm = np.empty((n, t))
            for h in range(t):
                p = (
                    start
                    if h == 0
                    else np.einsum("ni,nij->nj", post[:, h - 1], trans[group[:, h]])
                )
                m = em[:, h] * p
                norm[:, h] = m.sum(1)
                post[:, h] = m / norm[:, h, None]
        if not train:
            return -np.log(norm) - offset
        if not static:
            counts = np.full_like(trans, 0.5)
            for h in range(t - 1, 0, -1):
                ix = np.where(live[:, h])[0]
                joint = post[ix, h - 1, :, None] * trans[group[ix, h]]
                joint *= post[ix, h, None, :] / joint.sum(1, keepdims=True).clip(1e-30)
                post[ix, h - 1] = joint.sum(2)
                for g in range(ng):
                    counts[g] += joint[group[ix, h] == g].sum(0)
            trans = counts / counts.sum(2, keepdims=True)
        u = post[live]
        w = u.sum(0).clip(1e-8)[:, None]
        first = u.sum(0) if static else post[:, 0].sum(0)
        start = (first + 0.5) / (first.sum() + k * 0.5)
        y = x[live]
        z = prev[live]
        my = u.T @ y / w
        mz = u.T @ z / w
        if ar:
            slope = np.clip(
                (u.T @ (z * y) / w - my * mz) / (u.T @ (z * z) / w - mz**2).clip(0.001),
                -0.95,
                0.95,
            )
        loc = my - slope * mz
        for j in range(k):
            var[j] = (u[:, j] @ np.square(y - loc[j] - slope[j] * z) / w[j]).clip(0.01)
    return loc, slope, var, start, trans


def comparison(x, gap, label, check):
    g = np.random.default_rng(seed(label))
    fit, choose, test = np.split(
        g.permutation(len(x)), [int(0.4 * len(x)), len(x) // 2]
    )
    losses = {}

    def avg(a, ix):
        mask = gap[ix] >= 0
        return (a * mask).sum(1) / mask.sum(1)

    baseline = student(x[fit], gap[fit])
    losses[1] = avg(student(x[test], gap[test], baseline), test)
    chosen = {}
    for k in (2, 3, 4):
        for method in (2, 3, 4, 5, 6):
            check()
            p = model(x[fit], gap[fit], method, k)
            val = avg(model(x[choose], gap[choose], method, k, p), choose).mean()
            best = 2 if method == 2 else 3
            if best not in chosen or val < chosen[best][0]:
                chosen[best] = (val, method, k, p)
    for a, (_, method, k, p) in chosen.items():
        losses[a] = avg(model(x[test], gap[test], method, k, p), test)
    delta = np.stack([losses[1] - losses[3], losses[2] - losses[3]], axis=1)
    assert np.isfinite(delta).all()
    lo = np.quantile(
        delta[g.integers(len(delta), size=(2000, len(delta)))].mean(1), 0.025, axis=0
    )
    return {
        "call": bool(np.all((lo > 0) & (delta.mean(0) >= 0.005))),
        "gain": delta.mean(0).tolist(),
        "low": lo.tolist(),
        "method": chosen[3][1],
        "states": chosen[3][2],
    }


def data(root):
    b = lane.read(root / "results/TP236-bind.json")["result"]
    require_pin(root / "talk.npz", b["talkPin"])
    with np.load(root / "talk.npz") as z:
        u = z["u"]
        t = z["t"]
        v = z["ten"]
    order = np.lexsort((t, u))
    groups = [
        i[:200] for i in np.split(order, np.cumsum(np.bincount(u))[:-1]) if len(i) >= 40
    ]
    dev = np.random.default_rng(seed("238-talk-roster")).permutation(len(groups))[
        : len(groups) // 2
    ]
    pos = np.concatenate([groups[i] for i in dev])
    z = (v - v[pos].mean(0)) / v[pos].std(0).clip(0.00001)
    pca = np.linalg.eigh(np.cov(z[pos].T))[1][:, -4:]
    gap = np.full((len(groups), 200), -1.0)
    x = np.zeros((len(groups), 200, 4))
    for j, ix in enumerate(groups):
        gap[j, : len(ix)] = np.r_[0, np.diff(t[ix]) / 3600]
        x[j, : len(ix)] = z[ix] @ pca
    x = x[dev]
    gap = gap[dev]
    x /= x[gap >= 0].std(0)
    params = student(x, gap)
    lag = np.array(
        [
            np.corrcoef(x[:, 1:, j][gap[:, 1:] >= 0], x[:, :-1, j][gap[:, 1:] >= 0])[
                0, 1
            ]
            for j in range(4)
        ]
    ).clip(0.01, 0.98)
    return gap, params, lag


def simulate(source, k, stay, level, label):
    roster, (rho, scale), lag = source
    g = np.random.default_rng(seed(label))
    gap = roster[g.integers(len(roster), size=500)]
    x = g.normal(size=(*gap.shape, 4))
    if k == 0:
        x = g.standard_t(5, size=x.shape) * np.sqrt(scale)
        sums = x[:, 0].copy()
        for t in range(1, 200):
            m = sums / t
            x[:, t] += m + rho * (x[:, t - 1] - m)
            sums += x[:, t]
    elif k == 1:
        for t in range(1, 200):
            x[:, t] = lag * x[:, t - 1] + np.sqrt(1 - lag * lag) * x[:, t]
    else:
        modes = (np.eye(k, 4) - np.eye(k, 4).mean(0)) * level / np.sqrt(2)
        hidden = g.integers(k, size=len(x))
        for t in range(200):
            if t:
                switch = g.random(len(x)) >= stay
                hidden[switch] = (
                    hidden[switch] + g.integers(1, k, size=switch.sum())
                ) % k
            x[:, t] += modes[hidden]
    x[gap < 0] = 0
    return x, gap


def run(root, check, deep=False):
    src = data(root)
    unit = "TP238-cal" + ("-deep" if deep else "")
    out = root / unit
    out.mkdir(exist_ok=True)
    code = lane.pin(__file__)
    cells = [(0, 0, 0), (1, 0, 0)] + [
        (k, r, h) for k in [2, 3] for r in [0.9, 0.97] for h in [0.5, 1, 1.5]
    ]
    total = 1400 if deep else 220
    done = 0
    tab = []
    for i, (k, r, h) in enumerate([cells[-1], *cells], -1):
        n = 1 if i < 0 else 100 if deep else 50 if i < 2 else 10
        calls = 0
        for j in range(n):
            check()
            f = out / f"{i}-{j}.json"
            name = f"{unit}:{i}:{j}"
            if not f.exists():
                start = time.monotonic()
                result = comparison(
                    *simulate(src, k, r, h, name), name + ":split", check
                )
                lane.write(
                    f,
                    {
                        "result": result,
                        "seconds": time.monotonic() - start,
                        "code": code,
                    },
                )
            e = lane.read(f)
            assert e["code"] == code
            if i < 0:
                pilot = e["seconds"]
            else:
                done += 1
                calls += int(e["result"]["call"])
            lane.write(
                out / "progress.json",
                {
                    "cell": i,
                    "verified": done,
                    "sets": total,
                    "pilot": pilot,
                    "projectionHours": pilot * total / 3600,
                    "seconds": e["seconds"],
                    "at": lane.now(),
                    "table": tab,
                },
            )
        if i >= 0:
            tab.append([k, r, h, n, calls])
    false = tab[0][-1] + tab[1][-1]
    ok = false <= (20 if deep else 10)
    for j in (2, 5, 8, 11):
        hits = [r[-1] for r in tab[j : j + 3]]
        ok = (
            ok
            and hits[0] <= hits[1] <= hits[2]
            and hits[-1] > hits[0]
            and hits[-1] >= 0.8 * tab[j][3]
        )
    return {
        "passed": bool(ok),
        "table": tab,
        "false": false,
        "pilot": pilot,
        "projectionHours": pilot * total / 3600,
        "writerCount": 500,
        "source": "talk development lengths and gaps",
    }
