"""TP272-ext-prefix. Adversarial framing test only, with no learned display admission."""

import hashlib
import json

import numpy as np
from r46_causal import Prefix
from r46_lock import seed


def replay(samples, words):
    from r45_voice import Stream

    stream = Stream()

    def digest(x, t):
        return (hashlib.sha256(x.tobytes()).digest(), tuple(t))

    window = Prefix(digest)
    out = []
    for j, (x, t) in enumerate(zip(samples, words, strict=True)):
        msg = stream.step(x, 16000, t)
        assert msg.startswith(b"event: hud-frame\ndata: ") and msg.endswith(b"\n\n")
        assert json.loads(msg.split(b"data: ", 1)[1])["endMs"] == 250 * (j + 1)
        audio, tokens = window.step(x, 16000, t)
        left = max(j - 7, 0)
        assert audio == hashlib.sha256(samples[left : j + 1].tobytes()).digest()
        assert tokens == tuple(w for row in words[left : j + 1] for w in row)
        out.append((msg, audio, tokens))
    return out


def challenge(i):
    r = np.random.default_rng(seed(f"272:extension:{i}"))
    x = np.tanh(r.normal(0, 0.25, size=(20, 4000)))
    words = [["yes", "help"] if j % 2 else ["look", "um"] for j in range(len(x))]
    boundary = 1 + i % 19
    baseline = replay(x, words)
    truncated = replay(x[:boundary], words[:boundary])
    other = x.copy()
    other[boundary:] = np.tanh(r.normal(0, 0.8, size=x[boundary:].shape))
    after = words[:boundary] + [["uh", "angry", "wrong"]] * (len(x) - boundary)
    assert np.all(np.any(other[boundary:] != x[boundary:], axis=1))
    for a, t in ((other, words), (x, after), (other, after)):
        current = replay(a, t)
        assert current[:boundary] == baseline[:boundary] == truncated
        # Positive control for both the waveform and word perturbations.
        assert all(
            u[0] != v[0] for u, v in zip(current[boundary:], baseline[boundary:])
        )
    return boundary


def run(check):
    n = 200
    boundaries = []
    for i in range(n):
        check()
        boundaries.append(challenge(i))
    return {
        "streams": n,
        "cutPositions": len(set(boundaries)),
        "prefixComparisons": 4 * sum(boundaries),
        "changedLater": 3 * (20 * n - sum(boundaries)),
        "earlyChanges": 0,
        "learned": False,
        "clockMs": 250,
        "windowMs": 2000,
    }
