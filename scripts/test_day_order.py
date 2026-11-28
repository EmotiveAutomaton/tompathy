"""Exercise exact-length matching, whole-writer uncertainty, carried signs and chain rules."""

import numpy as np
from day_cpu import differences
from day_order_a import build
from day_order_b import calculate


def test_independent_builds_find_planted_order():
    rng = np.random.default_rng(181)
    writers = 41
    who = np.tile(np.arange(writers), 8)
    length = np.repeat([3, 4], len(who) // 2)
    loss = np.tile([True, False], len(who) // 2)
    scores = []
    for k, target in zip(length, loss, strict=True):
        z = rng.random((k, 4)) * 0.45
        if target:
            z[0, 0] += 4
            z[-1, 3] += 5
            z[1, 1] += 3
        scores.extend(z)
    # One unmatched length is recorded, even when it contains a loss text.
    d = {
        "length": np.r_[length, 2],
        "loss": np.r_[loss, True],
        "who": np.r_[who, 0],
        "sentence": np.vstack([scores, rng.random((2, 4))]),
        "weights": np.vstack(
            [
                np.ones(writers),
                rng.multinomial(writers, np.ones(writers) / writers, 133),
            ]
        ),
    }
    a = build(d, "constructed", lambda: None, compare=False)
    b = calculate(d, "constructed", lambda: None, compare=False)
    assert not differences(a, b)
    assert a["unmatchedLengths"] == [2]
    assert a["matchedLossTexts"] == loss.sum()
    assert a["links"]["SEEKING before SADNESS"] == "full"
    assert a["links"]["SEEKING before RAGE"] == "full"
