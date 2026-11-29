import numpy as np
from day_open_stats import interval, ranks
from day_order_math import draws
from day_story_openness import writer_panel


def test_openness_uses_equal_story_means_and_consistent_writer_targets():
    people = ["a", "a", "b", "c", "c"]
    r, [x], excluded = writer_panel(
        people,
        np.array([1, 4, 2, 2, 1]),
        np.array([1, 1, 0, 0, 1]),
        [np.array([[1], [0], [4], [3], [1]])],
    )
    assert np.array_equal(r, [1, 0]) and np.array_equal(x[:, 0], [0.5, 2])
    assert excluded == 1


def test_whole_writer_reranking_agrees_with_explicit_samples_with_ties():
    x = np.array([2, 2, 3, 7, 1, 5, 4, 3], dtype=float)
    y = np.array([1, 1, 0, 0, 3, 1, 2, 2], dtype=float)
    assert ranks(x)[0] == 1.5
    w = draws(len(x)).astype(int)
    a, b = [interval(x, y, w, k, lambda: None) for k in (False, True)]
    assert a["validDraws"] == b["validDraws"]
    np.testing.assert_allclose(a["interval"], b["interval"])
    assert np.isclose(a["value"], np.corrcoef(ranks(x), ranks(y))[0, 1])
