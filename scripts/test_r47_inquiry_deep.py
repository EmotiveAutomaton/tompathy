import unittest

import numpy as np
from r47_inquiry_deep import choose, clue_trials, cue


class TestClues(unittest.TestCase):
    def test_overlap_and_disclosure(self):
        self.assertEqual(cue("Use only 3 tables. Show me."), [1, 1, 1, 1])
        pool = {
            "a": "I live at some street",
            "b": "contact me at home",
            "c": "pick a color",
            "d": "me@example.org",
            "e": "someone else",
        }
        used = {"e"}
        self.assertEqual(choose(pool, used, "x", 3), (["c"], 1))
        self.assertEqual(choose(pool, used, "y", 1), ([], 0))

    def test_opening_groups_and_future_target(self):
        openings = ["price 9" if i % 2 else "table" for i in range(120)]
        groups = [str(i // 2) for i in range(120)]
        y = np.asarray([cue(t) for t in openings])
        rows = clue_trials(openings, groups, y, lambda: None)
        held = [i for i, r in enumerate(rows) if r[0] == 2]
        self.assertTrue(held)
        y[held] = 1 - y[held]
        second = clue_trials(openings, groups, y, lambda: None)
        for i in held:
            self.assertEqual(rows[i][2], second[i][2])
            self.assertEqual(rows[i ^ 1][0], 2)
