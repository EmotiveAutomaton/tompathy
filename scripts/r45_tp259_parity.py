"""Tier 1 engineering comparison on constructed frames, independent of TP259-cal."""

import numpy as np
from r45_lock import seed

HOST = "B"
NEEDS = ()


def burg(x, order, rebuild):
    """The same finite-window residuals computed by FIR filters or by recurrence."""
    a = np.ones(1)
    f = b = x
    for _ in range(order):
        if rebuild:
            windows = np.lib.stride_tricks.sliding_window_view(x, len(a))
            f, b = windows @ a[::-1], windows @ a
        u, v = f[1:], b[:-1]
        k = -2 * (u @ v) / (u @ u + v @ v)
        assert abs(k) < 1
        a = np.r_[a, 0.0] + k * np.r_[0.0, a[::-1]]
        f, b = u + k * v, v + k * u
    return a[1:]


def levinson(r):
    a = np.ones(1)
    error = r[0]
    for k in range(1, len(r)):
        coeff = -(a @ r[1 : k + 1][::-1]) / error
        a = np.r_[a, 0.0] + coeff * np.r_[0.0, a[::-1]]
        error *= 1 - coeff**2
        assert error > 0
    return a[1:]


def panel(i):
    rng = np.random.default_rng(seed(f"TP259:parity:{i}"))
    t = np.arange(512) / 16000
    freq = rng.uniform(85, 310)
    tone = sum(
        np.sin(2 * np.pi * t * freq * j + rng.uniform(0, 6.28)) / j for j in range(1, 7)
    )
    signal = tone + np.convolve(rng.normal(0, 0.25, len(t)), [1.0, 0.4], mode="same")
    x = signal * rng.uniform(0.03, 0.94) / np.max(abs(signal))
    x = (
        (x * 32767).round().astype(np.int16).astype(float) / 32768
        if i % 2
        else x.astype(np.float32).astype(float)
    )
    x = (x - x.mean()) * np.hanning(len(x))
    x /= np.linalg.norm(x)
    order = 12
    r = np.array([x[i:] @ x[: len(x) - i] for i in range(order + 1)])
    fft = np.fft.irfft(abs(np.fft.rfft(x, 2 * len(x))) ** 2)[: order + 1]
    ix = np.arange(order)
    y = np.linalg.solve(r[np.abs(ix[:, None] - ix)], -r[1:])
    b = burg(x, order, False)
    return [
        np.max(abs(q))
        for q in (r - fft, y - levinson(fft), b - burg(x, order, True), b - y)
    ]


def run(w, root, check):
    a = []
    for i in range(200):
        if i % 10 == 0:
            check()
        a.append(panel(i))
    v = np.array(a)
    assert np.isfinite(v).all()
    return {
        "eligible": False,
        "synthetic": True,
        "n": len(v),
        "order": 12,
        "fields": ["autocorrelation", "Yule-Walker", "Burg", "Burg vs Yule-Walker"],
        "max": v.max(0).tolist(),
        "flags": (v > 1e-10).sum(0).tolist(),
        "threshold": 1e-10,
    }
