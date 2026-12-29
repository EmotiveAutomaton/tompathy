import unittest

import numpy as np
import r47_crossed as c
import r47_preference as model


def fixture():
    rng = np.random.default_rng(4711)
    menus = [(i + 1000, (100 + 3 * i, 101 + 3 * i, 102 + 3 * i)) for i in range(40)]
    matrix = rng.normal(size=(40, 3, 38))
    answers = [
        (r, i, np.eye(3)[(r + i) % 3], None) for i in range(40) for r in range(25)
    ]
    return c.prepare("fixture", (matrix, menus, np.arange(40), answers, {}))


def check():
    pass


class Crossed(unittest.TestCase):
    def test_repeated_text(self):
        _g, folds, mask = c.split(
            "fixture",
            [(0, (3, 4)), (1, (4, 5)), (0, (7, 8)), (99, (21, 31))],
            [1, 2, 3, 4],
        )
        self.assertFalse(mask[0, folds[1]])
        self.assertFalse(mask[0, folds[2]])
        self.assertFalse(mask[3, folds[3]])

    def test_no_induced_triangles(self):
        d = fixture()
        d["keys"][:3] = [(3, (1, 2)), (3, (2, 0)), (3, (0, 1))]
        d["y"][:3] = [[1, 0, 0]] * 3
        self.assertEqual(model.evidence(d, [0, 1, 2]), (0, 1, 0))
        d["y"][2] = [0, 1, 0]
        self.assertEqual(model.evidence(d, [0, 1, 2]), (0, 1, 1))
        self.assertEqual(model.evidence(d, [4]), (0, 0, 0))

    def test_blind(self):
        d = fixture()
        a = model.predict(d, 0, 1, c.GROUPS, c.SHOTS, check)
        d["y"][d["mf"] == 1] = [1, 0, 0]
        b = model.predict(d, 0, 1, c.GROUPS, c.SHOTS, check)
        np.testing.assert_array_equal(a["logits"], b["logits"])
        np.testing.assert_array_equal(a["logits"][:, :, 0], a["logits"][:, :, 3])

    def test_unequal_options(self):
        x = np.ones((3, 4, 2))
        x[:, 1] = [-1, 0]
        y = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0.5, 0.5, 0]])
        v = np.arange(4) < np.array([2, 2, 3])[:, None]
        beta = model.fit(x, y, v, 0.0, 4.0)
        x[~v] = 100.0
        np.testing.assert_allclose(beta, model.fit(x, y, v, 0.0, 4.0))
        self.assertTrue(np.all(np.isfinite(beta)))

    def test_fold_cache(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        d = fixture()
        with TemporaryDirectory() as folder:
            result = c.execute(Path(folder), d, check, "fingerprint")
            self.assertEqual(len(result["forecasts"]), 25)
            with patch("r47_preference.predict", side_effect=RuntimeError):
                reloaded = c.execute(Path(folder), d, check, "fingerprint")
                self.assertEqual(reloaded, result)
                with self.assertRaises(AssertionError):
                    c.execute(Path(folder), d, check, "different")
