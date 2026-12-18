"""Known-answer checks for block 134. No study inputs."""

import unittest

import numpy as np
from scipy.special import softmax
from w39_week42_r45_b import fit45
from w39_week42_r45_sensitivity import (
    adjusted,
    folds,
    forecasts,
    recall_gaps,
    savings,
    split_gap,
)


class Checks(unittest.TestCase):
    def test_mix(self):
        a = np.array([[[80, 60], [20, 5]], [[20, 15], [80, 20]]])
        np.testing.assert_allclose(recall_gaps(a, np.array([0.5, 0.5])), [0.3, 0, -0.3])
        a[0, 1] = 0
        x = recall_gaps(a, np.array([0.5, 0.5]))
        self.assertTrue(np.isfinite(x[0]) and np.isnan(x[1:]).all())

    def test_split(self):
        a = np.random.default_rng(1).normal(size=(50, 5))
        mask = np.arange(len(a)) < 20
        a[:, 3] = np.where(mask, a[:, 0], -a[:, 0])
        self.assertAlmostEqual(split_gap(a, mask), 2)
        self.assertAlmostEqual(split_gap(a, ~mask), 2)
        a[:, 4] = a[:, 3]
        self.assertAlmostEqual(float(np.diff(adjusted(a))[0]), 0)

    def test_rank_three(self):
        r = np.random.default_rng(41)
        prob = softmax(r.normal(size=(6, 3)) @ r.normal(size=(3, 5)) * 0.4, axis=1)
        y = prob * 1000
        fit, p = fit45(y, "b3")
        np.testing.assert_allclose(p, prob, atol=1e-6)
        self.assertGreater(fit45(y, "b2")[0]["dev"], fit["dev"] + 1e-4)

    def test_isolation(self):
        keys = list(map(str, range(31)))
        h = folds(keys)
        self.assertEqual(h.tolist(), folds(keys[::-1])[::-1].tolist())
        self.assertEqual(np.bincount(h).tolist(), [7, 6, 6, 6, 6])
        c = np.random.default_rng(3).integers(1, 20, size=(31, 6, 5))
        base = forecasts(c, h, 0)
        c[h == 0] *= 100
        np.testing.assert_array_equal(base, forecasts(c, h, 0))
        np.testing.assert_allclose(
            savings(np.array([12.0, 10.0, 7.0, 10.0])), [0.2, 0.3]
        )


if __name__ == "__main__":
    unittest.main()
