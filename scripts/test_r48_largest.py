"""Frozen predictions and arithmetic controls only."""

import unittest

import numpy as np
from r48_largest import check_saved
from r48_reaction import report


def noop():
    pass


class Largest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(48285)
        g = np.arange(24000) % 135
        n = len(g)
        indices = np.arange(n)
        y = rng.integers(0, 4, size=n)
        z = rng.normal(size=(n, 4, 3))
        loss = np.log(np.exp(z).sum(1)) - z[indices, y]
        self.arrays = {
            "fold": g % 5,
            "component": g,
            "order": indices,
            "donor": (indices + 5) % n,
            "included": np.ones(n, bool),
            "length": np.ones(n, int),
            "target": y,
            "logits": z,
            "loss": loss,
        }
        self.receipt = {
            "panel": report(loss, g, "community"),
            "needed": n,
            "excluded": 0,
        }

    def test_equal_sizes(self):
        result = check_saved(self.arrays, self.receipt, noop)
        self.assertGreater(result["largestTies"], 1)
        self.assertEqual(result["sensitivity"]["clusters"], 134)
        self.assertEqual(result["sensitivity"]["n"] + result["excluded"], 24000)

    def test_invalid_donor(self):
        self.arrays["donor"][3] = 3
        with self.assertRaises(AssertionError):
            check_saved(self.arrays, self.receipt, noop)

    def test_changed_forecast(self):
        self.arrays["logits"][23, 1, 1] += 1
        with self.assertRaises(AssertionError):
            check_saved(self.arrays, self.receipt, noop)
