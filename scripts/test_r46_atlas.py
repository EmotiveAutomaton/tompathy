"""No released study data. Tests for the Round 46 representation atlas."""

import numpy as np
import pytest
import r46_atlas as atlas


def test_labeled_controls():
    assert all(atlas.controls(lambda: None).values())


def test_symmetric_pairs_and_incomplete():
    a = np.arange(8 * 2 * 4).reshape(8, 2, 4)
    assert np.all(atlas.differences(a) == -8)
    assert np.all(atlas.differences(a[::-1]) == 8)
    with pytest.raises(ValueError):
        atlas.differences(a[:-1])


def test_tie_and_training_boundaries():
    x = np.zeros((50, 4))
    y = np.ones((50, 43))
    folds = np.arange(len(y)) % 5
    pred, penalty = atlas.predict(x, y, folds, lambda: None)
    assert (pred == 0).all() and (penalty == 1e5).all()
    with pytest.raises(AssertionError):
        atlas.path(x, y, folds == 1, folds > 0)
    with pytest.raises(ValueError):
        atlas.predict(x, y, folds % 3, lambda: None)


def test_paired_intervals_and_zero_denominator():
    y = np.ones((50, 43))
    folds = np.arange(50) % 5
    w = atlas.draws(50, "fixture")
    assert w.shape == (2000, 50) and np.all(w.sum(1) == 50)
    p = y.copy()
    p[:, :38] *= 3
    r = atlas.report(y, p, folds, w)
    assert r["solo"] == [-3.0] * 3 and r["room"] == [1.0] * 3
    y[:, 38:] = 0
    r = atlas.report(y, p, folds, w)
    assert r["room"] is None and r["scores"][-5:] == [None] * 5


def test_selection_matches_inner_holdouts():
    rng = np.random.default_rng(83)
    y = rng.normal(size=(55, 4))
    x = rng.normal(size=(55, 20))
    folds = np.arange(55) % 5
    got, chosen = atlas.predict(x, y, folds, lambda: None)
    for i in range(5):
        tr = folds != i
        cost = np.zeros((len(atlas.PENALTIES), 4))
        for j in range(5):
            if i == j:
                continue
            pred = atlas.path(x, y, tr & (folds != j), folds == j)
            cost += np.sum((pred - y[folds == j]) ** 2, axis=1)
        full = atlas.path(x, y, tr, ~tr)
        for k, l in enumerate(cost.argmin(0)):
            assert chosen[i, k] == atlas.PENALTIES[l]
            np.testing.assert_allclose(got[~tr, k], full[l, :, k], atol=1e-9)
