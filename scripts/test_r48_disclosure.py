"""Constructed clue routing checks, independent of any live dialogue."""
import unittest

from r48_disclosure import trace, NEUTRAL


class Trace(unittest.TestCase):
    def check_path(self, text, clue, choice, public, counts):
        row = {"answer": str(choice), "reason": "stop"}
        output = {"reply": public, "valid": True}
        self.assertEqual(trace(text, [clue], row, output), counts)

    def test_identifies_why_a_clue_was_lost(self):
        self.check_path("Silence.", "Thursday", 1, NEUTRAL, [1, 0, 0, 0, 0])
        self.check_path("When?", "Thursday", 1, NEUTRAL, [1, 1, 0, 0, 0])
        self.check_path("Which venue?", "venue", 0, NEUTRAL, [1, 1, 1, 0, 0])
        self.check_path("Which venue?", "venue", 1, "venue", [1, 1, 1, 1, 1])
        self.check_path("Which venue?", "venue" * 401, 1, NEUTRAL, [0, 1, 0, 0, 0])

    def test_reject_unlicensed_disclosure(self):
        with self.assertRaises(AssertionError):
            self.check_path("When? Which venue?", "venue", 1, "venue", [1]*5)
