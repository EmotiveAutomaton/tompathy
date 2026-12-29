import numpy as np
from r47_slot import adapt, baseline


def test_freeze_history_across_held_reversal():
    y = np.array([[1.0, 0], [0, 1], [1.0, 0], [0.5, 0.5]])
    mask = np.ones((4, 2), bool)
    train = np.array([1, 0, 0, 0], bool)
    p = baseline(y, mask, train)
    assert np.allclose(p[2], [2 / 3, 1 / 3])
    y[2] = [0, 1]
    assert np.array_equal(p, baseline(y, mask, train))
    q = adapt(p, y, mask, np.array([1, 3]), np.array([2]))
    assert np.allclose(q, [[(4 * 2 / 3 + 0.5) / 6, (4 / 3 + 1.5) / 6]])


def test_same_size_only():
    y = np.array([[0.0, 0, 1], [1, 0, 0], [1, 0, 0]])
    valid = np.array([[1, 1, 1], [1, 1, 0], [1, 1, 1]], bool)
    p = baseline(y, valid, np.array([1, 0, 0], bool))
    assert np.allclose(p[1], [0.5, 0.5, 0]) and np.allclose(p[2], [0.25, 0.25, 0.5])
    assert np.allclose(adapt(p, y, valid, np.array([1]), np.array([2])), p[[2]])
