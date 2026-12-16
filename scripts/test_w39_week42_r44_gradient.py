"""Validate the fast clustered bootstrap against literal row replication."""
import unittest

import numpy as np
from w39_week42_r44_gradient import CELLS, intervals, links, partial_links, rank_plan, summarize


class GradientTests(unittest.TestCase):
    def test_observed_decision_requires_both_links(self):
        from w39_week42_r44_corners import decision
        result = dict(own=dict(est=.12, lo=.04, hi=.21), other=dict(est=.01))
        self.assertEqual(decision(result, .02, .1), "met")
        result["other"]["est"] = .02
        self.assertEqual(decision(result, .02, .1), "could not say")
        result["own"] = dict(est=.03, lo=-.02, hi=.08)
        self.assertEqual(decision(result, .02, .1), "missed")

    def test_tied_repeated_rows(self):
        rng = np.random.default_rng(212)
        x = rng.integers(1, 6, (96, 4))
        weights = rng.integers(0, 4, (8, len(x)))
        expected = [partial_links(np.repeat(x, w, axis=0), np.zeros(w.sum())) for w in weights]
        np.testing.assert_allclose(links(rank_plan(x), weights), expected, atol=1e-12)

    def test_paired_writer_interval(self):
        x = np.random.default_rng(8).normal(size=(150, 4))
        people = np.repeat(np.arange(50), 3)
        feelings = np.arange(150) % 3
        result = intervals(x, feelings, people, lambda: None, draws=7)
        draws = np.random.default_rng(0).integers(50, size=(7, 50))
        ix = (draws[:, :, None]*3 + np.arange(3)).reshape(7, -1)
        expected = np.quantile([partial_links(x[u], feelings[u]) for u in ix], [.025, .975], axis=0)
        for j, key in enumerate(("own", "other")):
            np.testing.assert_allclose([result[key]["lo"], result[key]["hi"]], expected[:, j], atol=1e-12)

    def test_all_controls_required(self):
        rows = [dict(cell=str(k), rep=i, own=dict(lo=.02, est=.25 if j > 2 and i < 16 else .05),
                     other=dict(est=.01)) for j, k in enumerate(CELLS) for i in range(20)]
        self.assertEqual(summarize(rows)["smallest"], .2)
        self.assertTrue(summarize(rows)["passed"])
        with self.assertRaises(ValueError):
            summarize(rows[:-1])

