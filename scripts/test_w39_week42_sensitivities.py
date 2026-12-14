import unittest

import numpy as np
import word_table_lane as lane
from w39_week42_factor_check import flagged, grid_sheet
from w39_week42_topup_audit_sudden import slope_word
from w39_week42_topup_audit_worry import match
from w39_week42_topup_isear import NAMES, SENSITIVITY, three_ratings
from w39_week42_unseen import select
from w39_week42_worry_factors import check_panel
from w39_week42_writer_halves import RATINGS, count
from w39_week42_writer_pair import difference


class ScopeTests(unittest.TestCase):
    def test_writer_counts_require_every_rating(self):
        kept, gone = {"word": {"word": "kept"}}, {"word": {"word": "gone"}}
        cells = {k: {"writer": kept, "readers": gone} for k in RATINGS}
        self.assertEqual(count(cells)["difference"], 22)
        cells.pop(RATINGS[0])
        with self.assertRaises(ValueError):
            count(cells)

    def test_suddenness_uses_original_size_and_interval(self):
        self.assertEqual(slope_word(.08, .01, .17), "kept")
        self.assertEqual(slope_word(.02, -.02, .07), "gone")
        self.assertEqual(slope_word(.09, -.01, .11), "could not say")

    def test_training_and_development_writers_both_excluded(self):
        split = {"train": [0], "development": [1], "test": [2, 3, 4]}
        lookup = {lane.string_pin("R37:23:envent:" + str(i)): w for i, w in enumerate("ababc")}
        mask, train, dev = select(split, lookup, list("abc"))
        self.assertEqual((list(mask), train, dev), ([False, False, True], 1, 1))
        with self.assertRaises(ValueError):
            select(split, lookup, list("cba"))

    def test_only_one_to_one_exact_long_texts(self):
        rows = [{"id": str(i), "kind": "long", "text": s}
                for i, s in enumerate(["A", "B", "B", "C", "d"])]
        rows.append({"id": "s", "kind": "short", "text": "X"})
        self.assertEqual(match(["A", "B", "C", "C", "D", "X"], rows), [(0, "0")])

    def test_matched_difference(self):
        x = np.arange(30)
        self.assertEqual(difference(x, x)["hi"], 0)
        self.assertEqual(difference(x + 1, x)["lo"], 1)
        with self.assertRaises(ValueError):
            difference(x, x[1:])

    def test_invalid_draw_is_counted_even_with_defined_point(self):
        class Operator:
            def _factor(self, x, y, r):
                return 1.1 if np.unique(y).size > 1 else np.nan

        result = check_panel(Operator(), np.array([1, 2]), np.array([[0], [1]]),
                             [0.8], np.array([[0, 1], [1, 1]]), lambda: None)
        self.assertEqual(result["point"], 1.1)
        self.assertEqual(result["undefined"], 1)

    def test_three_targets_and_unsplit_respondents(self):
        data = np.arange(20).reshape(4, 5)
        who = np.array([0, 1, 1, 0])
        spec = {"unit": SENSITIVITY, "targets": NAMES[:3]}
        y, splits = three_ratings(data, ["a", "b"], who, spec)
        np.testing.assert_equal(y, data[:, :3])
        self.assertEqual(len(set(who[splits["0"]]) & set(who[splits["1"]])), 0)
        with self.assertRaises(ValueError):
            three_ratings(data, ["a", "b"], who, dict(spec, targets=NAMES[1:4]))

    def test_nonfinite_factor_must_not_be_interpreted_as_a_perfect_control(self):
        self.assertEqual(min(1.0, float("nan")), 1.0)
        bad = {"factor": None, "lead_corrected": {"est": -0.8}}
        data = [{"scores": {"bad": bad, "ordinary": {"factor": None, "lead_corrected": None},
                            "eligible": dict(bad, factor=1.1)}}]
        self.assertEqual(list(flagged(data)), [{"path": ["0"], "scores": ["bad"]}])

    def test_derived_table_keeps_unadjusted_effects_and_preserves_receipt(self):
        c = {"est": 0.1, "lo": 0.05, "hi": 0.15}
        result = {"scores": {"a": {"factor": None, "lead_corrected": c}},
                  "mean": dict.fromkeys(("lead", "lead_corrected", "adds"), c),
                  "shuffles": {"adds": 3, "leads": 1}}
        d = {"primary": "A", "panels": {"A": {"result": result}}}
        sheet = {"limit": "Original"}
        safe = grid_sheet(d, sheet)
        self.assertEqual([safe["rows"][0][i] for i in (1, 4, 7)], [0.1, "unavailable", 0.1])
        self.assertEqual(sheet, {"limit": "Original"})
        result["scores"]["a"]["factor"] = 1.2
        self.assertIs(grid_sheet(d, sheet), sheet)


if __name__ == "__main__":
    unittest.main()
