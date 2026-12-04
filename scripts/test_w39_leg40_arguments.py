import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import word_table_lane as lane
from w39_leg40_arguments import agreement, conditional_fit, scores
from w39_leg40_award_followup import followups, surprise


class MatchedArguments(unittest.TestCase):
    def test_only_strictly_later_same_writer_followup(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            files = {k: folder / k for k in ("conversations.json", "utterances.jsonl")}
            files["conversations.json"].write_text(
                json.dumps({"t": {"op-userID": "starter"}})
            )
            sample = [
                {
                    "id": "a",
                    "sourceId": "w",
                    "author": "guest",
                    "award": 1,
                    "conversation": "t",
                    "earlier": 0,
                    "at": 2,
                }
            ]
            entries = [
                ("prior", "guest", "t", 1, "previous"),
                ("w", "guest", "t", 2, "index"),
                ("giver", "starter", "w", 3, "delta"),
                ("tie", "guest", "giver", 4, "at confirmation"),
                ("bot", "deltabot", "giver", 4, "Delta awarded to /u/guest"),
                ("skip", "guest", "giver", 5, "[deleted]"),
                ("next", "guest", "giver", 6, "after"),
            ]
            files["utterances.jsonl"].write_text(
                "\n".join(
                    json.dumps(
                        {
                            "id": k,
                            "root": "t",
                            "reply-to": parent,
                            "user": who,
                            "timestamp": ts,
                            "text": raw,
                        }
                    )
                    for k, who, parent, ts, raw in entries
                )
            )
            data, coverage = followups(files, sample, lambda: None)
            self.assertEqual(data, {"a": (0, "next", "after")})
            self.assertEqual(coverage["usable"], 1)

    def test_within_thread_shuffles_and_no_movable_rate(self):
        data = [
            (f"t{i}", float(j), float(i % 3), 2.0 - 0.25 * j + (i % 3) / 10)
            for i in range(12)
            for j in range(2)
        ]
        result = surprise(data, lambda: None)
        self.assertAlmostEqual(result["slope"], -0.25)
        self.assertTrue(result["belowBand"])
        self.assertLess(result["secondBuildAbsoluteDifference"], 1e-10)
        self.assertIsNone(
            surprise([(str(i), *row[1:]) for i, row in enumerate(data)], lambda: None)[
                "belowBand"
            ]
        )

    def test_agreement_ties_and_missing(self):
        left = dict(enumerate([1, 3, 3, 7, 7, None]))
        right = dict(enumerate([2, 3, 3, 6, 7, 1]))
        a = agreement(left, right)
        self.assertEqual(a["tableLowHigh"], [[3, 0], [0, 2]])
        self.assertEqual(a["kappa"], 1)
        self.assertEqual(a["commonValid"], 5)
        self.assertIsNone(agreement({0: 2}, {0: 3})["kappa"])
        self.assertFalse(agreement({0: None}, {0: 3})["qualified"])

    def test_matched_odds_and_nonidentification(self):
        # Independent matched contrasts, with closed-form odds of 3 and 1/2.
        x = np.array([[1, 0], [-1, 0], [0, 1], [0, -1]], dtype=float)
        counts = np.array([9, 3, 4, 8])
        np.testing.assert_allclose(
            conditional_fit(x, counts), np.log([3, 0.5]), atol=1e-8
        )
        self.assertIsNone(conditional_fit(x, np.array([1, 1, 0, 0])))
        self.assertIsNone(conditional_fit(x, np.array([1, 0, 1, 0])))

    def test_score_return_rejects_extra_fields_and_reordering(self):
        with tempfile.TemporaryDirectory() as d:
            week = Path(d)
            job = week / "jobs/G32"
            job.mkdir(parents=True)
            rows = [
                {"id": "a", "values": {"W-r40_argument": {"argument": 5}}},
                {"id": "b", "values": {"W-r40_argument": None}},
            ]

            def save():
                p = job / "rows.jsonl"
                p.write_text("\n".join(map(json.dumps, rows)), encoding="utf8")
                (job / "done.json").write_text(
                    json.dumps({"rows": 2, "rowsPin": lane.pin(p)})
                )

            save()
            self.assertEqual(scores(week, "G32", ["a", "b"]), {"a": 5, "b": None})
            with self.assertRaises(ValueError):
                scores(week, "G32", ["b", "a"])
            rows[0]["text"] = "extra field"
            save()
            with self.assertRaises(ValueError):
                scores(week, "G32", ["a", "b"])


if __name__ == "__main__":
    unittest.main()
