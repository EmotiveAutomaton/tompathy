"""Synthetic checks only. No experimental feature bank, votes, GPU or user audio."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import r49_scrub as audit
import r49_studio as data


def noop():
    pass


def fake(n, seed):
    rng = np.random.default_rng(seed)
    high = rng.normal(size=(n, 6))
    form = rng.normal(size=(n, 3)) * 110 + 1500
    low = rng.normal(size=(n, 15))
    low[:, :4] += high[:, :4] * 3
    low[:, 4:7] += (form - 1500) / 30
    return dict(
        low=low,
        high=high,
        form=form,
        dynamic=rng.normal(size=(n, 18)),
        motion=rng.random(n),
        span=np.full(n, 3),
    )


class CheckOffline(unittest.TestCase):
    def test_protocol(self):
        self.assertEqual(
            audit.PROTOCOL, audit.lane.pin(Path("docs/exchange/r49/dec30a/SCRUB.md"))
        )

    def test_pooling_and_tail(self):
        states = np.zeros((5, 13, 768), "f")
        states[:, 2:6] = np.array([1, 4, 5, 9, 99])[:, None, None]
        states[:, 8:12] = np.array([4, 7, 8, 12, 100])[:, None, None]
        lo, hi, f = data.ticks(states, np.array([2, 1, 1, 3, 1]), np.ones((2, 26)))
        self.assertTrue(np.all(lo[0] == 2) and np.all(lo[1] == 8))
        np.testing.assert_allclose(hi - lo, 3)
        self.assertEqual(f.shape, (2, 3))
        with self.assertRaises(AssertionError):
            data.ticks(states, np.zeros(5), np.zeros((2, 26)))

    def test_no_attention_leakage(self):
        self.assertEqual(data.safe_stop(1, 31, 129000), 1)
        self.assertEqual(data.safe_stop(1, 32, 129000), 32)
        self.assertEqual(data.safe_stop(34, 49, 200000), 34)
        self.assertEqual(data.safe_stop(34, 50, 200000), 50)
        self.assertEqual(data.safe_stop(34, 50, 200100), 34)
        self.assertEqual(data.safe_stop(30, 49, 200000), 32)

    def test_motion_is_translation_free(self):
        x = np.arange(15, dtype=float).reshape(5, 3) + 2
        a = data.summarize(x, x, x)
        b = data.summarize(x + 1, x - 2, x + 30)
        np.testing.assert_allclose(a[2], b[2])
        self.assertGreater(a[4], 0)
        self.assertTrue(np.isnan(data.summarize(x, x, x * 0)[4]))

    def test_voice_channel_and_stem(self):
        rows = [
            dict(clipName=s, queryType=q, respEmo=z)
            for s, q, z in [
                ("b", "1", "S"),
                ("a.wav", "1", "D"),
                ("a", "2", "N"),
                ("b", "3", "A"),
            ]
        ]
        y = data.votes(["a", "b"], rows)
        self.assertEqual(y.sum(), 2)
        self.assertEqual(y[0, 1], 1)
        self.assertEqual(y[1, 5], 1)
        with self.assertRaises(KeyError):
            data.votes(["a"], rows)

    def test_train_only_projections(self):
        t = fake(223, 0)
        train = np.arange(223) < 160
        t["form"][0] = np.nan
        _, error = audit.arms(t, train, "sanity", noop, width=12)
        self.assertLess(error, 1e-6)
        old = audit.arms(t, train, "pass2", noop, width=12)[0]
        for k in ("low", "high", "form", "dynamic"):
            t[k][~train] += 10000
        new = audit.arms(t, train, "pass2", noop, width=12)[0]
        for a, b in zip(old, new):
            np.testing.assert_allclose(a[train], b[train], atol=1e-10)
        np.testing.assert_allclose(old[0][train, -3:], old[1][train, -3:])
        self.assertEqual(old[2].shape[1], 12)

    def test_actor_and_carrier_disjointness(self):
        g, c = np.repeat(np.arange(10), 12), np.tile(np.arange(12), 10)
        n = np.zeros((2, len(c)))
        for _, _, tr, te, j in audit.partitions(g, c, "check"):
            self.assertFalse(set(g[tr]) & set(g[te]))
            self.assertEqual(len(set(c[tr])), 6)
            np.testing.assert_equal(np.isin(c[te], c[tr]), j == 0)
            n[j, np.flatnonzero(te)] += 1
        self.assertTrue(np.all(n == 1))

    def test_aggregates_and_cache(self):
        n = 600
        t = dict(
            fake(n, 42),
            person=np.repeat(np.arange(10), 60),
            carrier=np.tile(np.arange(10), 60),
            y=np.tile(np.arange(6), 100),
            votes=np.ones((n, 6), int),
        )
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(audit, "progress", lambda **kw: None),
        ):
            p = Path(tmp)
            a = audit.studio("crema", t, p, "test", noop)
            self.assertEqual(a["same"]["voiceVotes"], 3600)
            self.assertEqual(a["joint"]["groups"], 10)
            self.assertLess(a["maxResidual"], 1e-6)
            with patch.object(
                audit, "category_fit", side_effect=AssertionError("unneeded refit")
            ):
                self.assertEqual(a, audit.studio("crema", t, p, "test", noop))
            with self.assertRaises(ValueError):
                audit.studio("crema", t, p, "other", noop)
            with np.load(p / "crema-forecast.npz", allow_pickle=False) as z:
                result = audit.extension(
                    z["pred"][1], z["y"], z["person"], z["above"], "check"
                )
            self.assertEqual(sum(result[s]["n"] for s in ("atOrBelow", "above")), n)
            external = dict(
                fake(2800, 43),
                y=np.tile(np.arange(7), 400),
                person=np.zeros(2800, int),
                carrier=np.repeat(np.arange(200), 14),
            )
            result = audit.external("crema", t, external, p, "new", noop)
            self.assertEqual(result["transfer"]["groups"], 200)
            self.assertEqual(result["transfer"]["n"], 2400)
            self.assertFalse(a.keys() & result.keys())
            merged = {**a, **result}
            self.assertEqual(
                merged["forecasts"], audit.lane.pin(p / "crema-forecast.npz")
            )
            self.assertEqual(
                merged["transferForecasts"], audit.lane.pin(p / "transfer-crema.npz")
            )
            self.assertNotEqual(merged["forecasts"], merged["transferForecasts"])

    def test_partner_same_rows(self):
        n = 450
        idx = np.arange(0, n, 2)
        table = dict(fake(len(idx), 2), index=idx)
        match = dict(
            groups=np.repeat(np.arange(15), 30),
            y=np.arange(n) % 3 == 0,
            x=np.random.default_rng(1).normal(size=(n, 4)),
            keys=np.arange(n),
        )
        match["folds"] = match["groups"] % 5
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(audit, "progress", lambda **kw: None),
        ):
            r = audit.partner(table, match, Path(tmp), "test", noop)
            self.assertEqual(r["used"], 225)
            self.assertEqual(r["excluded"], 225)
            self.assertEqual(len(r["gainOverWordCounts"]["gain"]), 4)
            self.assertEqual(r["gainOverRaw"]["groups"], 15)


if __name__ == "__main__":
    unittest.main()
