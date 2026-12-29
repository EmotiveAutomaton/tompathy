import unittest

import numpy as np
import r47_atlas as atlas
import r47_inquiry as q


class Tests(unittest.TestCase):
    def test_textless_slots_keep_their_positions(self):
        def make(*pieces):
            return q.portions(
                {
                    "task": "test",
                    "task_id": "x",
                    "shards": [
                        {"shard_id": i, "shard": x} for i, x in enumerate(pieces)
                    ],
                }
            )

        a = make("  ", "later")
        self.assertEqual(a[1], (None, "later"))
        self.assertEqual(
            q.prefix_audit([a])["blindFirst"],
            q.prefix_audit([make("", "changed")])["blindFirst"],
        )
        self.assertEqual(q.prefix_audit([make(" ", "")])["allBlank"], 1)
        self.assertFalse(q.prefix_audit([a])["eligible"])
        with self.assertRaises(ValueError):
            make("ok", None)

    def test_planning(self):
        p = {
            "conditions": "given",
            "goals": "goal",
            "gt_qs": "frozenset({'x'})",
            "all_valid_qs": "{'x','y'}",
            "all_qs": "{'No questions needed.', 'x', 'y'}",
        }
        menu = q.visible("Planning-Q", p)
        self.assertEqual(q.key("Planning-Q", p, menu)[0], ("x",))
        p["gt_qs"] = "frozenset()"
        self.assertEqual(q.key("Planning-Q", p, menu)[0], (q.ACT,))
        self.assertEqual(menu, q.visible("Planning-Q", p))
        with self.assertRaises(ValueError):
            q.literal("frozenset(f())")

    def test_logic(self):
        p = {"gt_qs": "['legal','hidden']"}
        menu = q.Problem((), ("legal",), ())
        self.assertEqual(q.key("Logic-Q", p, menu)[0], ("legal",))
        p["gt_qs"] = "['hidden']"
        with self.assertRaises(ValueError):
            q.key("Logic-Q", p, menu)

    def test_math(self):
        p = {
            "Question ID": "1878",
            "Full Problem": "first",
            "CSP": "a",
            "Variables": '{"X":"distance"}',
            "Possible Questions": "['X']",
            "Rewritten Problem": "hi",
            "GT Question": "X",
            "Rewritten Problem Answer": "Unclear",
        }
        a = q.visible("GSM-Q", p)
        self.assertEqual(a.definitions, (("X", "distance"),))
        self.assertEqual(q.key("GSM-Q", p, a)[0], ("X",))
        blank = dict(p, Variables='{"X":" "}')
        self.assertEqual(q.visible("GSM-Q", blank).definitions, (("X", ""),))
        self.assertEqual(
            q.visible("GSM-Q", blank),
            q.visible("GSM-Q", dict(blank, **{"GT Question": "unused"})),
        )
        g = q.Joined()
        for c, t in (("a", "first"), ("a", "next"), ("b", "next"), ("c", "test")):
            g.link("GSME-Q", dict(p, CSP=c, **{"Full Problem": t}), a)
        self.assertEqual(len({g.find(i) for i in range(4)}), 2)

    def test_survey(self):
        name = next(n for n, (size, t) in q.B1.items() if t == list)
        a, opts = q.blind_options(
            "Who?\nChoices:\n(A) Aye\n(B) Nay\n(C) Neutral\nAnswer:"
        )
        self.assertEqual(a, "Who?")
        self.assertEqual(q.answers(name, opts, "(C)", ["(A)", "(B)"]), (0, 1))
        with self.assertRaises(ValueError):
            q.answers(name, opts, "(C)", ["(C)", "(A)"])

    def test_axes(self):
        rng = np.random.default_rng(231)
        for d in [38, 270]:
            x = rng.normal(size=(240, d))
            mask = np.arange(len(x)) < 180
            a = atlas.axes(x, mask)
            x[~mask] *= 2
            np.testing.assert_allclose(a[mask], atlas.axes(x, mask)[mask], atol=1e-8)
        info = atlas.fit_fold(
            rng.normal(size=(360, 42)), np.arange(360) % 30, 0, "fixture", lambda: None
        )
        self.assertEqual(len(info["held"]), 6)
