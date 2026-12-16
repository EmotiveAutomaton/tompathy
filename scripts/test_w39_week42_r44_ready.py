"""Fixtures for the next eligible CPU units, without any reader or study input."""

import unittest
from types import SimpleNamespace

from scipy.stats import binomtest
from w39_leg40_gpu import hash_ids
from w39_week42_r44_clarity import count_labels, second_draw, upper_cutoff
from w39_week42_r44_reread import compare, old, units


class ReadyTests(unittest.TestCase):
    def test_strict_exact_boundary(self):
        for n in range(295):
            k = upper_cutoff(n)
            if k is None:
                if n:
                    self.assertGreaterEqual(binomtest(0, n).proportion_ci().high, 0.5)
                continue
            self.assertLess(binomtest(k, n).proportion_ci().high, 0.5)
            self.assertGreaterEqual(binomtest(k + 1, n).proportion_ci().high, 0.5)

    def test_roster_and_missingness(self):
        keys = ["a", "b", "first1", "first2", "c", "d"]
        labels = ["CLEAR", "UNCLEAR", "UNCLEAR", "UNCLEAR", None, "CLEAR"]
        rows = [
            {
                "id": k,
                "index": i,
                "binding": "p",
                "values": {"clarity": x} if x else None,
            }
            for i, (k, x) in enumerate(zip(keys, labels))
        ]
        marks = second_draw(rows, "p", hash_ids(keys), hash_ids("abcd"), 4, 2)
        self.assertEqual(marks, ["CLEAR", "UNCLEAR", None, "CLEAR"])
        self.assertEqual(
            count_labels([1, 2, 3], marks),
            {
                "listed": 3,
                "unclear": 1,
                "clear": 1,
                "missing": 1,
                "maxWins": None,
                "maxShare": None,
            },
        )
        with self.assertRaises(ValueError):
            second_draw(rows, "p", hash_ids(keys), hash_ids("abdc"), 4, 2)
        with self.assertRaises(ValueError):
            count_labels([0, 0], marks)
        with self.assertRaises(ValueError):
            count_labels([-1], marks)

    def test_source_scope(self):
        settings = {s: {"reuse": s in ("forum", "stories")} for s in old.SOURCES}
        selected = units(settings)
        self.assertEqual(selected["stories"], "TP173-cal-stories-census")
        self.assertEqual(selected["talk"], "TP184-cal-talk")
        self.assertEqual(sum(n.startswith("TP184") for n in selected.values()), 7)
        settings["support"]["reuse"] = True
        with self.assertRaises(ValueError):
            units(settings)

    def test_original_operator_and_rows_required(self):
        op = SimpleNamespace(
            verdict=lambda result, field, score: {"verdict": "met", "reason": "fixture"}
        )
        name = "TP160-s"
        result = {"mean": {"adds": {"est": 0.05}}}
        data = {
            name: {
                "primary": "full",
                "panels": {"full": {"results": {"registered": result}}},
            }
        }
        before = dict(
            unit=name,
            source="s",
            panel="full",
            form="registered",
            **old.read_add(op, result, "mean", {"margin": None}),
        )
        prior = {"panels": [before], "primaryBySource": {"s": "unavailable"}}

        def run(margin):
            return compare(
                op, {name: "s"}, data, prior, {"s": {"margin": margin}}, lambda: None
            )

        self.assertEqual(run(0.05)[1]["s"], "adds")
        self.assertEqual(run(0.051)[1]["s"], "could not say")
        before["operatorVerdict"] = "missed"
        with self.assertRaises(ValueError):
            run(0.05)
        prior["panels"].append(before.copy())
        with self.assertRaises(ValueError):
            run(0.05)
