"""Fixed-budget, full-batch probe checks for the two capacity arms."""

import numpy as np
from r45_lock import seed
from scipy.special import expit


def initial(d, label, mean):
    r = np.random.default_rng(seed(label))
    return [
        r.normal(size=(d, 32)) * np.sqrt(2 / (d + 32)),
        np.zeros(32),
        r.normal(size=32) / np.sqrt(32),
        np.array(np.log(mean / (1 - mean))),
    ]


def logits(x, params):
    w, b, v, c = params
    h = np.tanh(x @ w + b)
    return h, h @ v + c


def calc(x, y, p, reg):
    h, l = logits(x, p)
    w, _, v, _ = p
    error = (expit(l) - y) / len(y)
    inner = (1 - h * h) * (error[:, None] * v)
    return np.mean(np.logaddexp(0, l) - y * l) + reg / 2 * (np.sum(w * w) + v @ v), [
        x.T @ inner + reg * w,
        inner.sum(0),
        h.T @ error + reg * v,
        error.sum(),
    ]


def predict(x, y, test, reg, label, guard):
    probs = []
    for rep in range(2):
        p = initial(x.shape[1], f"TP258:network:{label}:{rep}", y.mean())
        m, v = ([np.zeros_like(a) for a in p] for _ in range(2))
        for i in range(1, 81):
            if i % 20 == 1:
                guard()
            _, g = calc(x, y, p, reg)
            for j, h in enumerate(g):
                m[j] = 0.9 * m[j] + 0.1 * h
                v[j] = 0.999 * v[j] + 0.001 * h * h
                p[j] -= (
                    0.01
                    * (m[j] / (1 - 0.9**i))
                    / (np.sqrt(v[j] / (1 - 0.999**i)) + 1.0e-8)
                )
        probs.append(expit(logits(test, p)[1]))
    value = np.clip(np.mean(probs, 0), 1.0e-12, 1 - 1.0e-12)
    assert np.isfinite(value).all()
    return np.log(value) - np.log1p(-value)


def positive(check):
    rng = np.random.default_rng(seed("TP258:capacity:signal"))
    x = rng.normal(size=(2000, 4))
    y = (x[:, 0] * x[:, 1] > 0).astype(float)
    p = initial(4, "TP258:capacity:gradient", y.mean())
    vec = [rng.normal(size=a.shape) for a in p]
    grad = calc(x, y, p, 0.001)[1]
    exact = sum(np.sum(a * b) for a, b in zip(grad, vec))

    def f(step):
        return calc(x, y, [a + step * b for a, b in zip(p, vec)], 0.001)[0]

    delta = abs((f(1.0e-5) - f(-1.0e-5)) / 2.0e-5 - exact)
    estimate = predict(x[:1500], y[:1500], x[1500:], 0.001, "control", check)
    acc = np.mean((estimate > 0) == y[1500:])
    assert delta < 1.0e-6 and acc > 0.85
    return {"error": float(delta), "accuracy": float(acc), "held": 500}


def standardized(x, mask):
    return (x - x[mask].mean(0)) / np.maximum(x[mask].std(0), 1.0e-8)


def partition(x, s, mask):
    z = standardized(x, mask)
    g = standardized(s, mask)
    r = z - g @ np.linalg.lstsq(g[mask], z[mask], rcond=None)[0]
    scale = float(abs(g[mask].T @ r[mask]).max() / sum(mask))
    assert scale < 1.0e-7

    def project(a):
        eig = np.linalg.eigh(a[mask].T @ a[mask])[1][:, ::-1]
        return standardized(a @ eig[:, :152], mask)

    return z, project(z), g, r, project(r), scale


def matrix(block, arm, rank):
    z, pc, g, r, pr, _ = block
    if arm == "scores":
        return g
    if arm == "direct":
        return pc[:, :rank] if rank < 384 else z
    assert arm == "hybrid"
    return np.column_stack((g, pr[:, :rank] if rank < 384 else r))
