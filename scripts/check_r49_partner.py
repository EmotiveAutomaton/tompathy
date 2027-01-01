"""Constructed controls only. No real recordings or participant metadata."""

import json
import unittest
from pathlib import Path

import numpy as np
from r49_clock import align_text, check_match, check_swap
from r49_partner import (
    CLOCK,
    MARGIN,
    cues,
    draw,
    score,
    spans,
    split,
    strangers,
    verify_clock,
)
from r49_stage import pin
from r49_waveproof import check_filing, check_shapes


class Controls(unittest.TestCase):
    def test_verified_bank_must_match_filed_extraction(self):
        panels = {"demo": {"ticks": 7, "rows": 2}}
        result = dict(panels=panels, weights="W", operator="O")
        proof = dict(inputs=2, chain="bank", receipt="local")
        aggregate = dict(
            recordings=2, expectedChain="bank", panels=panels, ticks=7, model="W", operator="O"
        )
        sheet = dict(unit="TP287-extract", sourceReceiptPin="local", aggregate=aggregate)
        check_filing(sheet, result, proof)
        for field in aggregate:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_filing(dict(sheet, aggregate={**aggregate, field: None}), result, proof)
        for field in ("unit", "sourceReceiptPin"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_filing({**sheet, field: "other"}, result, proof)

    def test_receipt_rejects_changed_group_or_sample_clock(self):
        g = np.arange(27)
        counts = {"used": len(g)}
        matched = {
            "groups": g,
            "folds": split(g),
            "keys": np.column_stack((g, g * 0, g * 0, g * 0 + 1)),
            "endSample": np.full(len(g), 8000),
            "seconds": np.full(len(g), 0.5),
            "counts": np.array(json.dumps(counts)),
        }
        row = {
            "counts": counts,
            "marginSamples": MARGIN,
            "shortened": len(g),
            "clock": CLOCK,
        }
        self.assertEqual(len(check_match(matched, row)[0]), 27)
        for field, value in (
            ("endSample", np.full(len(g), 4000)),
            ("groups", np.roll(g, 1)),
            ("seconds", np.full(len(g), np.nan)),
            ("keys", np.tile(matched["keys"][0], (len(g), 1))),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_match({**matched, field: value}, row)
        with self.assertRaises(ValueError):
            check_match(matched, {**row, "shortened": 0})

    def test_offline_transcript_join_preserves_forecast_cutoff(self):
        keys = np.array([[2, 8, 1, 3], [2, 11, 4, 7], [5, 5, 0, 1]])
        end = np.array([16000, 28100, 4016])
        words = np.array([[5, 5, 0, 1], [2, 11, 4, 7], [2, 8, 1, 4], [7, 8, 0, 1]])
        np.testing.assert_array_equal(align_text(keys, end, words), [2, 1, 0])
        for wrong in (words[1:], np.vstack([words, words[:1]]), words + [0, 0, 0, 1]):
            with self.assertRaises(ValueError):
                align_text(keys, end, wrong)

    def test_swap_replay_rejects_moved_donors_and_altered_vote(self):
        rng = np.random.default_rng(4469)
        group = np.repeat(np.arange(27), 6)
        fold = split(group)
        seconds = rng.random(len(group)) + .3
        y = rng.integers(0, 2, size=len(group))
        x = rng.normal(size=(len(y), 5))
        v = rng.normal(size=(len(y), 4))

        def check():
            pass

        baseline = score(x, y, group, fold, check)
        row = draw(3, x, v, y, group, fold, seconds, baseline, check)
        row.update(index=np.array(3), link=np.array("fixture"))

        def verify(data):
            return check_swap(data, 3, "fixture", group, fold, seconds)

        self.assertEqual(verify(row), (row["lower"], row["mismatch"]))
        for field, changed in (
            ("index", np.array(2)),
            ("donor", np.roll(row["donor"], 1)),
            ("gain", -row["gain"]),
            ("lower", row["lower"] + 0.01),
            ("mismatch", row["mismatch"] + 1),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify({**row, field: changed})

    def test_original_rate_suffix_cannot_change_voice(self):
        from scipy.signal import resample_poly
        from tompathy_engine.serve.r45_voice import NAMES, acoustics

        self.assertEqual(pin(Path("docs/exchange/r49/dec30a/CLOCK.md")), CLOCK)
        self.assertEqual(MARGIN, 16)
        pulse = np.zeros(96000, dtype=np.float32)
        pulse[48001] = 1.0
        changed = resample_poly(pulse, 1, 3)
        self.assertTrue(np.any(changed[:16000] != 0))
        self.assertFalse(np.any(changed[: 16000 - MARGIN] != 0))
        frame = json.dumps({"start": 0, "end": 1, "transcript": "fixture"})

        def measure(signal):
            a = np.array(
                [
                    list(acoustics(x.astype(float), 16000, [], 0.0).values())
                    for x in signal.reshape(-1, 4000)
                ]
            )
            self.assertEqual(a.shape, (8, len(NAMES)))
            row = next(spans(frame, [(1.0, 1.2)], a))[1]
            return a[3, NAMES.index("peak")], row

        old, a = measure(np.zeros_like(changed))
        future, b = measure(changed)
        self.assertNotEqual(old, future)
        self.assertEqual(a[2], 3)
        np.testing.assert_array_equal(a[-2], b[-2])

    def test_edge_censoring_does_not_change_label_or_denominator(self):
        def span(start, end):
            line = json.dumps({"start": start, "end": end, "transcript": "fixture"})
            return next(spans(line, [(1.51, 2.0)], np.ones((6, 26))))

        self.assertEqual(span(0.0, 0.25)[0], "filterEdge")
        self.assertEqual(span(0.0, 0.249)[0], "short")
        self.assertEqual(span(0.0, 0.25099)[0], "filterEdge")
        self.assertEqual(span(0.0, 0.251)[0], "used")
        a, b = (span(0.0, t)[1] for t in (0.5, 0.75))
        self.assertEqual((a[-1], b[-1]), (0, 1))
        self.assertEqual((a[3], b[3]), (0.5, 0.75))
        keys = np.array([[0, item[0], item[1], item[2]] for item in (a, b)])
        end = np.array([a[4], b[4]])
        self.assertEqual(verify_clock(keys, end), 2)
        keys[0, -1] += 1
        with self.assertRaisesRegex(ValueError, "forecast boundary"):
            verify_clock(keys, end)

    def test_bank(self):
        n = 128331
        s = np.zeros(65, dtype="i2")
        s[:64] = np.diff(
            np.r_[
                0,
                np.bincount(
                    (np.arange(399) * 320 + 200) // 2000, minlength=64
                ).cumsum(),
            ]
        )
        record = {
            "signature": np.array("sig"),
            "samples": np.array(n),
            "tail": np.array(331),
            "support": s,
            "states": np.zeros((65, 13, 768)),
            "acoustic": np.zeros((32, 26)),
        }
        self.assertEqual(check_shapes(record, n, "sig"), 32)
        s[0] -= 1
        s[1] += 1
        with self.assertRaises(AssertionError):
            check_shapes(record, n, "sig")
        s[0] += 1
        s[1] -= 1
        s[-1] = 1
        with self.assertRaises(AssertionError):
            check_shapes(record, n, "sig")

    def test_timing(self):
        raw = b"\n".join(
            json.dumps({"start": 0.03, "end": end, "transcript": "okay"}).encode()
            for end in (0.18, 0.51, 1.02, 1.6, 4.8)
        )
        levels = np.repeat(np.arange(24.0)[:, None], 26, axis=1)
        other = [(1.0, 1.2), (3.0, 4.0)]
        got = list(spans(raw, other, levels))
        self.assertEqual(
            [a for a, _ in got], ["short", "used", "overlap", "used", "censored"]
        )
        self.assertEqual(got[1][1][1:3], (1, 2))
        self.assertEqual(got[1][1][-1], 1)
        self.assertEqual(got[3][1][-1], 0)
        levels[2:] += 500
        changed = list(spans(raw, other, levels))
        np.testing.assert_array_equal(got[1][1][-2], changed[1][1][-2])

    def test_yokes(self):
        rng = np.random.default_rng(49)
        groups = np.repeat(np.arange(27), np.arange(1, 28))
        folds = split(groups)
        seconds = rng.integers(1, 5, len(groups))
        for i in range(20):
            donor = strangers(groups, folds, seconds, rng)
            self.assertTrue(np.all(groups[donor] != groups))
            np.testing.assert_array_equal(folds[donor], folds)
            self.assertEqual(len(set(zip(groups, groups[donor]))), 27)
        with self.assertRaises(ValueError):
            split(np.arange(9))

    def test_reproducibility(self):
        rng = np.random.default_rng(2)
        groups = np.repeat(np.arange(27), 12)
        folds = split(groups)
        seconds = rng.random(len(groups))
        x = np.stack([cues(d, "word?") for d in seconds])
        y = rng.integers(0, 2, size=len(groups))
        v = rng.standard_normal((len(groups), 44))

        def check():
            pass

        baseline = score(x, y, groups, folds, check)
        args = (1, x, v, y, groups, folds, seconds, baseline, check)
        a, b = draw(*args), draw(*args)
        for key in a:
            np.testing.assert_array_equal(a[key], b[key])
        self.assertTrue(np.isfinite(a["gain"]).all())
        self.assertEqual(a["gain"].shape, (27,))
        alt = y.copy()
        alt[folds == 0] = 1 - alt[folds == 0]
        scores = score(x, alt, groups, folds, check)
        np.testing.assert_allclose(
            np.exp(baseline[folds == 0]) + np.exp(scores[folds == 0]), 1.0, rtol=1e-12
        )


if __name__ == "__main__":
    unittest.main()
