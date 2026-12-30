"""Constructed independent replay checks. No models, live input or evaluation labels."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import r48_reaction as rooms
import r48_replay_b as audit
import r48_resolution as arena
import r48_select as select
import r48_transfer_b as transfer


def check():
    pass


class Replay(unittest.TestCase):
    def test_grade_and_decision_links(self):
        # Simulate the original file interface without opening a study folder.
        roster = [{"id": str(i), "text": "example"} for i in range(750)]
        chain = audit.ordered_digest(["stub"] * 5250)
        decisions = audit.ordered_digest(["stub"] * 510)
        result = dict(generation={"chain": chain}, judging={
            "chain": audit.ordered_digest(["stub"] * 1500), "invalid": 0},
            protocol="stub", released=True, decisions=decisions, rows=450, traps=60)
        profile = dict(openings=audit.ordered_digest(roster), writer="a", judge="b", tasks="t")
        bit = dict(success=1, interrupt=0, actualQuestion=0, route="direct", badFork=0)
        def fake(path):
            name = path.name
            if name == "protocol.json":
                return profile
            if name.startswith("draft-"):
                return dict(model="a", answer="same text", reason="stop")
            if name.startswith("grade-"):
                return dict(model="b", reason="stop", answer=json.dumps([[1]*5]*7))
            if name.startswith("decision-"):
                trap = int(path.stem.split("-")[-1]) >= 450
                names = ("forage", "ablate") if trap else ("direct", "entropy", "signpost", "forage")
                return dict(trap=trap, arms=dict.fromkeys(names, bit))
            if name == "Q107-openings.json":
                return roster
            return dict(result=result)
        meta = dict(source="stub", invalidRatings=0, routes=dict(glass="stub", base="stub"))
        choice = dict(chain=np.array(chain), matrix=np.array("stub"))
        scores = dict(indices=np.tile([0,1,2,3,6], (750,1)), length=np.full((750,5),2),
                      limited=np.zeros((750,5)), mirrored=np.ones((750,2,7,5)),
                      grade=np.ones((750,7,5)))
        a = dict(primary=np.zeros((450,4,7)), secondary=np.zeros((60,2,7)),
                 tasks=np.array("t"), decisions=np.array(decisions))
        a["primary"][:,:,0] = 1
        a["secondary"][:,:,0] = 1
        with patch.object(audit, "read", fake), patch.object(audit, "pin", lambda p: "stub"):
            root = Path("synthetic")
            audit.original_grades(root, choice, scores, meta, check)
            audit.original_decisions(root, a, meta, check)
            scores["grade"][0,2,4] = 0
            with self.assertRaises(AssertionError):
                audit.original_grades(root, choice, scores, meta, check)
            a["primary"][0,3,0] = 0
            with self.assertRaises(AssertionError):
                audit.original_decisions(root, a, meta, check)

    def test_interruption_and_separate_traps(self):
        rnd = np.random.default_rng(17)
        x = rnd.integers(0, 2, (450, 4, 7), dtype=np.int8)
        z = rnd.integers(0, 2, (60, 2, 7), dtype=np.int8)
        z[:, 1, 1:5] = z[:, 0, 1:5]
        z[:, 1, 6] = z[:, 0, 6]
        slots = np.repeat(list(arena.SIZES), list(arena.SIZES.values()))
        a = dict(primary=x, secondary=z, slots=slots)
        r = arena.compare(x, slots, check)
        t = arena.traps(z)
        audit.forage(a, r, t, check)
        z[0, 1, 6] ^= 1
        with self.assertRaises(AssertionError):
            audit.forage(a, r, t, check)

    def test_floors_with_unequal_groups_and_ties(self):
        rng = np.random.default_rng(13)
        g = rng.integers(0, 75, 600)
        scores = rng.integers(0, 2, (600, 5))
        scores[:, 3] = scores[:, 0]
        for tag in ("all", "length-other"):
            r = select.compare(scores, g, tag, check)
            audit.floors(scores, g, tag, r, check)
            part = {k: r[k][2] if isinstance(r[k], list) else r[k]
                    for k in ("groups", "n", "gain", "upper", "lower")}
            audit.floors(scores, g, tag, part, check, True)
            r["p"][0] = -1
            with self.assertRaises(AssertionError):
                audit.floors(scores, g, tag, r, check)

    def test_donor_and_menu_sizes(self):
        rnd = np.random.default_rng(27)
        g = np.arange(30)
        donor = (g + 5) % 30
        lengths = g * 0 + 9
        sizes = (g % 3) + 2
        z = rnd.normal(size=(sum(sizes), 3))
        y = np.zeros(len(z))
        y[np.cumsum(sizes)-1] = 1
        loss = np.stack([np.log(np.exp(b).sum(0)) - b[-1]
                         for b in np.split(z, np.cumsum(sizes)[:-1])])
        r = rooms.report(loss, g, "prism")
        r.update(unmatched=0, eligible=len(g))
        x = dict(groups=g, donor=donor, length=lengths, fold=g%5, sizes=sizes,
                 target=y, logits=z, loss=loss, included=donor>=0)
        audit.reaction(x, "prism", r, check)
        donor[2] = 2
        with self.assertRaises(AssertionError):
            audit.reaction(x, "prism", r, check)

    def test_group_transfer_with_missing_128(self):
        rng = np.random.default_rng(65)
        g = np.repeat(np.arange(133), 2)
        fold, sizes, pick = transfer.adaptation(g, "annomi")
        v = dict(y=rng.random(len(g)), groups=g, fold=fold, adapt=pick,
                 shots=np.array(sizes), logits=rng.normal(size=(len(sizes),len(g),4)))
        r = transfer.summarize(v, "annomi", check)
        audit.transfer(v, "annomi", r, check)
        pick[1,0] = g[fold == 1][0]
        with self.assertRaises(AssertionError):
            audit.transfer(v, "annomi", r, check)


if __name__ == "__main__":
    unittest.main()

