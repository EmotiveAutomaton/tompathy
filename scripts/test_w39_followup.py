"""Focused constructed tests of next-block source handling and paired estimators."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import w39_transfer as transfer
import w39_worry_followup as study
import w39_talk_order as talk
from w39_anxiety_loss import length_groups
from w39_atlas import writer_means
from scipy.stats import spearmanr
from w39_transfer import TARGETS

OPS = Path(__file__).resolve().parents[1] / ".local/week-20261129/bundle/ops"


class BlockTwelve(unittest.TestCase):
    def test_word_median_joins_on_id_and_excludes_ties(self):
        rows = [{"id": k, "text": "a " * n} for k, n in zip("xyzw", [1, 2, 2, 4])]
        groups, info = length_groups(list("wzyx"), rows)
        self.assertEqual(info, {"medianWords": 2, "tied": 2, "originalTexts": 4})
        np.testing.assert_array_equal(groups["above"], [True, False, False, False])
        np.testing.assert_array_equal(groups["below"], [False, False, False, True])
        with self.assertRaises(ValueError):
            length_groups(list("wwyx"), rows)

    def test_writer_weighting_keeps_missing_people_and_unequal_text_counts(self):
        writer = np.array([2, 0, 2])
        values = np.array([[2., 6.], [1., 2.], [4., 8.]])
        got = writer_means(values, writer, np.bincount(writer, minlength=3))
        np.testing.assert_allclose(got, [[1., 2.], [np.nan, np.nan], [3., 7.]], equal_nan=True)

    def test_conversation_order_and_duplicate_rejection(self):
        rows = [{"id": k, "conversation": c, "text": k, "extra": "unused"}
                for k, c in (("a", "x"), ("b", "y"), ("c", "x"))]
        expected = [{"id": k, "text": k} for k in ("a", "c", "b")]
        self.assertEqual(talk.group_conversations(rows, 3, lambda: None), expected)
        with self.assertRaises(ValueError):
            talk.group_conversations(rows + rows[:1], 4, lambda: None)

    def test_both_readers_bind_the_same_prefix_and_reject_a_changed_order(self):
        rows = [{"id": k, "text": k} for k in ("a", "c", "b")]
        with tempfile.TemporaryDirectory() as folder, patch.object(talk, "ordered_rows", return_value=rows), \
             patch.object(talk, "TOTAL", 3), patch.object(talk, "PREFIX", 2):
            week = Path(folder)
            guard = lambda: None
            talk.prepare(week, guard)
            marker = week / "copies/G27-order.json"
            first = marker.read_bytes()
            talk.prepare(week, guard)
            self.assertEqual(marker.read_bytes(), first)
            self.assertEqual(talk.roster(week, "G27", guard), talk.roster(week, "Q51", guard)[:2])
            changed = json.loads(first)
            changed["prefixOrderPin"] = talk.id_pin(rows[1:])
            marker.write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                talk.roster(week, "G27", guard)


class WorryFollowup(unittest.TestCase):
    def test_restricted_reader_uses_its_own_receipt_and_order(self):
        with tempfile.TemporaryDirectory() as location:
            folder = Path(location)
            arm = folder / "C-direct"
            arm.mkdir()
            protocol = arm / "protocol.json"
            study.lane.write(protocol, {"test": True})
            binding = study.lane.pin(protocol)
            path = arm / "rows.jsonl"
            path.write_text(
                json.dumps(
                    {
                        "id": "example",
                        "index": 0,
                        "binding": binding,
                        "values": {"fear": 4},
                    }
                )
                + "\n"
            )
            study.lane.write(
                folder / "done.json",
                {
                    "arms": {"B-direct": {}},
                    "CCompleteWritersLong": {
                        "rows": 1,
                        "protocolPin": binding,
                        "rowsPin": study.lane.pin(path),
                    },
                },
            )
            self.assertEqual(
                study.load_answers(
                    folder, [{"id": "example"}], "C-direct", separate=True
                ),
                [{"fear": 4}],
            )
            with self.assertRaises(ValueError):
                study.load_answers(
                    folder, [{"id": "different"}], "C-direct", separate=True
                )

    def test_transfer_uses_source_training_ratings_and_orders_external_targets(self):
        from unittest.mock import Mock

        count = 6600
        with tempfile.TemporaryDirectory() as loc:
            week = Path(loc)
            (week / "cards/TP107a").mkdir(parents=True)
            transfer.lane.write(
                week / "cards/TP107a/result.json",
                {"control": {"happinessControl": "passed"}},
            )
            folder = week / "copies"
            folder.mkdir()
            ids = np.arange(count)
            event_y = np.column_stack((ids % 7 + 1, ids % 5 + 1))
            path = folder / "event-targets.npz"
            np.savez(path, id=ids[::-1], values=event_y[::-1])
            transfer.lane.write(folder / "events.json", {"pin": "roster"})
            transfer.lane.write(
                path.with_suffix(".json"),
                {
                    "generation": transfer.GEN,
                    "targets": TARGETS,
                    "originalRoster": "roster",
                    "pin": transfer.lane.pin(path),
                },
            )
            y = np.arange(36).reshape(4, 9)
            x = np.arange(12).reshape(4, 3)
            a = {
                k: "4"
                for k in (
                    "depressed",
                    "unhappy",
                    "angry",
                    "frustrated",
                    "happy",
                    "joyful",
                    "pleased",
                    "enjoyment",
                )
            }
            support = [
                {"writer": i, "measures": dict(study=3, **a)} for i in range(396)
            ]
            op = Mock()
            with (
                patch.dict(sys.modules, {"op_taught": op}),
                patch.object(
                    transfer,
                    "frozen",
                    side_effect=[([], {}), (support, {"x": np.ones((396, 3))})],
                ),
                patch.object(
                    transfer,
                    "event_inputs",
                    return_value=(
                        {"id": ids, "writer": ids // 2},
                        {"x": np.ones((count, 3))},
                        None,
                    ),
                ),
                patch.object(
                    transfer,
                    "per_text",
                    return_value=(None, (np.arange(4), np.zeros(4), None), y, None, x),
                ),
            ):
                result = transfer.measure(week, "TP107d", lambda: None)
            first, second = op.transfer.call_args_list
            np.testing.assert_equal(first.args[4], event_y)
            np.testing.assert_equal(
                first.args[1],
                y[:, [transfer.SCALES.index(k) for k in ("anxiety", "relaxation")]],
            )
            np.testing.assert_equal(second.args[4], np.full((396, 3), 4.0))
            self.assertEqual(result["counts"]["eventWriters"], 3300)

    def test_whole_writer_intervals_match_explicit_repeat_sample(self):
        v = np.array(
            [
                [2, 4, 4],
                [4, 2, 5],
                [4, 1, 3],
                [1, 4, 4],
                [3, 2, 1],
                [5, 2, 6],
                [4, 1, 1.0],
            ]
        )
        who = np.array([1, 1, 2, 3, 3, 3, 4])
        with patch.object(sys, "path", [str(OPS), *sys.path]):
            value = study.paired(v, who, lambda: None, draws=64)
        rng = np.random.default_rng(23)
        sampled = []
        for w in rng.multinomial(4, np.full(4, 0.25), size=64):
            a = np.repeat(v, w[who - 1], axis=0)
            if any(len(np.unique(col)) < 2 for col in a.T):
                continue
            sampled.append(
                spearmanr(a[:, 0], a[:, 2]).statistic
                - spearmanr(a[:, 0], a[:, 1]).statistic
            )
        np.testing.assert_allclose(
            value["interval"], np.quantile(sampled, [0.025, 0.975]), atol=1e-10
        )
        self.assertEqual(value["validDraws"], len(sampled))

    def test_tie_and_unmapped_channel_are_not_unique_hits(self):
        table = study.choice_table(
            np.array([[2, 1], [1, 1], [0, 2], [1, 0.0]]),
            [{"fear", "anxiety"}, set()],
            ["fear", "sadness", "happiness", None],
        )
        self.assertEqual(
            (table["used"], table["uniqueHits"], table["possibleHits"]), (3, 0, 1)
        )

    def test_missing_reader_has_no_comparison(self):
        value = study.paired(
            np.array([[1, 2, np.nan], [2, 1, np.nan]]),
            np.arange(2),
            lambda: None,
            draws=4,
        )
        self.assertEqual(
            (value["rows"], value["validDraws"], value["estimate"]), (0, 0, None)
        )

    def test_concern_map_and_missing_marks(self):
        from unittest.mock import Mock

        mapping = json.loads(study.MAPPING.read_bytes())["items"]
        cases = {f"ccaq_worry_{key}_wave3": "5" for key in mapping}
        rows = [
            {
                "id": str(i),
                "writer": str(i),
                "wave": 3,
                "kind": "long",
                "concerns": cases,
            }
            for i in range(3)
        ]
        op = Mock()
        with patch.dict(sys.modules, {"op_own_cross": op}):
            summary = study.concern_table(
                rows, [None, {"need": "none"}, {"need": "body"}], mapping
            )
        readings = op.run.call_args.args[0]
        self.assertTrue(np.isnan(readings[0]).all())
        self.assertEqual(readings[1].sum(), 1)
        self.assertEqual(readings[2, summary["readingOrder"].index("body")], 1)
        self.assertEqual(summary["outcomeOrder"], ["belonging", "body", "money"])
        self.assertEqual(TARGETS, ("anxious", "calm"))


if __name__ == "__main__":
    sys.path.insert(0, str(OPS))
    unittest.main()
