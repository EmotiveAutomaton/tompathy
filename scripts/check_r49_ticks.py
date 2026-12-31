"""Blind temporal join checks with invented indices and arrays only."""

import unittest
import tempfile
from pathlib import Path
import numpy as np

from r49_ticks import Population, draw, materialize, plan
import word_table_lane as lane


def noop():
    pass


class Clocks(unittest.TestCase):
    def test_endpoints_and_zero_length(self):
        ids = np.arange(10)
        lengths = np.array([1, 0, 2, 1, 2, 3, 1, 7, 1, 0])
        panel = Population(ids, lengths, ids % 5, ids % 5)
        panel.validate()
        all_ticks = draw(panel, ids >= 0, "fixture")
        target = [(i, t) for i, n in enumerate(lengths) for t in range(n)]
        self.assertEqual(target, list(map(tuple, all_ticks[:, :2])))
        with self.assertRaises(ValueError):
            draw(panel, ids == 1, "fixture")

    def test_joint_nested_and_order_invariant(self):
        g = np.repeat(np.arange(20), 10)
        c = np.tile(np.arange(10), 20)
        row = np.arange(len(g))
        index = [row, 1 + row % 15, g, g % 5, c, c % 2]
        panel = Population(*index)
        shuffled = Population(*[m[::-1] for m in index])
        counts = np.zeros(len(g))
        for fold in range(5):
            for half in (0, 1):
                a = plan(panel, "toy", fold, half)
                b = plan(shuffled, "toy", fold, half)
                for role in ("fit", "tune", "test"):
                    np.testing.assert_array_equal(a[role], b[role])
                for k, j in (("fit", "tune"), ("fit", "test"), ("tune", "test")):
                    for col in (2, 3):
                        self.assertFalse(set(a[k][:, col]) & set(a[j][:, col]))
                counts[np.unique(a["test"][:, 0])] += 1
        np.testing.assert_array_equal(counts, np.ones_like(counts))
        with self.assertRaises(ValueError):
            plan(panel, "toy", 1)
        with self.assertRaises(ValueError):
            plan(Population(row, 1 + row % 15, g, row % 5, c, c % 2), "toy", 1, 1)

    def test_long_side_sampling(self):
        ids = np.arange(30)
        p = Population(ids, np.full(30, 800), ids % 15, ids % 5)
        a = plan(p, "partner", 1)["test"]
        self.assertTrue(np.all(a[:, 3] == -1))
        self.assertEqual(len(np.unique(a[:, :2], axis=0)), 3 * 96)
        self.assertTrue(np.all(np.unique(a[:, 2], return_counts=True)[1] == 96))
        self.assertFalse(np.array_equal(a, plan(p, "other", 1)["test"]))

    def test_load_keeps_silent_bins_and_checks_pins(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            f = d / "00000.npz"
            states = np.zeros((5, 13, 768), "f")
            states[:, 2:6, :] = np.array([1.0, 3.0, 5.0, 7.0, 19.0])[:, None, None]
            x = np.zeros((2, 26))
            x[:, 3] = [0, 1]
            x[:, 20] = [1, 0]
            np.savez(
                f,
                signature="fixture",
                samples=np.int64(8888),
                states=states,
                support=np.array([6, 6, 6, 6, 2]),
                acoustic=x,
            )
            addresses = np.array([[0, 0, 3, -1], [0, 1, 3, -1]])
            inv = [("fixture", lane.pin(f), 8888)]
            r = materialize(d, inv, addresses, noop)
            self.assertEqual(r["voiced"].tolist(), [False, True])
            self.assertEqual(r["low"][:, 0].tolist(), [2.0, 6.0])
            with self.assertRaises(ValueError):
                materialize(d, [("fixture", "wrong", 8888)], addresses, noop)
            for t in (0, 2, -1):
                addresses[1, 1] = t
                with self.assertRaises(ValueError):
                    materialize(d, inv, addresses, noop)


if __name__ == "__main__":
    unittest.main()
