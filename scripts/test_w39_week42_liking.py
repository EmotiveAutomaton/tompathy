import numpy as np
from w39_week42_liking import resid_held


def test_partner_pair_stays_out_of_the_control_fit():
    rng = np.random.default_rng(7)
    fold = np.repeat(np.arange(50) % 5, 2)
    x = rng.normal(size=(len(fold), 2))
    y = x @ np.array([1.0, -0.5]) + 4
    np.testing.assert_allclose(resid_held(y, x, fold), 0, atol=1e-10)
    y[fold == 3] += 2
    np.testing.assert_allclose(resid_held(y, x, fold)[fold == 3], 2, atol=1e-10)
