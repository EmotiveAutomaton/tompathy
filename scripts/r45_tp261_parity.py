"""Independent path enumeration on simulated, unwhitened t emissions only."""

import numpy as np
from r45_lock import seed
from scipy.special import logsumexp
from scipy.stats import multivariate_t

HOST = "B"
NEEDS = ()
PATHS = np.indices((3,) * 7).reshape(7, -1).T


def panel(i):
    rng = np.random.default_rng(seed(f"TP261:parity:{i}"))
    k, n, d, df = 3, 7, 6, 6
    trans = np.log(0.8 * np.eye(k) + 0.2 * rng.dirichlet(np.ones(k), k))
    init = np.log(rng.dirichlet(np.ones(k)))
    means = rng.normal(size=(k, d)) * (0.2, 0.6, 1.5)[i % 3]
    hidden = [rng.choice(k, p=np.exp(init))]
    for j in range(1, n):
        hidden.append(rng.choice(k, p=np.exp(trans[hidden[-1]])))
    y = means[hidden] + rng.normal(size=(n, d)) * np.sqrt(
        df / rng.chisquare(df, (n, 1))
    )
    e = np.column_stack(
        [multivariate_t.logpdf(y, loc=m, shape=np.eye(d), df=df) for m in means]
    )
    # For six coordinates and df=6 the gamma quotient is 5!/2!=60.
    alt = (
        np.log(60.0)
        - 3 * np.log(6 * np.pi)
        - 6 * np.log1p(((y[:, None] - means) ** 2).sum(2) / 6)
    )
    joint = (
        init[PATHS[:, 0]]
        + trans[PATHS[:, :-1], PATHS[:, 1:]].sum(1)
        + alt[np.arange(n), PATHS].sum(1)
    )
    z = logsumexp(joint)
    prob = np.exp(joint - z)
    exact = np.array([np.bincount(t, weights=prob, minlength=k) for t in PATHS.T])
    a, back, best = np.zeros_like(e), np.zeros_like(e), np.zeros_like(e)
    hops = np.zeros_like(e, dtype=int)
    a[0] = best[0] = init + e[0]
    for t in range(1, n):
        a[t] = e[t] + logsumexp(a[t - 1, :, None] + trans, axis=0)
        arr = best[t - 1, :, None] + trans
        best[t] = e[t] + arr.max(0)
        hops[t] = arr.argmax(0)
    for t in range(n - 2, -1, -1):
        back[t] = logsumexp(trans + e[t + 1] + back[t + 1], axis=1)
    total = logsumexp(a[-1])
    state = np.exp(a + back - total)
    path = [best[-1].argmax()]
    for t in range(n - 1, 0, -1):
        path.insert(0, hops[t, path[0]])
    return [
        abs(z - total),
        abs(state - exact).max(),
        abs(best[-1].max() - joint.max()),
        int(np.any(PATHS[joint.argmax()] != path)),
        int(np.any(state.argmax(1) != path)),
        total - best[-1].max(),
    ]


def run(w, root, check):
    rows = []
    for i in range(200):
        if i % 5 == 0:
            check()
        rows.append(panel(i))
    vals = np.array(rows)
    assert np.isfinite(vals).all()
    return {
        "eligible": False,
        "synthetic": True,
        "n": len(vals),
        "paths": len(PATHS),
        "fields": ["log evidence", "posterior", "log best joint", "path identity"],
        "max": vals[:, :4].max(0).tolist(),
        "flags": (vals[:, :4] > 1e-10).sum(0).tolist(),
        "threshold": 1e-10,
        "disagreement": int(vals[:, 4].sum()),
        "meanGap": float(vals[:, 5].mean()),
    }
