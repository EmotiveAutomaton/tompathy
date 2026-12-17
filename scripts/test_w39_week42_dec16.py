"""Small synthetic checks for the December 16 CPU queue."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import tp197_line as line
from rapid_gpu import require_pin
from w39_week42_answer_count import cap16, edges16
from w39_week42_crossing import CELLS16, calibration_decision, opposite
from w39_week42_descriptions16 import (
    FIELDS,
    LEGS,
    NAMES,
    PAIRS,
    crossings,
    pair_fit,
    patterns,
)
from w39_week42_line16 import CELLS, cached
from w39_week42_negotiation16 import project, successors
from w39_week42_r44 import LINE_PIN


def bounds(sign):
    return {"est": sign, "lo": sign - 0.25, "hi": sign + 0.25}


class LocalTests(unittest.TestCase):
    def test_frozen_line_and_generated_missingness(self):
        require_pin(Path(line.__file__), LINE_PIN)
        self.assertEqual(sum(CELLS.values()), 460)
        theta = np.zeros(18)
        self.assertTrue(np.allclose(line.probs(theta), 0.2))
        present = np.arange(120).reshape(20, 6) % 7 != 0
        codes = line.make_codes(theta, present, seed=3)
        self.assertTrue(np.array_equal(codes < 0, ~present))
        counts = np.array([np.bincount(col[col >= 0], minlength=5) for col in codes.T])
        np.testing.assert_equal(line.make_counts(theta, present, seed=3), counts)
        self.assertAlmostEqual(
            line.deviance(theta, counts), line.deviance_parts(theta, counts).sum()
        )

    def test_checkpoint_pins(self):
        with TemporaryDirectory() as root:
            dest = Path(root) / "fit.json"
            cached(dest, {"seed": 0}, lambda: 3)
            self.assertEqual(cached(dest, {"seed": 0}, lambda: self.fail())["value"], 3)
            with self.assertRaises(ValueError):
                cached(dest, {"seed": 1}, lambda: 0)

    def test_pair_orientation_and_reference(self):
        class Probe:
            def run(self, y, x, person, **opts):
                self.flags = (y, x, person, opts)
                return {"void": False, "counts": {}, "coef": {}, "contrast": {}}

        op = Probe()
        pair_fit(op, np.array([[0, 4, 0, 1, -1, 3], [4, 0, 2, 1, 3, -1]]), "15")
        y, x, g, controls = op.flags
        self.assertEqual(y.tolist(), [1, 0, 1, 0, 1])
        self.assertEqual(g.tolist(), [0, 0, 0, 1, 1])
        self.assertFalse(x[2].any())
        self.assertFalse(controls["linear"])
        self.assertEqual(controls["contrasts"]["sadness_less_anger"], {"anger": -1})

    def test_signs_require_all_four_legs(self):
        fits = {k: {"slopes": {}} for k in PAIRS}
        for legs in LEGS.values():
            for key, field, sign in legs:
                fits[key]["slopes"][field] = bounds(sign)
        self.assertEqual(patterns(fits), {"fear": True, "shame": True})
        fits["21"]["slopes"]["sadness_less_anger"]["hi"] = 0
        self.assertEqual(patterns(fits), {"fear": False, "shame": True})

    def test_pattern_reversal_cannot_confirm(self):
        table = {f: {"columns": {k: {"d": bounds(0)} for k in FIELDS}} for f in NAMES}
        for f in NAMES[:2]:
            table[f]["columns"][FIELDS[0]]["d"] = bounds(1)
            table[f]["columns"][FIELDS[1]]["d"] = bounds(1 if f == "fear" else -1)
        initial = crossings(table)
        self.assertEqual(len(initial), 1)
        for f in NAMES[:2]:
            table[f]["columns"][FIELDS[0]]["d"] = bounds(-1)
        self.assertFalse(initial & crossings(table))

    def test_duplicate_annotation_and_no_skipping(self):
        def turn(k, text):
            return {"id": f"mturk_agent_{k}", "text": text, "task_data": None}

        source = [
            {
                "chat_logs": [
                    turn(1, "X"),
                    turn(2, "A"),
                    turn(1, "X"),
                    turn(1, "Z"),
                    turn(2, "B"),
                ],
                "annotations": [
                    ["X", "one"],
                    ["X", "two"],
                    ["Z", "three"],
                    ["B", "two, three"],
                ],
            }
        ]
        rows, labels = project(json.dumps(source))
        self.assertIsNone(labels[0])
        self.assertIsNone(labels[2])
        self.assertEqual(
            successors(rows, labels), [(2, {"three"}), (1, {"two", "three"})]
        )

    def test_repeat_replies_and_cap(self):
        person = np.repeat(np.arange(3), [35, 10, 32])
        np.testing.assert_equal(np.bincount(person[cap16(person)]), [30, 10, 30])
        _, _, returned, high = edges16(
            np.array([-1, 0, 1, 1]),
            np.array([1, 2, 1, 1]),
            np.ones(4),
            np.zeros(4, bool),
            np.ones(4, bool),
            np.array([0, 0, 1, 0], bool),
        )
        self.assertEqual(returned.tolist(), [True, False, False])
        self.assertEqual(returned.tolist(), high.tolist())

    def test_null_bar_and_planted_direction(self):
        cells = [
            {
                "cell": c,
                "n": n,
                "beta": b,
                "typed": t,
                "confirmed": 0,
                "voidFits": 0,
                "recovered": 16 if t >= 0.2 else 0,
            }
            for c, b, t, n in CELLS16
        ]
        self.assertEqual(calibration_decision(cells)["smallest"], 0.2)
        cells[0]["confirmed"] = 2
        self.assertFalse(calibration_decision(cells)["passed"])
        results = {k: {"interval": bounds(v)} for k, v in zip("abc", [1, -1, 0])}
        self.assertEqual(opposite(results, results), [("a", "b")])


if __name__ == "__main__":
    unittest.main()
