"""The successor consumes signed inputs only after the history lease is released."""

import copy
import unittest

import r48_queue as queue


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.plan = {
            "step": "post-history",
            "block": "dec29a-b08",
            "lane": "cpu",
            "units": queue.ORDER.copy(),
            "arenas": {
                f"score-{job}": {
                    "previousBlock": previous,
                    "previousGPU": str(job),
                    "previousNative": {"pid": job},
                    "description": f"test-{job}",
                }
                for job, previous in ((107, "dec29a-g02"), (108, "dec29a-g03"))
            },
        }

    def test_queue_binds_historical_gpu_once_per_pair(self):
        original = copy.deepcopy(self.plan)
        resolved = [queue.resolve(self.plan, u) for u in self.plan["units"]]
        self.assertEqual(
            [x["step"] for x in resolved],
            ["room-supplements"] * 2
            + ["score-107"] * 2
            + ["score-108"] * 2
            + ["transfer-b"],
        )
        self.assertEqual(
            [x.get("previousGPU") for x in resolved],
            [None, None, "107", "107", "108", "108", None],
        )
        for unit, plan in zip(queue.ORDER, resolved, strict=True):
            self.assertIn(unit, plan["units"])
            self.assertEqual(plan["block"], original["block"])
        self.assertEqual(original, self.plan)

    def test_queue_rejects_wrong_lanes_incomplete_and_mutated_queues(self):
        for edit in [
            {"lane": "gpu"},
            {"component": "pre-score-audit"},
            {"units": queue.ORDER[:-1]},
            {"units": queue.ORDER[::-1]},
            {"units": [*queue.ORDER, queue.ORDER[-1]]},
        ]:
            with self.assertRaises(ValueError):
                queue.resolve({**self.plan, **edit}, queue.ORDER[0])
        self.plan["arenas"]["score-108"]["previousBlock"] = "dec29a-g02"
        with self.assertRaises(ValueError):
            queue.resolve(self.plan, "TP282-arena-gpu")
