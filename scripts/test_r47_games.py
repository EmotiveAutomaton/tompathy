import unittest

import numpy as np
import r47_games as g
from r47_transport import lift, transport


class Tests(unittest.TestCase):
    def test_yoke(self):
        n = np.arange(80)
        size = n % 8
        group = n // 4
        folds = group % 5
        j = g.yoke(size, group, folds, "fixture")
        assert np.all(folds[j] == folds) and np.all(group != group[j])
        for i in n:
            assert abs(size[j[i]] - size[i]) == np.min(
                abs(size[i] - size[(group != group[i]) & (folds == folds[i])])
            )
        with self.assertRaises(ValueError):
            g.yoke(size, folds, folds, "bad")

    def test_pairs(self):
        rng = np.random.default_rng(2)
        k = np.arange(70)
        pairs = [("x", "y")] * 140
        x = rng.normal(size=(140, 2, 38))
        d = rng.normal(size=(140, 2, 5))
        arms, meta = g.models("wiki", pairs, x, d, k, k % 5)
        assert [i.shape[1] for i in arms.values()] == [38, 43, 152, 228, 228]
        np.testing.assert_array_equal(arms["five"][:, :38], arms["solo"])
        np.testing.assert_array_equal(arms["stranger"][:, :38], arms["solo"])
        assert np.all(meta["donor"] // 2 != np.repeat(k, 2))
        y = (k % 2).astype(float)
        p, mask = g.evaluate("wiki", arms, y, k, k % 5, lambda: None)
        assert g.summary("fixture", y, k, p)["groups"] == 70
        assert mask.all()

    def test_transport(self):
        r = np.random.default_rng(6)
        m = r.normal(size=(80, 38))
        x = r.normal(size=(38, 80))
        assert max(transport(m, x, np.arange(38), np.ones(38))) < 1e-12
        m[:, 0] = m[:, 1]
        assert not lift(m)[2][:2].any()
        with self.assertRaises(ValueError):
            transport(m, x, np.arange(38), np.ones(38))

    def test_opening(self):
        h = np.ones((20, 3, 38))
        d = np.ones((20, 3, 5))
        g1 = np.arange(20)
        a, meta = g.models("multi", [("HEY!", "a", "b")] * 20, h, d, g1, g1 % 5)
        assert not meta and len(a) == 3 and np.all(a["opening"][:, -1] == 1)
        assert np.array_equal(a["opening"][:, :38], a["solo"])
