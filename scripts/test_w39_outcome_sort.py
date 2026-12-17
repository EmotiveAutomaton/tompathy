"""Constructed controls for the TP177 source-blocked comparison."""
import unittest

from w39_week42_outcome_sort import DRAWS, KINDS, corrected, panels, source_sort


def table(rows):
    return source_sort(rows, KINDS, lambda: None)


class SortingControls(unittest.TestCase):
    def test_no_cross_source_comparison(self):
        data = [(str(i), "a" if i < 6 else "b", KINDS[i // 6], float(i)) for i in range(12)]
        self.assertEqual(table(data)["NET"]["reason"], "no source has both groups")

    def test_minimum_questions_and_unique_identity(self):
        data = [(str(i), "a", "NET" if i < 5 else "SINGLE", float(i)) for i in range(12)]
        self.assertNotIn("meanLead", table(data)["NET"])
        with self.assertRaises(ValueError):
            table(data + data[:1])

    def test_equal_source_weights_and_within_source_rotations(self):
        rows = []
        for block, offset, signal, size in [("one", 200, -1, 12), ("two", -100, -3, 2)]:
            for i in range(size):
                rows.append((block + str(i), block, KINDS[i % 2], offset + signal * (i % 2 == 0)))
        result = table(rows)
        self.assertEqual(result["NET"]["difference"], -2)
        self.assertEqual(result["SINGLE"]["difference"], 2)
        self.assertEqual(result["NET"]["meanLead"], 48)
        self.assertEqual(result["NET"]["draws"], DRAWS)
        self.assertLess(result["NET"]["atOrBelow"], DRAWS // 20)
        self.assertEqual(result, table(rows))

    def test_ties_preserve_both_tails(self):
        data = [(str(i), "a", KINDS[i % 2], 0.) for i in range(12)]
        result = table(data)["NET"]
        self.assertEqual(result["atOrAbove"], DRAWS)
        self.assertEqual(result["atOrBelow"], DRAWS)

    def test_void_control_rejected(self):
        score = {"void": True, "scores": {"y": {"lead_corrected": {"est": .5}}}}
        with self.assertRaises(ValueError):
            corrected(score, "y")
        score["void"] = False
        self.assertEqual(corrected(score, "y"), .5)

    def test_separate_full_panel_and_repeated_forecasts(self):
        def scored(value):
            return {"void": False, "score_names": ["mark"],
                    "scores": {"mark": {"lead_corrected": {"est": value}}}}

        def panel(value):
            return {"primary": "base", "panels": {"base": {"results": {"registered": scored(value)}}}}

        parents = {"TP160-talk-early": panel(1.), "TP160-talk": panel(4.), "other": panel(0.),
                   "pair": {"pairs": {"x": {"forms": {"length": scored(3.)}},
                                      "y": {"forms": {"length": scored(8.), "signed": scored(-3.)}}}}}
        rows = [{"id": i, "outcome": "mark", "tp160": [], "tp163": []} for i in range(60)]
        for i in range(58):
            rows[i]["tp160"] = ["other" if i else "TP160-talk-early"]
        for i in range(41, 60):
            rows[i]["tp163"] = [{"unit": "pair", "forecast": name} for name in ("x", "y")]
        tables = panels(rows, parents)
        self.assertEqual(tables["prospective"], {0: 4.})
        self.assertEqual(tables["historical"][0], 1.)
        self.assertEqual(len(tables["historical"]), 60)
        self.assertEqual(len(tables["TP163"]), 19)
        self.assertEqual(tables["TP163"][59], 0.)


if __name__ == "__main__":
    unittest.main()
