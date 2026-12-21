"""Check the TP211 stimuli and numerical controls without a reader or any study rows."""

import unittest
from pathlib import Path

import numpy as np
import w39_week42_tp211 as op

STIMULI = (
    Path(__file__).resolve().parents[1]
    / "docs/exchange/r42/block-216/TP211-passages.tsv"
)


class StageOneTests(unittest.TestCase):
    def test_whole_scenes(self):
        text = STIMULI.read_text("utf8")
        cut = op.check_passages(text)
        self.assertEqual(cut["passages"], 660)
        self.assertEqual((len(cut["fit"]), len(cut["held"])), (40, 20))
        self.assertFalse(set(cut["fit"]) & set(cut["held"]))
        names = cut["fit"] + cut["held"]
        self.assertEqual(op.split_scenes(names[::-1]), names)
        lines = text.splitlines()
        with self.assertRaises(ValueError):
            op.check_passages("\n".join([*lines[:-1], lines[1]]))
        with self.assertRaises(ValueError):
            op.check_passages("\n".join(lines[:-1]))

    def test_projection_removes_other_centers_and_both_axes(self):
        x = np.random.default_rng(12).normal(size=(40, 11, 24))
        c, corners = op.unit_directions(x)
        m = x.mean(0)
        np.testing.assert_allclose(c, m[:6] - m[6])
        for i, corner in enumerate(corners):
            others = np.delete(c, i, axis=0)
            span = np.vstack([others, m[7] - m[8], m[9] - m[10]])
            np.testing.assert_allclose(span @ corner, 0.0, atol=1e-12)
            self.assertGreater(c[i] @ corner, 0)
        with self.assertRaises(ValueError):
            op.unit_directions(np.zeros_like(x))

    def test_held_labels_do_not_define_directions(self):
        x = np.tile(np.eye(11), (60, 1, 1))
        # Reverse only the held target. A two-label swap would make the
        # other four comparisons ties up to least-squares roundoff.
        x[40:, 0] *= -1
        table = op.layer_check(x[:40], x[40:], 211)
        for kind in ("center", "corner"):
            self.assertEqual(table["RAGE"][kind]["auc"], 0)
            self.assertEqual(table["SEEKING"][kind]["auc"], 1)
            self.assertEqual(table["SHAME"][kind]["randomCount"], 200)

    def test_signed_projection_and_degeneracies(self):
        v = np.array([0.5, 4.0, -2.0, 3.0])
        g = np.array([1.0, -2.0, 2.0, 0.0])
        draws = op.matched_controls(v, g, 33)
        self.assertEqual(len(np.unique(draws, axis=0)), 200)
        np.testing.assert_allclose(draws @ g, v @ g)
        np.testing.assert_allclose(np.linalg.norm(draws, axis=1), np.linalg.norm(v))
        for bad in (np.zeros_like(g), -v, g * np.nan):
            with self.assertRaises(ValueError):
                op.matched_controls(v, bad, 33)


if __name__ == "__main__":
    unittest.main()
