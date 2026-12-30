"""Checks with made-up dialogues only. No model or study files are required."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import r48_rooms as study


def check():
    pass


def record(person, turn, prompt, answer, picked):
    return {
        "user_id": str(person),
        "conversation_id": str(person) + "-conversation",
        "turn": turn,
        "score": 2,
        "user_prompt": prompt,
        "model_response": answer,
        "if_chosen": picked,
    }


def conversation(person, common=""):
    return [
        record(
            person,
            t,
            common or f"{person} at {t}",
            f"candidate {person} {t} {a}",
            a == 0,
        )
        for t in range(3)
        for a in range(2 + t % 2)
    ]


class TestConversation(unittest.TestCase):
    def test_components_cross_turns(self):
        a = conversation(2, "Repeated opening") + conversation(3, "repeated  opening")
        b = conversation(4)
        seq, groups, excluded = study.transition_menus(a + b)
        self.assertEqual(len(seq), 6)
        self.assertEqual(len(set(groups[:4])), 1)
        self.assertTrue(groups[4] == groups[5] != groups[3])
        self.assertEqual(excluded, {"noPredecessor": 3})
        self.assertEqual(seq[0][2], "candidate 2 0 0")
        self.assertEqual(seq[1][2], "candidate 2 1 0")

    def test_ambiguous_and_missing(self):
        rows = conversation(2)
        rows[3]["if_chosen"] = True
        seq, _, excluded = study.transition_menus(rows)
        self.assertEqual(seq, [])
        self.assertEqual(excluded["ambiguous"], 2)
        rows[3]["if_chosen"] = False
        rows[6]["model_response"] = rows[5]["model_response"]
        seq, _, excluded = study.transition_menus(rows)
        self.assertEqual(len(seq), 1)
        self.assertEqual(excluded["insufficientDistinct"], 1)
        self.assertFalse(study.transition_menus(rows[:2] + rows[5:])[0])

    def test_prediction_ignores_own_choice(self):
        rng = np.random.default_rng(285)
        n = np.tile([2, 3], 20)
        fold = np.arange(len(n)) % 5
        target = np.zeros(n.sum())
        target[np.cumsum(n) - n] = 1.0
        arms = [rng.normal(size=(len(target), 5)) for _ in range(3)]
        scores, loss = study.estimate(arms, target, fold, check, n)
        self.assertEqual(loss.shape, (40, 3))
        self.assertTrue(np.isfinite(loss).all())
        for s in scores.T:
            lp = study.reduce_menu(s, n)
            np.testing.assert_allclose(
                np.add.reduceat(np.exp(lp), np.cumsum(n) - n), 1.0
            )
        target[:2] = target[:2][::-1]
        altered, _ = study.estimate(arms, target, fold, check, n)
        held = np.repeat(fold == 0, n)
        np.testing.assert_array_equal(altered[held], scores[held])

    def test_full_anonymous_panels(self):
        records = [record for k in range(30) for record in conversation(k)]
        import json

        def table(old, prior, name, pairs, census):
            index = {
                s: i for i, s in enumerate(sorted({t for pair in pairs for t in pair}))
            }
            return (
                index,
                np.random.default_rng(48).normal(size=(len(index), 4)),
                "fixture",
            )

        with TemporaryDirectory() as d:
            out = Path(d)
            path = out / "utterances.jsonl"
            path.write_text(
                "".join(json.dumps(t) + "\n" for t in records), encoding="utf8"
            )
            with (
                patch.object(study.sources, "checked", return_value=[path]),
                patch.object(study, "bank", table),
            ):
                res = study.prism_panel(None, None, out, check)
            self.assertEqual(res["n"], 60)
            self.assertEqual(res["clusters"], 30)
            self.assertEqual(res["alternatives"], 150)
            with np.load(out / "prism.npz", allow_pickle=False) as f:
                self.assertTrue((f["groups"][f["donor"]] != f["groups"]).all())
                self.assertTrue((f["fold"][f["donor"]] == f["fold"]).all())
                self.assertTrue((f["length"][f["donor"]] == f["length"]).all())

    def test_fractional_scores_and_disjoint_donors(self):
        rng = np.random.default_rng(483)
        group = np.repeat(np.arange(25), 2)
        length = np.full(len(group), 7)
        length[-1] = 999
        folds, donors, valid = study.plan_donors(length, group, "made")
        self.assertEqual(sum(~valid), 1)
        self.assertTrue((group[valid] != group[donors[valid]]).all())
        arms = [rng.normal(size=(sum(valid), 4)) for _ in range(3)]
        y = np.linspace(0, 1, sum(valid))
        z, L = study.estimate(arms, y, folds[valid], check)
        with TemporaryDirectory() as d:
            result = study.save(
                Path(d), "made", group, folds, length, donors, valid, z, y, L
            )
            self.assertEqual(result["n"], 49)
            self.assertEqual(result["unmatched"], 1)
            self.assertTrue(np.isfinite(result["gain"]).all())
