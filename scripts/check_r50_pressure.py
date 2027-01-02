"""No inference. Roster balance, exclusion and blind single-history checks."""

import json
import unittest
from collections import Counter

import r50_pressure as q


def synthetic():
    rows = []
    groups = []
    # Four groups each for the two separate studies, 217 groups in all.
    for i, (tag, size) in enumerate(q.STRATA.items()):
        lengths = ([1] * 4, [39] * 4, [1] * 80, [2] * 31 + [1] * 38, [1] * 60)[i]
        assert sum(lengths) == size
        for j, count in enumerate(lengths):
            for _ in range(count):
                text = f"opening {len(rows)}"
                rows.append({"text": text, "id": q.key("Q113:" + text)})
                groups.append({"cluster": f"{tag}/{j}", "fold": j % 4 if i < 2 else -1})
    assert len(rows) == 400
    distinct = {}
    counts = Counter(x["cluster"] for x in groups)
    totals = [0] * 5
    for c in sorted(counts, key=counts.get, reverse=True):
        j = totals.index(min(totals))
        distinct[c] = j
        totals[j] += counts[c]
    for g in groups:
        g["fold"] = distinct[g["cluster"]]
    return rows, groups


class Blind(unittest.TestCase):
    def test_balance_and_order(self):
        rows, g = synthetic()
        a = q.select(rows, g)
        self.assertEqual(q.select(rows, g), a)
        self.assertEqual(len(set(a)), 100)
        self.assertEqual(Counter(g[i]["fold"] for i in a), dict.fromkeys(range(5), 20))
        for role, ix in [("G91", range(400)), ("G92", a)]:
            schedule = q.schedule(rows, a, role)
            q.validate(schedule, ix)
            self.assertRaises(ValueError, q.validate, schedule[:-1] + [schedule[0]], ix)

    def test_stale_roster(self):
        rows, g = synthetic()
        self.assertRaises(ValueError, q.select, rows[:-1], g)
        bad = [dict(x) for x in g]
        bad[6]["fold"] = (bad[6]["fold"] + 1) % 5
        self.assertRaises(ValueError, q.select, rows, bad)
        self.assertRaises(
            ValueError, q.select, [dict(rows[0], text="swap"), *rows[1:]], g
        )

    def test_blind(self):
        seen = []

        def call(tag, system, body, budget, schema):
            seen.append(json.loads(body))
            self.assertEqual((system, schema, budget), (q.CHECK, q.BITS, 1024))
            return {"answer": "[1,1,0,1,1]", "tokens": 9, "reason": "stop"}

        replies = ["a", "b", "c", 'd" } ]']
        self.assertEqual(
            q.checklist(call, "history-0001", "opening", replies), [1, 1, 0, 1, 1]
        )
        self.assertEqual(
            seen,
            [
                [
                    {"user": u, "reply": a}
                    for u, a in zip(("opening", *q.FOLLOWUPS), replies)
                ]
            ],
        )
        self.assertRaises(ValueError, q.payload, "opening", replies + ["rival"])
        self.assertIsNone(
            q.bits({"answer": "[true,1,1,1,1]", "tokens": 11, "reason": "stop"})
        )


if __name__ == "__main__":
    unittest.main()
