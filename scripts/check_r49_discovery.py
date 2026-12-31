"""Constructed mechanical checks. Never consume either 200-panel bank or human recordings."""

import unittest
from unittest.mock import patch

import numpy as np
from scipy.special import softmax

import r49_discovery as discovery
import r49_rays as rays
import r49_support as support


def noop():
    pass


class TestLearnedGate(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(7283)

    def test_grid_are_distinct_and_finite(self):
        self.assertEqual(len(set(rays.METHODS)), 24)
        self.assertEqual(rays.SIZES, (6, 8, 10, 12, 16))
        train = self.rng.normal(size=(104, 18))
        kernels = []
        for method in rays.METHODS:
            with self.subTest(method=method):
                cent = rays.dictionary(train, 8, method, self.rng)
                self.assertEqual(cent.shape, (8, 18))
                self.assertTrue(np.isfinite(cent).all())
                # Compare up to any permutation of the vertices.
                directions = rays.unit(cent)
                kernels.append(
                    tuple(np.sort(np.round((directions @ directions.T).ravel(), 7)))
                )
        self.assertEqual(len(set(kernels)), 24)

    def test_tune_sees_all_candidates(self):
        train = self.rng.normal(size=(192, 19))
        tune = self.rng.normal(size=(208, 19))
        m, grid = rays.select(
            train, np.ones(len(train), bool), np.arange(len(train)), tune, "toy", noop
        )
        self.assertEqual(len(grid), 120)
        self.assertEqual(len(set((a, b) for a, b, _, _ in grid)), 120)
        self.assertIn(m.estimator, rays.METHODS)
        self.assertEqual(
            len(m.directions),
            max([r for r in grid if r[2] is not None], key=lambda a: a[2])[1],
        )
        np.testing.assert_allclose(m.mean, train.mean(0))
        np.testing.assert_allclose(m.encode(tune).sum(1), 1.0)
        self.assertTrue(np.all(m.encode(tune) > 0))

    def test_no_peaks_or_bad_rank(self):
        x = self.rng.normal(size=(200, 17))
        for panel, mask in ((x, np.zeros(200, bool)), (x * 0, np.ones(200, bool))):
            with self.assertRaises(ValueError):
                rays.select(panel, mask, np.arange(200), x, "toy", noop)
        with self.assertRaises(ValueError):
            discovery.compare(np.zeros((80, 8)), x[:80, :8], np.arange(80), "bad")

    def test_cycle_and_affine_weights(self):
        x = self.rng.normal(size=(75, 12))
        a = rays.simplex(x)
        self.assertTrue((a >= 0).all())
        np.testing.assert_allclose(a.sum(1), 1.0, rtol=1e-13)
        np.testing.assert_allclose(rays.unlift(rays.lift(x)), x)
        ids = rays.cycle(a, np.eye(12))
        np.testing.assert_array_equal(np.sort(ids), np.arange(12))

    def test_cluster_summary_and_both_rivals(self):
        x = self.rng.normal(size=(51, 10))
        g = np.arange(51) % 7
        stats = discovery.clustered(softmax(x, axis=1), g, self.rng)
        self.assertEqual(stats.shape, (2001, 3))
        np.testing.assert_allclose(
            stats[0], support.statistics(softmax(x, axis=1)[None])[0]
        )
        train = self.rng.normal(size=(242, 10))
        fitted = discovery.compare(train, x, g, "mock")
        self.assertEqual(fitted["unselected"], len(x))
        self.assertEqual(fitted["rivals"]["full"]["rank"], 9)
        self.assertEqual(fitted["rivals"]["smooth4"]["rank"], 4)
        # Contrasting test frames do not change which reference clouds were drawn.
        altered = discovery.compare(train, x * 2, g, "mock")
        for key in ("full", "smooth4"):
            clouds = fitted["rivals"][key]["clouds"]
            self.assertEqual(np.shape(clouds), (25, 3))
            self.assertEqual(clouds, altered["rivals"][key]["clouds"])

    def test_no_test_feature_in_fit(self):
        xt = self.rng.normal(size=(3, 90, 17))
        groups = [np.arange(90) % 6 + 10 * f for f in range(3)]
        groups_and_carriers = [
            (xt[i], items, items + 50) for i, items in enumerate(groups)
        ]
        a, b, c = groups_and_carriers
        model = rays.Model(np.zeros(17), np.ones(17), np.eye(17)[:8], "fixture")

        def run(tune, test):
            return discovery.fit_and_evaluate(
                a, np.ones(90, bool), np.arange(90), tune, test, "fixture", noop
            )

        with patch.object(rays, "select", return_value=(model, [])) as picker:
            _, answer = run(b, c)
            self.assertEqual(answer["unselected"], 90)
            self.assertIs(picker.call_args.args[0], a[0])
            self.assertIs(picker.call_args.args[3], b[0])
            self.assertFalse(any(item is c[0] for item in picker.call_args.args))
            for bad in ((c[0], a[1], c[2]), (c[0], c[1], b[2]), (c[0], c[1], None)):
                with self.assertRaises(ValueError):
                    run(b, bad)
            self.assertEqual(picker.call_count, 1)

    def test_protocol_and_dispatch_guard(self):
        from pathlib import Path

        self.assertEqual(
            discovery.PROTOCOL,
            discovery.lane.pin(Path("docs/exchange/r49/dec30a/DISCOVERY.md")),
        )
        with self.assertRaises(RuntimeError):
            discovery.calibrate(Path("."), noop)

    def test_edges(self):
        self.assertTrue(discovery.decision(10, 185, 200))
        self.assertFalse(discovery.decision(11, 200, 200))
        self.assertFalse(discovery.decision(0, 184, 200))
        with self.assertRaises(ValueError):
            discovery.decision(0, 198, 199)


if __name__ == "__main__":
    unittest.main()
