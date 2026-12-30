"""Fixed made-up opening and paired trap fixtures."""

import unittest

import numpy as np
import r48_resolution as r


class Resolution(unittest.TestCase):
    def setUp(self):
        self.primary = np.zeros((450, 4, len(r.FIELDS)), dtype=np.int8)
        self.slots = np.repeat(list(r.SIZES), list(r.SIZES.values()))
        self.controls = np.isin(self.slots, ["XS", "complete"])

    def summarize(self):
        return r.compare(self.primary, self.slots, lambda: None)

    def test_tie_fails_and_is_reproducible(self):
        result = self.summarize()
        self.assertEqual(result, self.summarize())
        self.assertEqual(result["rawJointP"], 1)
        self.assertFalse(result["clearsBeforeHolm"])

    def test_best_single_rival_and_interruption_gate(self):
        self.primary[:, 3, 0] = 1
        self.primary[:3, 3, 1] = 1
        self.primary[np.flatnonzero(self.controls)[:3], 3, 1] = 1
        result = self.summarize()
        self.assertTrue(result["clearsBeforeHolm"])
        self.assertEqual(result["completeInterruptions"], [0, 0, 0, 3])
        self.assertAlmostEqual(result["gain"][0][0], 1 - 0.05 * 6 / 450)
        self.assertAlmostEqual(result["gain"][0][1], 1)
        self.assertAlmostEqual(result["gain"][0][2], 1 - 0.10 * 6 / 450)
        self.primary[np.flatnonzero(self.controls)[3], 3, 1] = 1
        self.assertFalse(self.summarize()["clearsBeforeHolm"])
        self.primary[:, :, 1] = 0
        self.primary[:, 1, 0] = 1
        self.assertEqual(self.summarize()["rawJointP"], 1)
        self.assertFalse(self.summarize()["clearsBeforeHolm"])

    def test_truncation_kept_in_primary_excluded_pairwise(self):
        self.primary[0, 3, 0] = 1
        self.primary[0, 0, 5] = 1
        self.primary[1, 3, 5] = 1
        result = self.summarize()
        self.assertAlmostEqual(result["gain"][0][0], 1 / 450)
        a, b, c = result["uncensoredPairs"]
        self.assertEqual(a, {"n": 448, "gain": 0.0})
        self.assertEqual(b, c)
        self.assertEqual(b["n"], 449)
        self.assertAlmostEqual(b["gain"], 1 / 449)

    def test_traps_require_shared_first_turn_and_no_fake_denominator(self):
        trap = np.zeros((60, 2, len(r.FIELDS)), dtype=np.int8)
        trap[:, 0, 0] = 1
        trap[:, 0, 5] = 1
        out = r.traps(trap)
        self.assertEqual(out["noRequest"]["gain"], 1.0)
        self.assertIsNone(out["interrupted"]["gain"])
        self.assertIsNone(out["uncensored"]["gain"])
        trap[1, 1, 1] = 1
        with self.assertRaises(AssertionError):
            r.traps(trap)

    def test_quota_and_shape(self):
        self.slots[0] = "missing"
        with self.assertRaises(AssertionError):
            self.summarize()
        with self.assertRaises(AssertionError):
            r.traps(self.primary[:61, :2, :])
