"""Fixtures for the next eligible CPU units, without any reader or study input."""

import unittest
from types import SimpleNamespace

import numpy as np
from scipy.stats import binomtest
from w39_leg40_gpu import hash_ids
from w39_week42_r44_chronology import rotation_budget, rotation_summary
from w39_week42_r44_clarity import count_labels, second_draw, upper_cutoff
from w39_week42_r44_forecast import interval
from w39_week42_r44_shares import matched_means, sensitivity
from w39_week42_r44_reread import compare, old, units


class ReadyTests(unittest.TestCase):
    def test_share_match_on_available_texts_only(self):
        writers = [1, 1, 1, 2, 3]
        tags = np.repeat(np.arange(5.)[:, None], 19, axis=1)
        x, y, ids, names, used = matched_means(
            writers, tags, [[3, 1], [5, 1], None, [2, 4], [None, None]])
        self.assertEqual(used, 3)
        np.testing.assert_array_equal(ids, [1, 2])
        np.testing.assert_array_equal(y, [3., -2.])
        np.testing.assert_array_equal(x[:, 0], [.5, 3.])
        self.assertEqual(len(names), 17)
        self.assertNotIn("romance", names)
        self.assertNotIn("indep", names)

    def test_share_sensitivity_requires_strict_noise_control(self):
        cells = [dict(target=t, hits=n, panels=20) for t, n in
                 zip((0., .2, .4, .6), (1, 15, 16, 17))]
        self.assertEqual(sensitivity(cells), .4)
        cells[0]["hits"] = 2
        self.assertIsNone(sensitivity(cells))
        with self.assertRaises(ValueError):
            sensitivity(cells[:3])

    def test_undefined_forecast_correction_cutoff(self):
        values = np.linspace(0., 1., 2000)
        mask = np.ones(2000, bool)
        mask[:19] = False
        values[~mask] = np.nan
        result = interval(.5, values, mask)
        self.assertEqual(result["omitted"], 19)
        np.testing.assert_allclose(result["interval"], np.quantile(values[19:], [.025, .975]))
        mask[19] = False
        self.assertIsNone(interval(.5, values, mask)["interval"])
        with self.assertRaises(ValueError):
            interval(.5, values, np.ones(2000, bool))

    def test_ten_directions_stop_only_above_twelve_hours(self):
        self.assertFalse(rotation_budget(2160)["stop"])
        self.assertTrue(rotation_budget(2161)["stop"])
        with self.assertRaises(ValueError):
            rotation_budget(float("nan"))

    def test_control_differences_pair_before_quantiles(self):
        prior = np.arange(200, dtype=float)
        observed = dict(difference=-1., derivedPride=True)
        table = rotation_summary(prior, prior[::-1], observed)
        np.testing.assert_allclose(table["difference"], [-189.05, 0, 189.05])
        self.assertTrue(table["derivedPride"])
        self.assertIsNone(rotation_summary(prior, prior[:10], observed)["difference"])
        missing = list(prior)
        missing[10] = None
        bad = rotation_summary(prior, missing, observed)
        self.assertEqual(bad["finite"], 199)
        self.assertIsNone(bad["dated"])
        with self.assertRaises(ValueError):
            rotation_summary(prior, prior[:11], observed)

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
