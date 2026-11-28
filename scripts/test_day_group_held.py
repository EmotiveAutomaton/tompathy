import numpy as np
import pytest
from day_group_held import checked_halves
from day_group_held_check import independent
from rapid_blind_groups import score_set


def test_both_control_families_use_tp87_seed():
    from day_group_held_check import control
    from rapid_nulls import heads

    w = np.arange(1.0, 31.0).reshape(3, 10)
    for family in ("iso", "rot"):
        h = control(w, family, 3)
        np.testing.assert_allclose(h, heads(w, "TP87", family, 3), atol=1e-12)
        assert not np.allclose(h, heads(w, "TP70", family, 3))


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


def test_final_band_floors_gaps_and_verdict_reproduce():
    from day_cpu import differences
    from day_group_held_summary import verdict
    from day_group_held_summary_check import cell_check
    from day_group_held_summary_check import verdict as checked_verdict
    from rapid_group_return import cell

    rng = np.random.default_rng(101)
    a, b = rng.normal(size=(2, 37, 25, 23))
    trained = rng.normal(size=(25, 23))
    trained[:, 19] = 12 + rng.normal(size=25)
    first, second = cell(trained, a, b), cell_check(trained, a, b)
    assert differences(first, second) == []
    assert verdict(first) == checked_verdict(second) == "above the rotated band"
    first["groups"]["map"]["rot"]["marginAboveBand"]["interval"] = [-0.4, 0.8]
    assert verdict(first) == checked_verdict(first) == "unresolved"


@pytest.mark.parametrize("floor", [0, 1])
def test_component_floor_zero_or_one(floor):
    from day_cpu import differences
    from day_group_components import first
    from day_group_components_check import independent
    from scipy.stats import spearmanr

    rng = np.random.default_rng(29)
    tags = rng.normal(size=(250, 19))
    args = (tags, np.arange(250) % 2, spearmanr(tags).statistic, floor, lambda: None)
    a, b = first(*args), independent(*args)
    assert differences(a, b) == []
    assert a["components"]["0"] == []
