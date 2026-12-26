"""Prefix-only operator, reusable with a frozen audio and text projection."""

from collections import deque

import numpy as np
from r46_fair import positive
from r46_lock import seed


class Prefix:
    def __init__(self, infer):
        self.audio = deque(maxlen=8)
        self.tokens = deque(maxlen=8)
        self.infer = infer

    def step(self, x, rate, words):
        if rate != 16000 or x.shape != (4000,) or not np.isfinite(x).all():
            raise ValueError("Audio must be one completed 250 ms mono frame")
        self.audio.append(x.copy())
        self.tokens.append(tuple(words))
        return self.infer(
            np.concatenate(self.audio), [w for part in self.tokens for w in part]
        )


def audit(i):
    r = np.random.default_rng(seed(f"272:prefix:{i}"))
    data = r.normal(size=(20, 4000))

    def replay(samples, flip=False):
        s = Prefix(lambda x, y: np.array([x.mean(), x.std(), sum(len(t) for t in y)]))
        return np.stack(
            [
                s.step(v, 16000, ["after" if flip and j >= 11 else "word"])
                for j, v in enumerate(samples)
            ]
        )

    raw = replay(data)
    suffix = data.copy()
    suffix[11:] *= 5
    delta = max(
        float(np.max(abs(raw[:11] - replay(data[:11])))),
        float(np.max(abs(raw[:11] - replay(suffix, True)[:11]))),
    )
    x = r.normal(size=(64, 40, 5)).cumsum(1)
    x -= x.mean(1, keepdims=True)
    x /= x.std(1, keepdims=True)
    y = x * 0.25 + r.normal(size=x.shape)
    q, _ = np.linalg.qr(r.normal(size=(5, 5)))
    if np.linalg.det(q) < 0:
        q[:, 0] *= -1

    def win(t):
        def s(v):
            return (v * t).mean((1, 2))

        v = s(x)
        return all(
            positive(v - s(z))
            for z in (np.roll(x, 1, axis=0), x @ q, x * 0.25 + r.normal(size=x.shape))
        )

    return [
        (win(np.roll(y, 2, axis=0)), delta),
        (win(np.roll(y, 20, axis=1)), delta),
        (win(y), delta),
    ]
