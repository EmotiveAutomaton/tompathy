import unittest

import numpy as np
import r47_survey as s


class SurveyTests(unittest.TestCase):
    def test_grouping_masks_letters(self):
        a, choices = s.blind("My (A) prior\nChoices:\n(A) Yes\n(B) No", False)
        b, _ = s.blind("Different person\n(B) No\n(A) Yes", False)
        self.assertEqual(a, b)
        self.assertEqual(
            choices, [("My [choice] prior", "Yes"), ("My [choice] prior", "No")]
        )

    def test_group_folds(self):
        g = [str(x % 15) for x in range(100)]
        t = s.assignment(g, "survey")
        self.assertEqual(len(set(zip(g, t))), 15)
        self.assertEqual(len(set(t)), 5)
        self.assertEqual(t.tolist(), s.assignment(g, "survey").tolist())

    def test_credit_for_each_alternative(self):
        a = np.array([[0.0, 0.0], [0.0, 1.0], [0.0, 1.0], [1.0, 0.0], [0.0, 0.0]])
        y = np.array([0, 1, 1, 0, 1])
        v = s.credits(a, y, np.array([3, 2]))
        np.testing.assert_allclose(v, [[2 / 3, 1], [0, 0.5]])

    def test_holdout(self):
        x = np.random.default_rng(42).normal(size=(100, 2, 4))
        sizes = np.full(50, 2)
        g = np.repeat(np.arange(50) % 5, 2)
        y = np.tile([0.0, 1.0], 50)
        x[1::2, 0] = x[::2, 0]
        v = s.held(x, sizes, y, g, lambda: None)
        y[g == 1] = 1.0 - y[g == 1]
        u = s.held(x, sizes, y, g, lambda: None)
        np.testing.assert_allclose(v[g == 1], u[g == 1], atol=0.0, rtol=0.0)
        self.assertFalse(np.array_equal(v, u))
