"""Known answers only. No host models, study records or network."""

import numpy as np
import r45_tp258_ext_dices as study


def test_anchors():
    control, planted = study.fixture()
    assert abs(control) < 1e-8 and planted > 0.3


def test_weighted_ordered_pairs():
    votes = np.array([[1, 2, 1, 3], [0, 0, 0, 0], [1, 2, 3, 4]])
    w = np.array([[2.0, 3.0, 0.0, 4.0], [0.0, 1.0, 2.0, 2.0]])
    exact = []
    for weights in w:
        ids = np.repeat(np.arange(4), weights.astype(int))
        pairs = [(i, j) for i in ids for j in ids if i != j]
        exact.append(np.mean([votes[:, i] != votes[:, j] for i, j in pairs], axis=0))
    np.testing.assert_allclose(study.fractions(votes, w), exact)


def test_no_target_or_rater_leak():
    rng = np.random.default_rng(12)
    targets = rng.uniform(0.1, 0.8, (2, 65))
    folds = np.arange(65) % 5
    basic = rng.normal(size=(65, 4))
    added = rng.normal(size=(65, 38))
    before = study.forecast(basic, added, targets, folds)
    targets[0] = 0.5
    targets[1, folds == 0] = 0.7
    after = study.forecast(basic, added, targets, folds)
    np.testing.assert_array_equal(before[folds == 0, 0], after[folds == 0, 0])
    assert not np.allclose(before[:, :, 1], after[:, :, 1])


def test_fixed_null_and_bootstrap():
    rng = np.random.default_rng(27)
    stats, arr = study.measure(
        rng.normal(size=(60, 4)),
        np.zeros((60, 38)),
        rng.integers(3, size=(60, 27)),
        np.arange(60),
        lambda: None,
    )
    assert stats["panelSizes"] == [14, 13]
    assert stats["draws"] == len(arr["draws"]) == 2000
    assert np.max(np.abs(arr["draws"])) < 1e-7


if __name__ == "__main__":
    test_anchors()
    test_weighted_ordered_pairs()
    test_no_target_or_rater_leak()
    test_fixed_null_and_bootstrap()
    print("Four known-answer checks passed")
