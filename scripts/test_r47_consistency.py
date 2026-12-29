"""Small constructed fixtures, isolated from the registered control seeds."""

import unittest

import numpy as np
import r47_consistency as c


class Profiles(unittest.TestCase):
    def test_prefix_uses_original_float_reduction(self):
        import hashlib

        from r47_rater_deep import totals

        rows = [{"gain": x, "win": x > 0} for x in [1e16, 1.0, -1e16]]
        acc = hashlib.sha256(b"original")
        self.assertEqual(
            totals(rows, acc),
            {"pin": acc.hexdigest(), "gain": sum(x["gain"] for x in rows), "win": 2},
        )

    def test_repeat_units_and_disagreement(self):
        from r47_open import repeated_pairs

        menu = ("p", "a", "b", "c", "d")
        rows = [(g, *menu, v) for g, v in zip("aaabbc", "AAABAC", strict=True)]
        counts = repeated_pairs(rows, lambda: None)
        self.assertEqual(counts["distinct"], 3)
        self.assertEqual(counts["extraRows"], 3)
        self.assertEqual(counts["repeatCells"], 2)
        self.assertEqual(counts["conflicts"], 1)
        self.assertEqual(counts["conflictFree"], 2)
        self.assertEqual(counts, repeated_pairs(reversed(rows), lambda: None))

    def test_scale_and_swaps(self):
        r = np.random.default_rng(2461)
        x = r.normal(size=(240, 5))
        y = np.broadcast_to(np.sign(x[:, 0])[None, :, None], (60, 240, 2)).copy()
        y[:7] = np.sign(x[:, 1, None])
        y[7:14, :, 1] *= -1
        a, groups, personal, _, eb = c.fit(x, y)
        assert (groups[7:14] == -1).all()
        assert len(a) >= 2 and c.select(a) == 2
        assert c.select(eb) != 2
        assert np.all(personal[:7, 1] > 0.75)
        y[:23] *= 10
        np.testing.assert_allclose(c.fit(x, y)[0], a)
        np.testing.assert_allclose(c.fit(-x, -y)[0], a)

    def test_null_support(self):
        x = np.eye(5)
        y = np.ones((19, 5, 2))
        y[:, :, 1] *= -1
        _, ok = c.profiles(x, y)
        assert not ok.any()
        with self.assertRaises(ValueError):
            c.partition(x, 6)

    def test_homogeneous(self):
        x = np.tile([1.0, 0.0, 0.0, 0.0, 0.0], (20, 1))
        a, g = c.partition(x, 3)
        assert len(a) == 1 and not g.any()
        assert c.select(a) == 0
