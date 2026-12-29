"""Constructed comparisons only. No source files or model access."""

import unittest

import numpy as np
from r47_multi import design, evaluate, evidence, orient, profile, summarize


def fixture():
    rng = np.random.default_rng(275)
    r, g = np.indices((15, 25)).reshape(2, -1)
    x = rng.normal(size=(25, 38))[g]
    y = rng.choice([-1.0, 0.0, 1.0], len(g))
    codes = np.column_stack([np.ones(len(r), int), g, 2 * g, 2 * g + 1])
    return x, y, r, g, r % 5, g % 5, g, codes


class TestMulti(unittest.TestCase):
    def test_reversal_and_triangles(self):
        self.assertEqual(orient("a", "b"), -orient("b", "a"))
        rows = [[1, 0, 0, 1], [1, 0, 1, 2], [1, 0, 0, 2]]
        self.assertEqual(evidence(rows, [1, 1, -1]), (0, 1, 0))
        self.assertEqual(evidence(rows, [1, 1, 1]), (0, 1, 1))
        self.assertEqual(evidence([rows[0], rows[0]], [1, 1]), (0, 0, 0))
        self.assertEqual(evidence([rows[0], [-1, 0, 0, 1]], [1, 1]), (1, 0, 1))

    def test_profiles_and_consistency(self):
        k = np.arange(10)
        code = np.column_stack([(-1) ** k, k // 2, k // 2, k // 2 + 1])
        x = np.ones((10, 5))
        self.assertTrue(profile(x, np.ones(10), k // 2, code)[1])
        self.assertFalse(profile(x, (-1) ** k, k // 2, code)[1])
        self.assertFalse(profile(x, np.ones(10), k // 2, code * [0, 1, 1, 1])[1])

    def test_outcomes_cannot_leak(self):
        d = fixture()

        def no():
            pass

        a, support, modes = evaluate(d, no)
        self.assertTrue(np.all(np.isfinite(a)))
        self.assertTrue(np.array_equal(a[:, :, 0], a[:, :, 3]))
        self.assertEqual(modes, [[]] * 25)
        hold = (d[4] == 3) & (d[5] == 2)
        d[1][d[5] == 2] *= -1
        b, _, _ = evaluate(d, no)
        np.testing.assert_array_equal(a[:, hold], b[:, hold])
        d[1][d[5] == 2] *= -1
        support[1, :10, 3] = 1
        summary = summarize(d, a, support, no)
        self.assertEqual(summary[1]["minority"]["tailSize"], 1)
        self.assertIsNone(summary[2]["minority"])
        self.assertEqual(summary[2]["interval"][0][0], 0)

    def test_train_scale_only(self):
        d = fixture()
        train = d[4] != 4
        x, q = design(d[0], train)
        d[0][~train] += 23
        np.testing.assert_array_equal(q[train], design(d[0], train)[1][train])
        np.testing.assert_array_equal(design(-d[0], train)[1][train], -q[train])
        self.assertEqual(x.shape[1], 38)
