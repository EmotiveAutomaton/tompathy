"""Synthetic controller and endpoint checks. No inference or real source access."""

import json
import unittest

import numpy as np
import r48_select as study


def check():
    pass


class SelectionTest(unittest.TestCase):
    def test_reverse_and_duplicate(self):
        names = list(study.arena.ORDER)
        names = names[2:] + names[:2]
        answers = list(study.arena.ORDER)
        answers[0] = answers[2]
        v = np.ones((7, 5), int)
        v[names.index("plain"), 2] = 0
        data = [
            {"answer": json.dumps(x.tolist()), "reason": "stop"} for x in [v, v[::-1]]
        ]
        both, common, n = study.mirrored(names, answers, data)
        self.assertEqual(n, 0)
        np.testing.assert_array_equal(both[0], both[1])
        self.assertEqual(set(np.flatnonzero(common[:, 2] == 0)), {0, 2})
        self.assertEqual(int(common.sum()), 33)

    def test_bad_rating_or_blank(self):
        row = {"answer": json.dumps([[1] * 5] * 7), "reason": "stop"}
        order = list(study.arena.ORDER)
        texts = order[:-1] + [" "]
        _, a, n = study.mirrored(order, texts, [row, row])
        self.assertEqual(n, 0)
        self.assertTrue((a[-1] == 0).all())
        for bad in (
            {"answer": "[]", "reason": "stop"},
            dict(row, reason="length"),
            {"answer": json.dumps([[True] * 5] * 7), "reason": "stop"},
        ):
            _, a, n = study.mirrored(order, texts, [row, bad])
            self.assertEqual(n, 1)
            self.assertEqual(a.sum(), 0)

    def test_held_geometry_and_route_mask(self):
        rng = np.random.default_rng(107)
        x = rng.normal(size=(75, 384))
        g = rng.normal(size=(75, 38))
        clusters = np.repeat(np.arange(25), 3)
        xd = np.stack([x, x, x], axis=1)
        gd = np.stack([g, g, g], axis=1)
        valid = np.ones((len(g), 3), bool)
        valid[0, :] = False
        valid[1, :2] = False
        selected, fold = study.choose(x, g, xd, gd, valid, clusters, check)
        self.assertEqual(selected[:2].tolist(), [-1, 2])
        self.assertTrue((np.ptp(fold.reshape(25, 3), axis=1) == 0).all())
        tr = fold != 0
        mu, q, center, _ = study.fit_geometry(x[tr], g[tr])
        np.testing.assert_allclose(
            (x[tr] - mu).T.dot(g[tr] - center).T @ q, 0, atol=1e-10
        )
        self.assertEqual(q.shape, (384, 346))

    def test_loss_and_ties(self):
        groups = np.repeat(np.arange(20), 3)
        values = np.zeros((60, 5))
        values[:, 3] = 1
        x = study.compare(values, groups, "made", check)
        self.assertEqual(x["groups"], 20)
        self.assertEqual(x["gain"], [0, 0, 1, 0, 1, 0, 1])
        self.assertEqual(x["p"][0], 1)
        self.assertEqual(x["p"][2], 1 / 2001)
        self.assertNotIn("gain", study.compare(values[:5], groups[:5], "few", check))
