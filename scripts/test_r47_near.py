import unittest

import numpy as np
from r47_near import compare, result, select


class Near(unittest.TestCase):
    def test_group_and_direction(self):
        x = np.array([[1, 0], [1, 0], [-1, 0], [0, 0], [0, 1]], float)
        g = np.array([0, 0, 1, 2, 3])
        self.assertEqual(select(x, g), [(0, 2, -1.0), (1, 2, -1.0), (2, 0, -1.0)])
        k = np.arange(5)
        y = np.array([1, 0, -1, 1, 1])
        self.assertEqual(
            compare(x, y, g, k, k, {2: (2, 2.0)}), [(0, 2, -1.0, 1.0, 0.0)]
        )
        y[2] = 0
        self.assertEqual(
            compare(x, y, g, k, k, {2: (2, 0.0)}), [(0, 2, -1.0, 0.5, 0.5)]
        )

    def test_equal_people(self):
        pairs = np.array([[8, 0, 0, 0, 0, 1, 1, 0]] * 4 + [[8, 1, 0, 0, 0, 1, 0, 1]])
        a = result(pairs, [2, 5, 5], 8)
        self.assertEqual(a["gap"], 0.0)
        self.assertNotIn("interval", a)
        self.assertNotIn("gap", result(pairs, [0, 0, 0], 16))
        q = np.zeros((11, 8))
        q[:, 0] = 16
        q[:, 1] = np.arange(11)
        q[:, 6] = 1
        self.assertEqual(result(q, [11, 11, 11], 16)["interval"], [1.0, 1.0])
