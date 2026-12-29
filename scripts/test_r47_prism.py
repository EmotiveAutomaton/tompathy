"""No source data or model load. Test ordering and immutable prefix reuse."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import r47_prism as p


class TestPrism(unittest.TestCase):
    def test_response_sign_cannot_pick_the_panel(self):
        rows = [
            {
                "user_id": "r",
                "conversation_id": "c",
                "turn": j,
                "score": s,
                "user_prompt": "a",
                "model_response": t,
            }
            for j, s, t in [
                (0, 4, "x"),
                (0, 0, "y"),
                (1, 3, None),
                (2, 2, "z"),
                (2, None, "ignore"),
            ]
        ]
        pairs, a = p.roster(rows, lambda: None)
        self.assertEqual(pairs, [("a", "x"), ("a", "y"), ("a", "z")])
        self.assertEqual([a["missing"], a["multi"], a["menus"]], [1, 1, 2])
        first = [
            dict(row, score=10 - row["score"]) if row["score"] is not None else row
            for row in rows
        ]
        self.assertEqual((pairs, a), p.roster(first, lambda: None))

    def test_resume_a_partial_bank_exactly(self):
        texts = list(map(str, range(35)))
        values = np.eye(384, dtype=np.float32)
        with tempfile.TemporaryDirectory() as d, patch.object(p, "infer") as loader:
            folder = Path(d) / "part"
            folder.mkdir()
            p.features.batchwrite(
                folder / "worry-000000.npz",
                x=values[:32],
                signature=p.natural.signature(texts, p.natural.CURRENT),
            )
            with self.assertRaises(FileNotFoundError):
                p.worry(folder, texts, None, lambda: None, audit=True)
            loader.assert_not_called()
            loader.return_value.return_value = values[32:35]
            vec, h = p.worry(folder, texts, None, lambda: None, audit=False)
            loader.return_value.assert_called_once_with(["32", "33", "34"])
            np.testing.assert_array_equal(vec, values[:35])
            self.assertEqual(
                p.worry(folder, texts, None, lambda: None, audit=True)[1], h
            )
            with self.assertRaises(AssertionError):
                p.worry(folder, texts[::-1], None, lambda: None, audit=False)
            self.assertEqual(loader.call_count, 1)

    def test_missing_heads_only(self):
        with (
            tempfile.TemporaryDirectory() as d,
            patch.object(p.features, "pins") as pins,
            patch.object(p, "worry") as worry,
        ):
            folder = Path(d)
            base = np.eye(384, dtype=np.float32)[:3]
            p.features.batchwrite(folder / "inputs.npz", base=base)
            for name, n in [("tags", 19), ("worry", 1)]:
                p.features.batchwrite(
                    folder / (name + ".npz"),
                    weights=np.zeros((n, 384)),
                    bias=np.zeros(n),
                )
            pins.return_value = (
                folder,
                {"worry": "spec"},
                {"base/a": "b", "need/a": "b"},
                lambda x: np.zeros((len(x), 18)),
            )
            worry.return_value = (base[1:], {})
            p.complete(
                None,
                None,
                folder,
                ["a", "b", "c"],
                {"a": np.arange(38)},
                lambda: None,
                audit=False,
            )
            self.assertEqual(worry.call_args.args[1], ["b", "c"])
            with np.load(folder / "readings.npz") as z:
                np.testing.assert_array_equal(z["glass"][0], np.arange(38))
                np.testing.assert_array_equal(z["fresh"], [1, 2])
                self.assertTrue(np.all(z["glass"][1:, 10:29] == 0.5))
