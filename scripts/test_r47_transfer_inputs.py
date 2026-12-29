import numpy as np
import pytest
from r47_transfer_inputs import binary, differences, survey_options, wiki_sides


def test_shared_order_and_sign():
    x = [np.arange(3 * k).reshape(3, k) for k in (384, 38, 2)]
    ix = np.array([[0, 1], [0, 2]])
    forward = differences(ix, *x)
    for bank, a, b, c in zip(
        x, forward, differences(ix[::-1], *x), differences(ix[:, ::-1], *x), strict=True
    ):
        np.testing.assert_equal(a, bank[1:] - bank[0])
        np.testing.assert_equal(a, b[::-1])
        np.testing.assert_equal(a, -c)
    with pytest.raises(ValueError):
        differences([[0, -1]], *x)
    with pytest.raises(ValueError):
        differences(ix, x[0], x[1], x[2][1:])


def test_attack_polarity_and_missingness():
    np.testing.assert_equal(wiki_sides([1, 0]), [0, 1, 1, 0])
    with pytest.raises(ValueError):
        binary([1, np.nan])


def test_survey_partial_credit_and_permutation():
    y = survey_options([0, 1, 1, 0, 1], [2, 3])
    ix = [1, 0, 3, 4, 2]
    p = np.array([0.29, 0.71, 0.40, 0.35, 0.25])
    changed = survey_options(y[ix], [2, 3])
    np.testing.assert_allclose(
        np.add.reduceat(p * y, [0, 2]), np.add.reduceat(p[ix] * changed, [0, 2])
    )
    with pytest.raises(ValueError):
        survey_options(y, [2, 2])
    with pytest.raises(ValueError):
        survey_options([1, 1, 0, 0, 1], [2, 3])
