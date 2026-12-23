"""Small Round 44 invariants. No host, corpus, model, or reader access."""

import unittest
from pathlib import Path

import numpy as np
from r44_b import compute
from r44_companion import cases, frozen_folds
from r44_live import binning
from r44_meetings import fixture
from r44_modes import drift, simulate
from r44_replication import check_release, seal
from r44_test import interval
from r44_text import form, label


class Round44(unittest.TestCase):
    def test_locked(self):
        with self.assertRaises(ValueError):
            check_release(None, {})
        with self.assertRaises(ValueError):
            seal(Path("does-not-exist"), None, Path("missing"))
        with self.assertRaises(ValueError):
            compute(None, None, "TP247-reserve-A", None)

    def test_meetings(self):
        fixture()

    def test_membership(self):
        graph = {"a": "b", "b": "b", "c": "c"}
        self.assertEqual(
            frozen_folds(graph, {"a": 3, "c": 1}), {"a": 3, "b": 3, "c": 1}
        )
        with self.assertRaises(AssertionError):
            frozen_folds(graph, {"a": 1, "b": 3, "c": 1})

    def test_reply_order(self):
        self.assertEqual(
            [
                label(t)
                for t in [
                    "> I fixed this\nI am sorry",
                    "we reverted",
                    "my mistake",
                    "unfair",
                    "I fixed it, liar",
                    "see article",
                ]
            ],
            list("HRHMXN"),
        )

    def test_opening(self):
        plans = "\nOption A: " + "plan " * 20 + "\nOption B: " + "action " * 20
        short = "Would you prefer speed or precision?"
        self.assertEqual(form(short + plans, 1, 0, 240), 3)
        self.assertEqual(form(short + plans, 0, 1, 240), 0)
        self.assertNotEqual(form(short, 1, 0, 360), 3)
        long = "For " + "this " * 48 + short
        self.assertNotEqual(form(long + plans, 1, 0, 240), 3)
        self.assertEqual(form(long + plans, 1, 0, 360), 3)

    def test_no_future(self):
        seq = [
            (0, 1, "A", 1, 1, "first", 0),
            (1, 2, "B", 3, 3, "we need money", 0),
            (2, 3, "C", 1, 1, "yes", 0),
            (3, 4, "D", 2, 2, "well said", 0),
            (4, 5, "A", 5, 5, "we should save some money", 0),
            (6, 7, "D", 1, 1, "yes", 0),
            (90, 91, "B", 4, 4, "but we need money", 0),
        ]
        a = list(cases(seq, None))
        seq[-1] = (90, 91, "B", 4, 4, "I like it too", 0)
        b = list(cases(seq, None))
        self.assertEqual((a[0][-1], b[0][-1]), (1, 0))
        for u, v in zip(a, b, strict=True):
            for j in (0, 1):
                np.testing.assert_array_equal(u[j], v[j])

    def test_causal_filter(self):
        y, s, _ = simulate(np.random.default_rng(82), "drift", 0)
        z = drift(y, s)[0]
        y[-1, 50] += 999.0
        np.testing.assert_array_equal(z[-1, :45], drift(y, s)[0][-1, :45])
        x = binning(
            [(0, 75, 1, 1, 1, "a"), (5, 10, 1, 1, 1, "b")], {"a": [7.0], "b": [2.0]}
        )
        np.testing.assert_array_equal(x[:, 0], [2.0, 2.0, 7.0])

    def test_refits(self):
        x = np.column_stack([np.tile([0.0, 1], 50), np.ones(100), np.arange(100)])
        y = x @ np.array([0.43, 1, 3.0])
        keys = np.repeat(np.arange(50), 2)
        a = interval(x, y, keys, "fixture")
        np.testing.assert_allclose(a["estimate"], [0.43])
        np.testing.assert_allclose(a["interval"], [[0.43, 0.43]])
        self.assertIsNone(interval(x[:20], y[:20], keys[:20], "fixture"))


if __name__ == "__main__":
    unittest.main()
