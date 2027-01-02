"""Synthetic head tests only."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import r50_relations as r


class TestRelations(unittest.TestCase):
    def test_both_orders_and_readback(self):
        calls = []

        def reader(query, answer):
            calls.append(answer)
            a, b = [0.7, 0.2, 0.1, 0.9], [0.3, 0.2, 0.5, 0.5]
            return (a + b) if answer == "yes" else (b + a)

        first = [("x", "yes", "no")]
        x = r.classify(reader, first)
        y = r.classify(reader, [("x", "no", "yes")])
        self.assertEqual(calls[:2], calls[2:])
        np.testing.assert_array_equal(x, y[:, ::-1])
        self.assertNotEqual(x[0, 0, 0], x[0, 0, 4])
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "part.npz"
            pin = r.batch(p, ["a" * 64], reader, first, lambda: None)
            self.assertEqual(r.batch(p, ["a" * 64], None, first, lambda: None), pin)
            self.assertRaises(
                ValueError, r.batch, p, ["b" * 64], None, first, lambda: None
            )

    def test_invalid(self):
        for k, v in ((0, np.nan), (1, -0.1), (3, 0.01), (0, 0.35), (7, 1.01)):
            x = np.full((2, 2, 8), 1 / 3)
            x[1, 1, k] = v
            self.assertRaises(ValueError, r.verify_values, x, 2)
        self.assertRaises(ValueError, r.verify_values, np.zeros((1, 8)), 1)


if __name__ == "__main__":
    unittest.main()
