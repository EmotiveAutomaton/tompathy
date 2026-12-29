import unittest

import numpy as np
from r47_inquiry import Problem
from r47_questions import attributes, project, rank, score, summarize, winners


class QuestionTests(unittest.TestCase):
    def test_questions_have_no_position_feature(self):
        m = Problem(
            ("find charge for fare",), ("P", "Z"), (("p", "charge fare"), ("z", ""))
        )
        x = attributes(m)
        self.assertGreater(x[0][0], x[1][0])
        reverse = Problem(m.context, tuple(reversed(m.choices)), m.definitions)
        self.assertEqual(x, attributes(reverse)[::-1])

    def test_ties_and_multiple_sufficient_answers(self):
        w = winners(np.array([1.0, 1.0 - 1e-13, 0.99, 0.0]))
        self.assertEqual(score(True, {1, 2}, w), (1.0, 0.5, 0.5))
        self.assertEqual(score(False, set(), w), (0.0, 0.0, 0.0))
        self.assertEqual(score(False, set(), []), (1.0, 1.0, 0.0))
        self.assertEqual(score(True, {1}, []), (0.0, 0.0, 0.0))

    def test_no_training_on_held_keys(self):
        ix = np.repeat(np.arange(15), 2)
        x = np.tile([[0.0, 1.0], [1.0, 1.0]], (15, 1))
        folds = np.arange(15) % 5
        need = np.ones(15, dtype=bool)
        y = np.tile([0, 1], 15)
        first = rank(x, y, ix, folds, need, lambda: None)
        y[folds[ix] == 2] = 1 - y[folds[ix] == 2]
        second = rank(x, y, ix, folds, need, lambda: None)
        np.testing.assert_array_equal(first[folds[ix] == 2], second[folds[ix] == 2])
        self.assertFalse(np.array_equal(first, second))

    def test_group_bootstrap(self):
        m = Problem(("blue is missing",), ("red", "blue"), ())
        rows = project(
            "A",
            [m] * 100,
            [("blue",)] * 100,
            [n // 2 for n in range(100)],
            None,
            lambda: None,
        )
        stats = summarize(rows, lambda: None, 40)
        self.assertEqual(stats["groups"], 50)
        self.assertEqual(stats["scores"][0], [1, 1, 1])
        self.assertEqual(stats["scores"][2], [1, 0.5, 0.5])
        self.assertEqual(stats["low"], stats["high"])
        self.assertEqual(stats["passed"], [False] * 3)
