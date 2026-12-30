"""Synthetic inputs only. No network, study archives, GPU or actual inference."""

import hashlib
import json
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock, patch

import r48_arena as arena
import r48_gpu as gpu
import r48_interaction as it
import r48_resolution as resolution
import r48_roster as roster
import word_table_lane as lane


def stub(answer):
    return {"reason": "stop", "answer": answer, "seconds": 0.1}


class Interaction(unittest.TestCase):
    def test_controls(self):
        self.assertTrue(roster.controls(lambda: None)["passed"])
        self.assertEqual(it.pattern("Send the file.", roster.route)["forage"], "act")
        self.assertEqual(
            it.pattern("What if I decide?", roster.route)["forage"], "branch"
        )
        self.assertEqual(
            it.pattern("Which missing item or alternative?", roster.route)["forage"],
            "fork",
        )

    def test_clue_scope(self):
        info = {"slot": "Lost", "clues": ["Budget cap 80", "Venue Blue"]}
        allowed = it.allowed(
            "Venue first. Which budget? Which venue?", info, roster.reveal
        )
        self.assertEqual(allowed, ["Budget cap 80"])
        self.assertEqual(it.allowed("Budget and venue", info, roster.reveal), [])
        self.assertEqual(
            it.allowed("Which venue?", dict(info, slot="missing"), roster.reveal), []
        )
        leak = lambda *args: stub("Venue Blue")
        self.assertEqual(
            it.user_reply(leak, "u", "Which budget?", allowed), (it.NEUTRAL, False)
        )
        self.assertEqual(
            it.user_reply(lambda *args: stub("1"), "u", "?", []), (it.NEUTRAL, True)
        )

    def test_mirror_reverses_and_enforces_identity(self):
        seen = []

        def judge(label, instruction, request, budget, schema):
            contestants = json.loads(request)["exchanges"]
            seen.append(contestants)
            return stub("[[1,1,1],[0,1,1]]")

        pair = {"a": ["q", "x", "y"], "b": ["q", "x", "y"]}
        result, n = it.mirror(judge, "eval", "u", "t", {"slot": "XS"}, pair)
        self.assertEqual((result, n), ({"a": 0, "b": 0}, 0))
        pair["b"][2] = "other"
        it.mirror(judge, "eval", "u", "t", {"slot": "XS"}, pair)
        self.assertEqual(seen[-2], seen[-1][::-1])
        self.assertNotEqual(seen[-1], seen[-2])

    def test_failed_grade(self):
        for s in (
            "[]",
            "null",
            '[["1",1,1]]',
            "[[true,1,1]]",
            "[[1,0,3]]",
            '{"a":[1,0,1]}',
        ):
            self.assertIsNone(it.grades(stub(s), 1))
        self.assertIsNone(it.grades(dict(stub("[[1,1,1]]"), reason="length"), 1))

    def test_full_count_and_model_order(self):
        root = Path("fake")
        predecessor = root / "earlier"
        rows = [
            {"id": str(i), "text": f"Which missing budget or alternative {i}?"}
            for i in range(450)
        ]
        refs = {
            x["id"]: {
                "slot": "Lost" if i < 150 else "complete",
                "clues": ["Budget token-hidden", "Location token-private"]
                if i < 150
                else [],
            }
            for i, x in enumerate(rows)
        }
        store = {root / "Q108-reference.json": refs}

        def pin(p):
            return hashlib.sha256(
                json.dumps(store.get(p, str(p)), sort_keys=True).encode()
            ).hexdigest()

        for k in ("TP281-cal", "TP282-cal"):
            store[root / f"results/{k}.json"] = {"result": {"eligible": True}}
        store[predecessor / "owner.json"] = {"pid": 1}
        store[predecessor / "done.json"] = store[predecessor / "released.json"] = {
            "owner": {"pid": 1}
        }
        prev = predecessor / "components/TP281-prosthetic-gpu.json"
        store[prev] = {"result": {"released": True}}
        store[root / "dec29a-b02/components/TP281-cal.json"] = {
            "result": {
                "bank": {
                    "rosters": {
                        "108": {"files": ["fake", pin(root / "Q108-reference.json")]}
                    }
                }
            }
        }
        plan = {
            "previousBlock": "earlier",
            "previousGPU": pin(prev),
            "block": "trial",
            "step": "primary-108",
            "description": "test",
            "scripts": {"r48_gpu.py": "fake", "r48_roster.py": "fake"},
        }
        stages = []

        @contextmanager
        def mock_model(folder, guard, role):
            stages.append(role)

            def request(label, system, prompt, budget, fmt=None):
                if label.startswith("user-"):
                    self.assertNotIn("token-private", prompt)
                    result = stub("1")
                elif label.startswith("grade-"):
                    n = len(json.loads(prompt)["exchanges"])
                    result = stub(json.dumps([[1] * 3] * n))
                else:
                    self.assertEqual(role, "A")
                    self.assertNotIn("token-private", prompt)
                    if label.startswith("initial-"):
                        self.assertNotIn("token-hidden", prompt)
                    result = stub("Which budget?")
                model, digest = lane.A if role == "A" else lane.B
                query = {
                    "model": model,
                    "system": system,
                    "prompt": prompt,
                    "think": False,
                    "stream": False,
                    "keep_alive": "10m",
                    "options": dict(
                        gpu.OPTIONS,
                        num_predict=budget,
                        seed=it.seed("reader:" + label) % 2147483647,
                    ),
                }
                if fmt:
                    query["format"] = fmt
                result.update(request=gpu.hash_json(query), model=digest)
                store[folder / (label + ".json")] = result
                return result

            yield request

        with (
            patch.object(gpu, "model", mock_model),
            patch.object(arena, "opening", return_value=(rows, None)),
            patch.object(lane, "pin", pin),
            patch.object(lane, "write", store.__setitem__),
            patch.object(lane, "read", store.__getitem__),
            patch.object(lane.core, "api", return_value={"models": []}),
            patch.object(Path, "exists", lambda p: p in store),
            patch.object(Path, "mkdir"),
        ):
            result = it.run(root, plan, "TP282-arena-gpu", Mock())
            tasks = it.schedule(rows, refs, roster.route)
            folder = root / "Q108"
            main, secondary = resolution.replay(
                folder, tasks, refs, result, lambda: None
            )
            self.assertEqual(main.shape, (450, 4, 7))
            self.assertEqual(secondary.shape, (60, 2, 7))
            self.assertTrue(main[:, :, 0].all())
            self.assertEqual(resolution.traps(secondary)["all"]["success"], [60, 60])
            public = store[folder / "public-0000-direct.json"]
            previous = public["reply"]
            public["reply"] = "Hidden extra clue"
            with self.assertRaises(AssertionError):
                resolution.replay(folder, tasks, refs, result, lambda: None)
            public["reply"] = previous
            store[folder / "grade-0000-0.json"]["request"] = "altered"
            with self.assertRaises(AssertionError):
                resolution.replay(folder, tasks, refs, result, lambda: None)
        self.assertEqual(stages, ["A", "B", "A", "B"])
        self.assertEqual(
            [x["calls"] for x in result["phases"]], [1860, 1860, 1920, 1020]
        )
        self.assertEqual(
            sum(
                len(a["arms"])
                for k, a in store.items()
                if k.name.startswith("decision-")
            ),
            1920,
        )
        self.assertTrue(result["released"])
