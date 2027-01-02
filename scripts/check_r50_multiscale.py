"""Source-free checks for the TP297 W1 clocks, chart assignment and pairing."""

import itertools
import unittest
import tempfile
from pathlib import Path

import numpy as np
import r50_multiscale as m
from r49_studio import ticks


class TestMultiscale(unittest.TestCase):
    def test_projection(self):
        rng = np.random.default_rng(19)
        a = rng.standard_normal((8, 13, 768)).astype("f")
        support = np.array([6, 6, 7, 6, 6, 6, 7, 5])
        raw = np.zeros((4, 26), dtype="f")
        low = ticks(a, support, raw)[0]
        matrix = rng.normal(0, .01, (3072, 20))
        center = rng.normal(0, .01, 3072)
        q = ((low - low.mean(0) - center) @ matrix).astype("f")
        fit = dict(center=center, matrix=matrix)
        short, full, delta = m.projected(a, support, fit, q)
        self.assertLess(delta, 1e-6)
        np.testing.assert_array_equal(q, full)
        expected = short.reshape(4, 2, -1)
        np.testing.assert_allclose(
            [np.average(x, axis=0, weights=w) for x, w in zip(expected, support.reshape(-1,2))],
            q, atol=1e-6,
        )
        with self.assertRaises(ValueError):
            m.projected(a, support, fit, q+1)
        support[0] = 0
        with self.assertRaises(ValueError):
            m.projected(a, support, fit)

    def test_chance_and_reset(self):
        seq = np.array([1, 1, 1, 2, 3])
        expected = np.mean([np.sum(np.diff(v) == 0) for v in itertools.permutations(seq)])
        row = m.edge_counts(seq, 8, 10)
        np.testing.assert_allclose(row, [[5, 4, 2, expected]]*2)
        split = m.edge_counts(np.r_[np.zeros(8, int), 1, 1], 8, 10)
        np.testing.assert_array_equal(split, [[10, 8, 8, 8]]*2)
        x = m.edge_counts(np.zeros(72, int), 64, 13)
        self.assertEqual(tuple(x[:, 1]), (70, 7))

    def test_acoustics(self):
        a = np.zeros((34, 22))
        a[:, 16] = 1
        a[1, 16] = 2
        a[:, 0] = 100
        a[2, 0] = 0
        a[:, 4:7] = [600, 1300, 2100]
        a[1, 5] += 100
        a[:, 8] = .8
        a[:, 10] = .2
        v, level = m.acoustic(a, [(0, 5, 3), (4, 6, 4)])
        self.assertTrue(np.isnan(v[[2, 3, 32], 0]).all())
        self.assertAlmostEqual(v[1, 1], 20*np.log10(2))
        self.assertAlmostEqual(v[1, 2], v[1, 1])
        self.assertAlmostEqual(v[1, 3], 400)
        self.assertAlmostEqual(level, 10*np.log10(37/34))
        np.testing.assert_equal(v[:7, 4], [3, 3, 3, 3, np.nan, 4, np.nan])

    def test_profiles(self):
        p = np.ones((4,10)) * .1
        p[0] = np.r_[.55, np.full(9, .05)]
        p[1] = np.r_[.3, .3, np.full(8, .05)]
        p[2] = np.r_[.2, .2, .25, np.full(7, .05)]
        profile, joint = m.profiles(p, np.ones((4, 5)))
        self.assertEqual(tuple(np.flatnonzero(profile[:, 0])), (0, 10, 55, 56))
        self.assertEqual(joint[0, 1], 2)
        self.assertEqual(tuple(m.summarize_profile(profile, joint)), (10,45,42,0,1,1))

    def test_equal_speaker(self):
        v = m.paired(np.array([-20., -19., -20., -19., -16., -19., 0]),
                     np.array(list("abababa")), np.array([1,1,1,1,2,2,2]),
                     np.array([0,0,1,1,2,2,3]), "a", "b", "fixture")
        self.assertEqual((v["actors"],v["pairs"],v["cells"]), (2,3,4))
        self.assertEqual(v["difference"], 1.)
        self.assertEqual(v["overlap"], .5)

    def test_short_clip_and_persistence(self):
        rng = np.random.default_rng(5)
        params = {f"fixed{k}": rng.normal(size=(k, 20)) for k in m.COUNTS}
        for n in (1, 3, 8, 34, 64):
            counts, _ = m.scores_at_clocks(
                rng.random((2*n,20)), rng.random((n,20)), dict(mu=0,scale=1,**params), 10
            )
            self.assertTrue(np.all(counts[:,1,1] == n//4 - (n+28)//32))
            out = m.estimate(np.stack([counts]*3), rng, [0,0,1])
            self.assertEqual(out["groups"],2)
            if n == 1:
                self.assertIsNone(out["adjacent"][1]["ci"])

    def test_inventory_and_external(self):
        rng = np.random.default_rng(2)
        fit = dict(center=np.zeros(3072), matrix=rng.normal(size=(3072,20)),
                   scale=np.ones(20), mu=np.zeros(20), fixed10=rng.random((10,20)),
                   fixed13=rng.random((13,20)))
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            (out/"plan.json").write_text("{}")
            directory = out / "wave125/test"
            directory.mkdir(parents=True)
            items = []
            for i in range(2):
                p = directory/f"{i:05}.npz"
                frames = (8000 - 400)//320 + 1
                support = np.bincount((200+320*np.arange(frames))//2000)
                np.savez(p, states=rng.random((4,13,768)).astype("f"), samples=8000,
                         acoustic=np.zeros((2,26)), support=support, tail=0, signature="a")
                items.append(("a", m.lane.pin(p), 8000))
            data, _ = m.run_chart(out, out, "test", 0, dict(artifact="pin"), fit, items,
                                  [0,1], {}, lambda: None, lambda *_: None)
            report, _ = m.reduce_panel("tess", [data], items)
            self.assertEqual(report["quarters"], 4)
            for k in m.COUNTS:
                self.assertEqual(report["models"][str(k)]["adjacent"][1]["edges"], 2)
            with self.assertRaises(AssertionError):
                m.reduce_panel("tess", [data, data], items)


if __name__ == "__main__":
    unittest.main()
