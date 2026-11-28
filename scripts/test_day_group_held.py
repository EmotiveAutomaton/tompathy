import numpy as np
import pytest
from day_group_held import checked_halves
from day_group_held_check import independent
from rapid_blind_groups import score_set


def test_topic_fold_and_missing_openings():
    fold = np.array([1, 0, 1])
    counts = np.array([2, 3, 0])
    a = np.zeros((3, 384))
    b = a.copy()
    a[1] = 2
    b[0] = 4
    parts = [(a, np.array([0, 3, 0])), (b, np.array([2, 0, 0]))]
    assert np.array_equal(checked_halves(parts, fold, counts)[:, 0], [4, 2])
    with pytest.raises(ValueError):
        checked_halves(parts, 1 - fold, counts)


def test_two_group_calculations_with_ties_and_resampling():
    rng = np.random.default_rng(61)
    x = rng.integers(-3, 4, size=(70, 19)).astype(float)
    draws = np.vstack((np.ones(70, int), rng.multinomial(70, np.ones(70) / 70, 5)))
    a, c = score_set(x, np.arange(70), np.eye(19), draws, lambda: None)
    b, d = independent(x, np.eye(19), draws, lambda: None)
    np.testing.assert_allclose(a, b, atol=1e-11)
    np.testing.assert_allclose(c, d, atol=1e-11)
