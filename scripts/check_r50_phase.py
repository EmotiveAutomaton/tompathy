"""Small constructed fixtures only, with no new predictions."""

import unittest

import numpy as np
from r50_phase import coverage, matched, measure


class PhaseTests(unittest.TestCase):
    def test_ties(self):
        p = np.array([[.4, .4, .2], [.5, .25, .25], [.6, .3, .1]])
        t = np.array([[.3, .4, .3], [.4, .6, 0], [.1, .7, .2]])
        np.testing.assert_allclose(
            coverage(p, t), [[.65, .35, .025], [.6, .3, 0.], [.9, .7, .25]], atol=1e-12
        )
        with self.assertRaises(ValueError):
            coverage(2*p, t)

    def test_opportunity_and_group(self):
        values = np.array([.9,.3,.5,.4,.1,.2,.3,.3,.7,.5])
        group = np.repeat([0, 1], 5)
        ticks = np.array([2,2,2,3,3,1,2,2,1,3])
        pairs = matched(values, group, ticks)
        self.assertEqual(set(map(tuple, pairs)), {(0,1), (3,4)})
        with self.assertRaises(ValueError):
            matched(values*0, group, ticks)

    def test_no_mechanical_gain(self):
        rate = np.tile([.1, .2, .7, .8], 3)
        g = np.repeat(np.arange(3), 4)
        p = np.tile([.5,.4,.1], (12,1))
        t = np.tile([.6,.2,.2], (12,1))
        pair, stats, table = measure(rate, rate, p, t, rate*0, g, g*0+2, "test")
        self.assertEqual((len(pair), table["groups"], table["excluded"]), (6, 3, 0))
        np.testing.assert_allclose(stats[:, -1], 0, atol=1e-12)
        np.testing.assert_allclose(table["ci"][0][:2], [.6,.6])
        self.assertEqual(table["ci"][0][-1], 0)


if __name__ == "__main__":
    unittest.main()
