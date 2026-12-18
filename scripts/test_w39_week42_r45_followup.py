"""Known-answer examples for the four block 133 diagnostics. No human records."""

import unittest
from itertools import product

import numpy as np
from scipy.special import softmax
from w39_week42_r45_b import fit45
from w39_week42_r45_followup import (
    agreement,
    bounds,
    held_losses,
    metrics,
    rank_effects,
)


def check():
    return None


class Followups(unittest.TestCase):
    def test_tables(self):
        np.testing.assert_allclose(metrics([4, 1, 1, 4]), [0.6, 0.8, 0.8])
        np.testing.assert_allclose(metrics([3, 1, 2, 4])[1:], [0.75, 0.60])
        cells = np.array(
            [
                [[2, 0, 0, 1], [2, 0, 0, 1]],
                [[1, 0, 0, 2], [1, 0, 0, 2]],
                [[1, 1, 1, 1], [1, 1, 1, 1]],
            ]
        )
        info = agreement(cells, check)
        self.assertEqual(info["dropRange"][1], 1)
        self.assertEqual(info["dropsAtBar"], 1)
        self.assertEqual(info["rows"][0][1:5], [8, 2, 2, 8])

    def test_missing_envelope(self):
        gate = {"n": 10, "marked": 5, "otherSide": 5, "missing": 3, "kappa": 0.6}
        out = bounds(gate)
        self.assertEqual(out["completions"], 20)
        alternatives = []
        for assignments in product(range(4), repeat=3):
            a, b, c, d = [4, 1, 1, 4] + np.bincount(assignments, minlength=4)
            alternatives.append(
                2 * (a * d - b * c) / ((a + b) * (b + d) + (a + c) * (c + d))
            )
        np.testing.assert_allclose(
            [out["low"], out["high"]], [min(alternatives), max(alternatives)]
        )
        with self.assertRaises(ValueError):
            bounds(dict(gate, kappa=0.601))

    def test_response_tendency(self):
        # Length, scale tendency, target-specific signal and nuisance are independent.
        a, b, c, d = np.array(list(product([-1.0, 1.0], repeat=4))).T
        data = np.column_stack([2 * a + b, a, d, 2 * a + c, b])
        effects = rank_effects(data)
        self.assertGreater(effects[0, 0], 0.7)
        self.assertAlmostEqual(effects[0, 1], 0)
        self.assertAlmostEqual(effects[1, 1], 1)
        self.assertAlmostEqual(effects[1, 3], 0)
        np.testing.assert_allclose(effects[:, 1] - effects[:, 0], effects[:, 2])

    def test_held_scoring(self):
        rng = np.random.default_rng(106)
        p = softmax(rng.normal(size=(6, 2)) @ rng.normal(size=(2, 5)) * 0.45, axis=1)
        np.testing.assert_allclose(fit45(1000 * p, "b2")[1], p, atol=1e-6)
        counts = np.stack([1000 * p, 1200 * p, 800 * p, 900 * p])
        groups = np.array([0, 1, 0, 1])
        models, score = held_losses(counts, groups, check)
        i = models.index("b2")
        self.assertTrue(np.all(score[:, i] < score[:, models.index("b1")]))
        np.testing.assert_allclose(
            score[:, i], -(counts * np.log(p)).sum(axis=(1, 2)), atol=1e-5
        )
        # Changing a different test respondent must not affect the first one.
        counts[2] = counts[2, :, ::-1].copy()
        _, changed = held_losses(counts, groups, check)
        np.testing.assert_allclose(score[0], changed[0], rtol=1e-10)
        with self.assertRaises(ValueError):
            held_losses(counts, np.ones(4), check)


if __name__ == "__main__":
    unittest.main()
