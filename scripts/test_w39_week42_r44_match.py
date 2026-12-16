import unittest

import numpy as np
from w39_week42_r44_builds import balance
from w39_week42_r44_match import GROUP, WRITERS, SIZES, synthetic, rematch, panel, likeness


class MatchedProfiles(unittest.TestCase):
    def test_redo_match_matches_expanded_writer_draw_with_ties(self):
        rng = np.random.default_rng(5)
        u, v = rng.integers(0, 46, (2, 1400))
        group = np.arange(len(u)) % 3
        person = np.arange(len(u)) // 4
        weight = rng.integers(0, 4, 350)[person]
        ix = np.repeat(np.arange(len(u)), weight)
        direct, _, shares = balance(u[ix], v[ix], group[ix])
        got, retained = rematch(u, v, (np.argsort(u), np.argsort(v)), group, weight)
        np.testing.assert_allclose(got, np.bincount(ix, weights=direct, minlength=len(u)))
        np.testing.assert_allclose(retained, shares)

    def test_profile_matches_equal_word_original(self):
        rng = np.random.default_rng(18)
        x = rng.normal(size=(96, 19))
        m = x.reshape(32, 3, 19).mean(axis=1)
        profiles = (m - m.mean(axis=0))/x.std(axis=0)
        vectors = np.stack([profiles[:7][GROUP == i].mean(0) for i in range(3)])
        want = np.corrcoef(vectors)[0, 1:]
        got = likeness(np.column_stack((np.full(32, 3), m*3)), (x*x).sum(0))
        np.testing.assert_allclose(got, [*want, want[0]-want[1]], atol=1e-12)

    def test_shape_and_retention(self):
        data = synthetic(0, 8801)
        x, labels, persons, *_ = data
        self.assertEqual(x.shape, (24850, 19))
        self.assertEqual(len(set(persons)), 810)
        for i, n in enumerate(SIZES):
            self.assertEqual(sum(labels == i), n)
            self.assertEqual(len(set(persons[labels == i])), WRITERS[i])
        row = panel(*data, lambda: None, draws=5)
        self.assertTrue(all(0 <= v <= 1 for v in row["retained"]))

