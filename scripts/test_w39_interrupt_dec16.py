"""Small constructed controls for amendment II. No research inputs."""
import json
import unittest

import numpy as np
from day_reply_pairs import prepare
from w39_week42_interrupt import casino_counts, paired
from w39_week42_interrupt_talk import counts
from w39_week42_r44_pairs import binary_label_bounds


class InterruptTests(unittest.TestCase):
    def test_overlap(self):
        nop = float("nan")
        result = paired([1, 1, 1, 2, 2, 3, 3, 4, 4], ["anger", "fear", "sadness"] + ["fear", "anger"]*3,
                        [1, 5, 3, 4, nop, 1, 5, 2, 3], [2, 2, 4, 1, 1, 2, nop, 2, 2],
                        [True]*8 + [False])
        self.assertEqual(result["respondents"], 1)
        self.assertEqual(result["byPair"]["anger-fear"], {"pairs": 1, "tiedINTS": 1})
        self.assertEqual(result["byPair"]["sadness-fear"], {"pairs": 1, "tiedINTS": 0})

    def test_original_answer_definition(self):
        rng = np.random.default_rng(42)
        n = 300
        p = np.array([rng.integers(-1, i) for i in range(n)])
        who, group = rng.integers(0, 4, n), rng.integers(0, 2, n)
        blank, a, covered, tagged = rng.random((4, n)) < .3
        held = group == 1
        design, census = prepare(p, who, group, blank, held)
        child, before, answered = design["answers"]
        result = counts(p, who, group, blank, held, a, covered, tagged)
        self.assertEqual(result["edges"], census["heldEligibleEdges"])
        self.assertEqual(result["answers"], answered.sum())
        self.assertEqual(result["appraisals"], covered[child].sum())
        self.assertEqual(result["tags"], tagged[child].sum())
        for i in range(2):
            for j in range(2):
                self.assertEqual(result["senderByAddressee"][i][j],
                                 int(((a[child] == i) & (a[before] == j)).sum()))

    def test_roles_and_repeat_turns(self):
        roles = {f"mturk_agent_{i}": {"outcomes": {"points_scored": i, "satisfaction": "Undecided",
                                                  "opponent_likeness": "Undecided"}} for i in (1, 2)}
        rows = [{"participant_info": roles, "chat_logs": [{"text": "x", "task_data": {}}]*2 +
                 [{"text": code, "task_data": {"a": 1}}], "annotations": [["x", "a,b"], ["x", "b"]]}
                for code in ("Accept-Deal", "Walk-Away", "Submit-Deal")]
        rows[2].pop("annotations")
        x = casino_counts(json.dumps(rows), lambda: None)
        self.assertEqual([x[k] for k in ("deals", "walkAway", "unclassified")], [1, 1, 1])
        self.assertEqual(x["labelledTurns"], 4)
        self.assertEqual(x["labels"], ["a", "b"])
        self.assertEqual(x["ordinaryQuartiles"], [2, 2, 2])
        self.assertEqual([z["share"] for z in x["levels"]["points_scored"]], [.5, .5])

    def test_exact_binary_form(self):
        lines = ["# two\tm_label\t0.3", "# three\tm_label\t0.7", "# two\tm_contrast\t0.8",
                 "# two\tsmallest planted difference met at the margin in at least four worlds of five"
                 "\tDIFF_0.2\tin log odds\t0.200000"]
        self.assertEqual(binary_label_bounds(lines), (.3, .2))
        with self.assertRaises(ValueError):
            binary_label_bounds(lines[:-1])


if __name__ == "__main__":
    unittest.main()

