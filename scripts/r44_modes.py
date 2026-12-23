"""TP249. Short-run forecasts on one-sided innovations. No resetting at a future break."""

import time

import numpy as np
import word_table_lane as lane
from r44_lock import seed
from scipy.signal import lfilter
from scipy.spatial.distance import cdist
from scipy.special import gammaln, softmax

K = (3, 4, 6, 8, 10, 12, 16)
MODELS = ("potts", "seqNMF", "switchAR", "prefix", "transport")
# Four coarse channel groupings and total negative activation. These are proxies.
COARSE = ((0, 9), (5, 9), (1, 3), (0, 3, 4), (4, 5, 6, 7, 8))


def simulate(rng, world, dose):
    n, t, d = 24, 72, 10
    eps = rng.standard_t(6, (n, t, d)) * 0.46
    levels = np.cumsum(rng.normal(0, 0.11, (n, t, d)), axis=1)
    y = levels + lfilter([1], [1, -0.65], eps, axis=1)
    if world == "shot":
        amp = (rng.random((n, t)) < 0.055) * rng.exponential(2, (n, t))
        y += lfilter([1], [1, -0.84], amp, axis=1)[:, :, None] * rng.normal(size=d)
    elif world != "drift":
        m = int(world)
        vertices = rng.normal(size=(m, d))
        vertices /= vertices.std(axis=1, keepdims=True)
        vertices *= np.linspace(0.72, 1.28, m)[:, None]
        centers = np.vstack([vertices, np.zeros(d)])
        event = rng.random((n, t)) < 0.22
        event[:, 0] = True
        pos = np.maximum.accumulate(event * np.arange(t), axis=1)
        fresh = rng.integers(m, size=(n, t))
        fresh[rng.random((n, t)) < 0.2] = m
        state = np.take_along_axis(fresh, pos, axis=1)
        y += centers[state] * dose
    return y, np.repeat([0, 1, 2], [10, 5, 9]), np.arange(n)


def drift(y, split):
    # Steady gain local-linear Kalman recursion expressed as an innovations filter.
    # L[t|t] = L[t|t-1]+a*e[t], trend[t] = trend[t-1]+b*e[t].
    x = y - y[:, :1]
    train = split == 0
    best = None
    d = x.shape[-1]
    nu = 6.0
    const = gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(nu * np.pi)
    for a, b in ((0.04, 0.001), (0.15, 0.008), (0.38, 0.03), (0.72, 0.08)):
        e = lfilter([1, -2, 1], [1, -(2 - a - b), 1 - a], x, axis=1)
        u, v = e[train, 4:-1], e[train, 5:]
        rho = np.clip((u * v).sum((0, 1)) / (1e-7 + (u * u).sum((0, 1))), -0.95, 0.95)
        z = e[:, 5:] - e[:, 4:-1] * rho
        sd = np.maximum(z[train].std((0, 1)), 1e-5)
        z = z / sd
        s = np.ones(d)
        for _ in range(4):
            t = z[train] ** 2
            s = np.sqrt(((nu + 1) * t / (nu + t / s**2)).mean((0, 1)) + 1e-9)
        ll = (const - np.log(s) - (nu + 1) / 2 * np.log1p((z / s) ** 2 / nu)).sum(2)
        score = ll[train].mean() - np.log(sd).sum()
        if best is None or score > best[0]:
            best = (score, z, ll, a, b)
    _, z, ll, a, b = best
    cov = np.cov(z[train].reshape(-1, d).T) + 1e-5 * np.eye(d)
    chol = np.linalg.cholesky(cov)
    gauss = (
        -0.5
        * (np.sum((z @ np.linalg.inv(chol.T)) ** 2, axis=2) + d * np.log(2 * np.pi))
        - np.log(np.diag(chol)).sum()
    )
    return z, ll, gauss, (a, b)


def centers(x, train, k):
    # Deterministic farthest-point starts followed by training-only Lloyd updates.
    z = x[train]
    keep = [int(np.argmin((z * z).sum(1)))]
    dist = np.full(len(z), np.inf)
    for _ in range(k - 1):
        dist = np.minimum(dist, ((z - z[keep[-1]]) ** 2).sum(1))
        keep.append(int(dist.argmax()))
    c = z[keep]
    for _ in range(5):
        near = cdist(z, c, "sqeuclidean").argmin(1)
        h = np.eye(k)[near]
        c = (h.T @ z + 0.01 * c) / (h.sum(0)[:, None] + 0.01)
    return c


def predictors(x, prev, train, k, which):
    # All features at t predict t+1. The NMF template spans two ordered steps.
    if which == "seqNMF":
        data = np.column_stack([prev, x])
        data = np.maximum(0, np.column_stack([data, -data]))
        fit = data[train]
        basis = fit[np.linspace(0, len(fit) - 1, k, dtype=int)] + 0.01
        a = np.ones((len(fit), k))
        for _ in range(7):
            a *= (fit @ basis.T) / (a @ (basis @ basis.T) + 1e-8)
            basis *= (a.T @ fit) / ((a.T @ a) @ basis + 1e-8)
        h = np.ones((len(x), k))
        for _ in range(5):
            h *= (data @ basis.T) / (h @ (basis @ basis.T) + 1e-8)
        return h
    if which == "prefix":
        # Fit each successive orthogonal prefix using only the training covariance.
        p = np.column_stack([x[:, ix].mean(1) for ix in COARSE])
        fine = np.column_stack((x, prev))
        eig = np.linalg.eigh(fine[train].T @ fine[train])[1][:, ::-1]
        return np.column_stack([p, fine @ eig[:, :k]])
    if which == "transport":
        # Exact one-dimensional Wasserstein-1 between simplex histograms on fixed channel order.
        f = np.cumsum(softmax(x, axis=1), axis=1)[:, :-1]
        c = centers(f, train, k)
        for _ in range(2):
            nearest = cdist(f[train], c, "cityblock").argmin(1)
            fit = f[train]
            for i in range(k):
                if np.any(nearest == i):
                    c[i] = np.median(fit[nearest == i], axis=0)
        return softmax(-cdist(f, c, "cityblock") / 0.18, axis=1)
    c = centers(x, train, k)
    if which == "potts":
        # A soft resting state competes with local memories of unequal depth and temperature.
        c = np.vstack([np.zeros(x.shape[1]), c])
        h = -0.5 * cdist(x, c, "sqeuclidean")
        temp = np.linspace(0.75, 1.65, k + 1)
        temp[0] = 2.0
        priors = np.bincount(h[train].argmax(1), minlength=k + 1) + 1.0
        return softmax(
            h / temp + np.log(priors) - x.shape[1] * np.log(temp) / 2, axis=1
        )
    # Filtered soft regimes, transition estimated with pseudocounts, state-specific AR.
    h = softmax(-0.5 * cdist(x, c, "sqeuclidean"), axis=1)
    before = softmax(-0.5 * cdist(prev, c, "sqeuclidean"), axis=1)
    trans = before[train].T @ h[train] + 0.5
    pred = before @ (trans / trans.sum(1, keepdims=True))
    state = h * pred
    state /= np.maximum(state.sum(1, keepdims=True), 1e-20)
    return np.column_stack(
        [state, (state[:, :, None] * x[:, None, :]).reshape(len(h), -1)]
    )


def density(features, y, train):
    # Shared conditional residual covariance with shrinkage, fully fitted on training data.
    x = features - features[train].mean(0)
    a = x[train]
    beta = np.linalg.solve(a.T @ a + 10 * np.eye(x.shape[1]), a.T @ y[train])
    r = y - x @ beta
    d = r.shape[1]
    cov = 0.85 * np.cov(r[train].T) + 0.15 * np.eye(d)
    l = np.linalg.cholesky(cov)
    return (
        -0.5 * (np.sum((r @ np.linalg.inv(l.T)) ** 2, axis=1) + d * np.log(2 * np.pi))
        - np.log(np.diag(l)).sum()
    )


def tournament(data, g, enabled=MODELS, check=None):
    y, part, group = data
    assert set(part) == {0, 1, 2} and all(
        len(set(part[group == i])) == 1 for i in np.unique(group)
    )
    z, base, cloud, ab = drift(y, part)
    d = z.shape[-1]
    x = np.clip(z[:, 1:-1].reshape(-1, d), -5, 5)
    y = z[:, 2:].reshape(-1, d)
    prev = np.clip(z[:, :-2].reshape(-1, d), -5, 5)
    base, cloud = base[:, 2:].mean(1), cloud[:, 2:].mean(1)
    train = np.repeat(part == 0, z.shape[1] - 2)
    dev = part == 1
    held = part == 2
    ids, who = np.unique(group[held], return_inverse=True)
    draws = g.integers(len(ids), size=(2000, len(ids)))

    def score(v):
        out = np.bincount(who, v[held]) / np.bincount(who)
        lower, upper = np.quantile(out[draws].mean(1), [0.025, 0.975])
        return [float(out.mean()), float(lower), float(upper)]

    answer = {}
    for method in enabled:
        if check:
            check()
        devs = []
        panels = []
        for k in K:
            h = predictors(x, prev, train, k, method)
            s = density(h, y, train).reshape(len(part), -1).mean(1)
            panels.append(s)
            devs.append(float((s - base)[dev].mean()))
        i = int(np.argmax(devs))
        left = score(panels[i] - base)
        right = score(panels[i] - cloud)
        answer[method] = {
            "rank": K[i],
            "drift": left,
            "cloud": right,
            "dev": devs,
            "call": bool(
                min(left[0], right[0]) >= 0.005 and min(left[1], right[1]) > 0
            ),
        }
    return {"models": answer, "filter": list(ab), "testGroups": len(ids)}


def calibrate(root, unit, check):
    deep = unit.endswith("deep")
    names = MODELS
    if deep:
        original = lane.read(root / "results/TP249-cal.json")["result"]
        names = tuple(k for k in MODELS if original["models"][k]["passNull"])
        assert names
    n = 500 if deep else 100
    out = {m: {"null": {}, "first100": {}, "plants": {}} for m in names}
    single = None
    for world in ["drift", "shot"] + ([] if deep else ["4", "8", "12"]):
        for dose in [0] if world in ["drift", "shot"] else [0.4, 0.8, 1.25]:
            arr = []
            for i in range(n if not dose else 20):
                if i % 5 == 0:
                    check()
                tic = time.monotonic()
                g = np.random.default_rng(seed(f"{unit}:{world}:{i}"))
                arr.append(tournament(simulate(g, world, dose), g, names)["models"])
                if single is None:
                    single = time.monotonic() - tic
                if len(arr) == 100 or len(arr) % 50 == 0:
                    lane.write(
                        root / (unit + "-progress.json"),
                        {"world": world, "dose": dose, "complete": len(arr)},
                    )
            for m, r in out.items():
                vals = [int(a[m]["call"]) for a in arr]
                if not dose:
                    r["null"][world] = sum(vals)
                    r["first100"][world] = sum(vals[:100])
                else:
                    ranks = [a[m]["rank"] for a in arr]
                    r["plants"].setdefault(world, {})[str(dose)] = {
                        "detected": sum(vals),
                        "exact": ranks.count(int(world)),
                        "meanRank": float(np.mean(ranks)),
                    }
    for m, r in out.items():
        r["passNull"] = max(r["null"].values()) <= n // 10
        if not deep:
            power = [[v["detected"] for v in x.values()] for x in r["plants"].values()]
            r["passDose"] = all(row == sorted(row) and row[-1] >= 16 for row in power)
            r["sMin"] = next(
                (
                    d
                    for j, d in enumerate([0.4, 0.8, 1.25])
                    if min(x[j] for x in power) >= 16
                ),
                None,
            )
            r["rankValidated"] = all(
                x["1.25"]["exact"] >= 16 for x in r["plants"].values()
            )
    return {"nullN": n, "singleSeconds": single, "models": out}


def run(w, root, unit, check):
    if unit in ("TP249-cal", "TP249-cal-deep"):
        return calibrate(root, unit, check)
    from r44_stream import run as live

    return live(w, root, unit, check)
