"""A constructed leave-author-fold-out check for the TP80 vector preparation."""

import numpy as np
from day_topic import plant, prepare_fold, residuals


def test_fold_subtracts_training_means_and_preserves_duplicate_occurrences():
    # The test points are shifted. Including them in the fit would shrink the residual.
    x = np.array([[0, 0], [2, 0], [10, 1], [20, 3]], dtype=np.float32)
    row = np.array([0, 1, 1, 2, 3, 3])
    who = np.array([0, 0, 1, 2, 3, 3])
    side = np.array([0, 1, 2, 0, 0, 1])
    fd = np.array([1, 1, 0, 0])
    w = np.eye(2)
    expected = x[row[3:]] - x[row[:3]].astype(float).mean(0)
    out = prepare_fold(
        x,
        row,
        who,
        side,
        side,
        fd,
        1,
        0,
        w,
        np.zeros(2),
        np.array([1.0, 0]),
        np.zeros(4),
        False,
        lambda: None,
        lambda step: None,
    )
    assert out["trainSizes"].tolist() == [3] and out["heldSizes"].tolist() == [3]
    assert out["allCount"].tolist() == [0, 0, 1, 2]
    np.testing.assert_allclose(out["all"][2:], expected[[0, 1]])
    np.testing.assert_allclose(out["tagSum"], expected.sum(0))
    np.testing.assert_allclose(out["datedGram"], expected.T @ expected)
    assert "worry1" in out and out["date1Count"].sum() == 1


def test_two_separated_topics_and_held_out_perturbation():
    a = np.array([[0.0, 0.0], [1.0, 0.0], [100.0, 0.0], [101.0, 0.0]], np.float32)
    b = np.array([[3.0, 4.0], [104.0, 5.0]], np.float32)
    first, sizes, _, steps = residuals(a, b, 2, 0, lambda: None, lambda step: None)
    np.testing.assert_allclose(first, [[2.5, 4.0], [3.5, 5.0]])
    assert sorted(sizes.tolist()) == [2, 2] and 1 <= steps <= 12
    direction, offsets = plant(
        np.ones(4, bool), {"worry0": a, "worry1": a[::-1]}, np.eye(2)
    )
    assert np.isclose(np.linalg.norm(direction), 1) and offsets.std() > 0
