"""Constructed controls for the post-interrupt CPU work."""
import unittest

import numpy as np
import w39_week42_format as paired
from w39_week42_r44_next import choice_groups, differences, match_call


class NextUnitTests(unittest.TestCase):
    def test_whole_battle_draws(self):
        paired.fixture()
        # Both sides of every battle change in opposite directions. The change
        # in prevalence is exactly zero in every complete battle resample.
        a = [0, 1]*8
        b = [1, 0]*8
        result = paired.compare(a, b, lambda: None)
        self.assertEqual(result["estimates"]["yesChange"]["interval"], [0., 0.])
        self.assertEqual(result["estimates"]["kappa"]["point"], -1.)
        self.assertEqual(result["paired"], [[0, 8], [8, 0]])

    def test_missing_sides(self):
        missing, valid = paired.tabulate([0, 1, -1, -1], [1, -1, 1, -1])
        self.assertEqual(list(missing.values()), [1, 1, 1, 1])
        self.assertEqual(paired.metrics(valid.sum(axis=0)), (0., 0., 1.))
        with self.assertRaises(ValueError):
            paired.tabulate([0], [1])

    def test_distinguish_margin_and_contrast_forms(self):
        notes = ["# two\tm_label\t0.11", "# two\tm_contrast\t0.22", "# three\tm_contrast\t0.33",
                 "# two\tsmallest planted difference met\tfirst\tin log odds\t0.1",
                 "# two\tsmallest planted difference the contrast met\tsecond\tin log odds, the contrast\t0.2",
                 "# three\tsmallest planted difference the contrast met\tnone\tin log odds, the contrast\tnone"]
        self.assertEqual(differences(notes, "two", False), dict(m=.11, s_min=.1))
        self.assertEqual(differences(notes, "two", True), dict(m=.22, s_min=.2))
        self.assertEqual(differences(notes, "three", True), dict(m=.33, s_min=None))
        with self.assertRaises(ValueError):
            differences(notes, "three", False)

    def test_unanimous_wrong_stays_out_of_split_group(self):
        original = np.array(["joy", "anger", "fear", "anger"])
        answers = np.array([["joy"]*5, ["anger"]*4+["fear"], ["joy"]*5, ["fear"]*3+["joy"]*2])
        scope, hit, errors = choice_groups(original, answers)
        self.assertEqual(scope.tolist(), [True, True, False, True])
        self.assertEqual(hit.tolist(), [True, False, False, False])
        self.assertEqual(errors, {"joy": {}, "anger": {"fear": 4, "joy": 2}, "fear": {"joy": 5}})

    def test_matching_keeps_margin_scale_and_retention_separate(self):
        control = dict(passed=True, margin=.25, smallest=.2)
        fit = dict(retained=[.5, .8, .9], hi=[0, 0, -.26], lo=[0, 0, -.44])
        self.assertEqual(match_call(fit, control), "met")
        for override in [dict(retained=[.49, 1, 1]), dict(hi=[0, 0, -.25]),
                         dict(hi=[0, 0, .1], lo=[0, 0, -.05])]:
            self.assertEqual(match_call(fit | override, control), "could not say")
        self.assertEqual(match_call(dict(fit, hi=[0, 0, .1], lo=[0, 0, .01]), control), "missed")


if __name__ == "__main__":
    unittest.main()

