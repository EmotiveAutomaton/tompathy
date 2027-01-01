"""Synthetic forecast and cluster checks. No audio access or refitting."""

import unittest

import numpy as np
import r49_audit_replay as replay
import r49_scrub as scrub


class ReplayTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(49)
        self.groups = np.array([9, 2, 9, 3, 4, 2, 3, 2, 3, 2, 2])
        self.y = rng.integers(3, size=len(self.groups))
        z = rng.uniform(0.1, 1, (len(self.y), 4, 3))
        self.logp = np.log(z / z.sum(2, keepdims=True))
        self.votes = rng.integers(1, 9, size=(len(self.y), 3))

    def test_listener_and_label_intervals(self):
        row = scrub.measure(self.logp, self.y, self.groups, "crema:joint", self.votes)

        def check():
            replay.categorical(self.logp, self.y, self.groups, "crema:joint", row, self.votes)

        check()
        for key in ("pairedAccuracy", "pairedLog", "pairedVoiceLog"):
            with self.subTest(key=key):
                row[key]["ci95"][1][0] += 0.01
                with self.assertRaises(ValueError):
                    check()
                row[key]["ci95"][1][0] -= 0.01

    def test_words_and_regrouping(self):
        row = scrub.measure(self.logp, self.y, self.groups, "C3b:transfer")
        replay.categorical(self.logp, self.y, self.groups, "C3b:transfer", row)
        with self.assertRaises(ValueError):
            replay.categorical(self.logp, self.y, self.groups[::-1], "C3b:transfer", row)

    def test_small_strata(self):
        for n in (0, 1, 3):
            a = np.zeros((n, 2))
            g = np.zeros(n, int)
            row = scrub.interval(a, g, "crema:above")
            replay.paired(a, g, "crema:above", row)
            with self.assertRaises(ValueError):
                replay.paired(a, g, "crema:above", dict(row, ci95=[[0], [0]]))

    def test_same_rows_and_reference(self):
        a = np.column_stack((np.zeros(len(self.y)), self.logp[:, :, 1]))
        g = self.groups
        row = dict(
            used=len(g),
            groups=len(set(g)),
            gainOverWordCounts=scrub.interval(a[:, 1:], g, "partner:cheap"),
            gainOverRaw=scrub.interval(a[:, 2:] - a[:, 1:2], g, "partner:raw"),
        )
        replay.partner(a, g, row)
        with self.assertRaises(ValueError):
            replay.partner(a[:, [1, 0, 2, 3, 4]], g, row)


if __name__ == "__main__":
    unittest.main()
