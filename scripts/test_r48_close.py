import math
import unittest

from r48_close import combine, holm, score


class Closing(unittest.TestCase):
    def test_signed_units(self):
        self.assertAlmostEqual(score(.2, -.192, .592), 1.)
        self.assertIsNone(score(.2, .2, .2))
        self.assertIsNone(combine([1.], [None]))
        self.assertAlmostEqual(combine([1., 1., 1.], [1.]), math.sqrt(2))
        self.assertEqual(combine([1., -1.], [0.]), 0.)

    def test_family_preserves_holds_ties_and_monotonicity(self):
        raw = dict(TP281=.008, TP282=.009, TP283=1, TP284=1, TP285=1)
        self.assertEqual(holm(raw), dict(TP281=.04, TP282=.04, TP283=1, TP284=1, TP285=1))
        raw["TP282"] = raw["TP281"]
        self.assertEqual(holm(raw)["TP282"], .04)
        del raw["TP283"]
        with self.assertRaises(ValueError):
            holm(raw)
