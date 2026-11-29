import numpy as np
from day_cpu import differences
from day_story_thirds import calculate, indicators
from day_story_thirds_b import calculate as second


def test_peaks_by_mean_ties_and_unmatched_length():
    lengths = np.array([4] * 12 + [5] * 4 + [2])
    loss = np.array([1, 0] * 6 + [1] * 5, dtype=bool)
    rng = np.random.default_rng(7)
    scores = []
    for k, case in zip(lengths, loss, strict=True):
        z = rng.random((k, 4)) * 0.1
        if case:
            z[0, 1:3] += 2
            z[-1, 3] += 2
        else:
            z[0, 3] += 2
            z[-1, 1:3] += 2
        scores.extend(z)
    assert not indicators(np.ones((1, 4, 4))).any()
    data = {
        "length": lengths,
        "who": np.arange(17) % 6,
        "loss": loss,
        "sentence": np.array(scores),
        "weights": np.vstack((np.ones(6), rng.multinomial(6, np.ones(6) / 6, 100))),
    }
    a, b = (fn(data, lambda: None) for fn in (calculate, second))
    assert not differences(a, b)
    assert a["matched"] == 6 and a["shuffle"]["lossStories"] == 10
    assert a["peaks"]["fearEarlySadnessLate"]["difference"]["value"] == 1.0
