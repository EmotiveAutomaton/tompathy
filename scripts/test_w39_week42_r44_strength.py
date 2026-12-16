import unittest

import numpy as np
from w39_week42_r44_strength import CELLS, generated, run


class StrengthTests(unittest.TestCase):
    def test_constant_column_has_no_rotation_and_order_is_checked(self):
        from scipy.special import expit
        from w39_week42_r44_ranking import CHANNELS, verify_heads
        rng = np.random.default_rng(7)
        x = rng.normal(size=(100, 12))
        weights = rng.normal(size=(9, 12))
        expected = expit(x @ weights.T + np.arange(9))
        ten = np.insert(expected, 8, .2, axis=1)
        names = [v for v in CHANNELS if v != "SHAME"]
        np.testing.assert_allclose(verify_heads(x, weights, expected, ten, names), np.arange(9), atol=1e-9)
        with self.assertRaises(ValueError):
            verify_heads(x, weights, expected, ten[::-1], names)
        ten[0, 8] += .1
        with self.assertRaises(ValueError):
            verify_heads(x, weights, expected, ten, names)

    def test_planted_shape(self):
        spec = dict(events=275, link=-.074, stepCounts=[1, 12, 54, 97, 111])
        for i, cell in enumerate(CELLS):
            y, blocks, rot = generated(spec, cell, i)
            self.assertEqual(np.unique(y, return_counts=True)[1].tolist(), spec["stepCounts"])
            self.assertAlmostEqual(np.corrcoef(y, blocks["plain"][:, 0])[0, 1], spec["link"])
            self.assertEqual(rot.shape, (50, 275, 1))
            self.assertEqual(blocks["others"].shape, (275, 9))

    def test_reject_missing_band(self):
        class Fake:
            @staticmethod
            def run(*args, **kwargs):
                return dict(void=False, steps={"own": {"mean_gain": {"band_hi": None}}})
        with self.assertRaises(ValueError):
            run(Fake, None, None, None, None)

