"""Fail-closed fixture checks for the independent B1 audit. No model loads."""
import copy
import unittest

import check_r49_replay as replay


def trial():
    # A known first maximum followed by equal tuning scores.
    rival = dict(clouds=[[0.0, 0.0, 0.0] for _ in range(25)],
                 q95=[0.0] * 3, gain=[1.0, 1.0, 1.0], conditional95=[[0.01] * 3, [1.5] * 3], win=True)
    return dict(groups=12, unselected=576, bootstrap=2000, method="0", k=6,
                grid=[[str(m), k, 0.1, "fit"] for k in (6, 8, 10, 12, 16) for m in range(24)],
                observed=[1.0] * 3, rivals={"full": rival, "smooth4": copy.deepcopy(rival)}, call=True)


class ReplayTests(unittest.TestCase):
    def test_strict_tolerance(self):
        replay.compare([0.0], [1e-13])
        for x, y in [(0.0, 1e-12), (0, False), (1.0, float("nan")), ([1, 2], [2, 1])]:
            with self.assertRaises(ValueError):
                replay.compare(x, y)

    def test_ties_use_first(self):
        data = trial()
        self.assertFalse(replay.check_search(data, []))
        data["method"] = "1"
        with self.assertRaisesRegex(ValueError, "selected direction"):
            replay.check_search(data, [])

    def test_separate_bounds(self):
        data = trial()
        rival = data["rivals"]["smooth4"]
        rival["conditional95"][0][1] = 0.0
        with self.assertRaisesRegex(ValueError, "rival outcome"):
            replay.check_search(data, [])
        data["call"] = rival["win"] = False
        self.assertEqual(replay.check_search(data, []), {"smooth4-adjacency"})

    def test_altered_reference(self):
        data = trial()
        data["rivals"]["full"]["clouds"][-3:] = [[1.0] * 3 for _ in range(3)]
        with self.assertRaisesRegex(ValueError, "reference quantile"):
            replay.check_search(data, [])

    def test_independent_arms(self):
        tree = {"TP291-limb-" + k: dict(lane=lane, arms=dict.fromkeys(names, "hold"))
                for k, (lane, names) in replay.BRANCHES.items()}
        last = tree["TP291-limb-B1"]["arms"]
        with self.assertRaises(ValueError):
            replay.audit_tree(tree)
        last["replay"] = "sealed-results"
        replay.audit_tree(tree)
        last["bootstrap"] = "studentized-5000"
        with self.assertRaises(ValueError):
            replay.audit_tree(tree)
