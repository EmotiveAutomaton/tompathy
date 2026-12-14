import numpy as np
from scipy.special import expit
from w39_week42_control import logistic
from w39_week42_control_pair import difference


def test_shared_fluctuations_cancel():
    v = np.arange(10.0)
    assert difference(v - 1, v) == {"est": -1.0, "lo": -1.0, "hi": -1.0}


def test_conditional_slope_and_variance():
    rng = np.random.default_rng(33)
    a = np.column_stack([np.ones(50), rng.normal(size=(50, 3))])
    prob = expit(a @ [0.1, -0.4, 0.2, 0.35])
    x = np.vstack([a, a])
    y = np.repeat([1.0, 0.0], 50)
    weights = np.r_[prob, 1 - prob]
    b, mass = logistic(x, y, np.vstack([weights, 2 * weights]))
    expected = np.linalg.inv((a.T * (prob * (1 - prob))) @ a)[1, 1]
    np.testing.assert_allclose(b, [-0.4, -0.4])
    np.testing.assert_allclose(mass, [1 / expected, 2 / expected])


def test_unidentified_strata_carry_no_weight():
    a = np.arange(4.0)
    x = np.column_stack([np.ones(4), a])
    for mat in [x, x[:, [0, 0]]]:
        _, mass = logistic(mat, (a > 1).astype(float), np.ones((1, 4)))
        assert mass[0] == 0
