"""Synthetic grouped transfer checks. Do not load real utterances or study outcomes."""

import unittest

import numpy as np
import r48_transfer_b as transfer


def fake(n, seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((2 * n, 384))
    g = rng.standard_normal((2 * n, 38))
    y = (g[:, 0] > 0).astype(float)
    return transfer.panel(x, g, y, np.repeat(np.arange(n), 2))


def noop():
    pass


class Transfer(unittest.TestCase):
    def test_inverse_and_label_blind_inputs(self):
        x, g, y, groups = fake(43, 1)
        ids = np.arange(86).reshape(-1, 2)
        a, b = transfer.differences(x, g, ids)
        u, v = transfer.differences(x, g, ids[:, ::-1])
        np.testing.assert_array_equal(u, -a)
        np.testing.assert_array_equal(v, -b)
        for original, flipped in zip(
            transfer.panel(x, g, y, groups)[:2],
            transfer.panel(x, g, 1 - y, groups)[:2],
            strict=True,
        ):
            np.testing.assert_array_equal(original, flipped)
        with self.assertRaises(AssertionError):
            transfer.panel(x, g, y + 1, groups)

    def test_linking_and_weight(self):
        seq = [("7", "X"), ("7", "Y"), ("9", " x "), ("NA", "P"), ("", "Q")]
        g = transfer.components([transfer.connected(code, text) for code, text in seq])
        np.testing.assert_array_equal(g, [0, 0, 0, 3, 4])
        np.testing.assert_allclose(transfer.weights(g), [1 / 3, 1 / 3, 1 / 3, 1, 1])

    def test_connected_scenarios_do_not_override_group_floor(self):
        links = [transfer.connected(str(i), f"question {i}") for i in range(11)]
        self.assertTrue(transfer.repair_support(links)["eligible"])
        links.append(transfer.connected("3", " question 4 "))
        self.assertEqual(transfer.repair_support(links),
                         dict(rows=12, groups=10, minimum=11, eligible=False))
        with self.assertRaises(AssertionError):
            fake(10, 4)

    def test_adaptation_does_not_round_up(self):
        for n in [133, 170]:
            g = np.repeat(np.arange(n), 2)
            f, budgets, picks = transfer.adaptation(g, "test")
            self.assertEqual(budgets, [0, 32, 64] if n == 133 else [0, 32, 64, 128])
            self.assertEqual(len(set(zip(g, f, strict=True))), n)
            for j, selected in enumerate(picks):
                self.assertTrue(set(selected).isdisjoint(g[f == j]))
                self.assertEqual(len(set(selected)), budgets[-1])

    def test_fit_has_no_held_label_path(self):
        s, t = fake(224, 12), fake(90, 13)
        d = transfer.predict(s, t, "toy", noop)
        mask = d["fold"] == 0
        y = t[2].copy()
        y[mask] = 1 - y[mask]
        altered = transfer.predict(s, (*t[:2], y, t[3]), "toy", noop)
        np.testing.assert_array_equal(d["logits"][:, mask], altered["logits"][:, mask])
        np.testing.assert_array_equal(d["logits"][0], altered["logits"][0])
        self.assertGreater(np.mean((d["logits"][0, :, 0] > 0) == t[2]), 0.78)
        self.assertEqual(d["logits"].shape, (3, 180, 4))
        z = transfer.summarize(d, "toy", noop)
        self.assertEqual(z["unavailable"], [128])
        self.assertEqual(z["groups"], 90)
        self.assertGreater(z["gain"][0][0], 0)
        self.assertEqual(z, transfer.summarize(d, "toy", noop))

    def test_exact_ties_and_group_weight(self):
        groups = np.array([0, 0, 0, 1])
        data = {
            "y": np.array([0, 0, 0, 1]),
            "groups": groups,
            "logits": np.ones((1, 4, 4)),
            "shots": np.array([0]),
        }
        result = transfer.summarize(data, "two", noop)
        self.assertAlmostEqual(result["means"][0][0], np.logaddexp(0, 1) - 0.5)
        self.assertEqual(result["p"], [[1.0] * 4])
        self.assertEqual(result["gain"], [[0.0] * 4])
