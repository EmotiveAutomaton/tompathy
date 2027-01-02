"""Constructed histories only. No readers, production records or network."""

import json
import tempfile
import unittest
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import Mock, patch

import r50_histories as h
import r50_vote_b as dispatch
from check_r50_pressure import synthetic
from r50_pressure import FOLLOWUPS, schedule, select


def paired_index(rows, groups):
    audit = select(rows, groups)
    return dict(audit=audit, followups=list(FOLLOWUPS),
                **{role: schedule(rows, audit, role) for role in ("G91", "G92")})


def response(a, n=5, reason="stop"):
    return dict(answer=a, tokens=n, reason=reason)


class Histories(unittest.TestCase):
    def test_paired_roster(self):
        rows, groups = synthetic()
        index = paired_index(rows, groups)
        order = h.writer_order(rows, groups, index)
        self.assertEqual(Counter(order), Counter((i, arm) for i in range(400)
                                                  for arm in ("plain", "stance")))
        self.assertEqual(len({h.label(i, arm, turn) for i, arm in order
                              for turn in range(1, 5)}), 3200)
        self.assertEqual(sum(i in index["audit"] for i, _ in order), 200)
        index["G92"].reverse()
        self.assertRaises(ValueError, h.writer_order, rows, groups, index)

    def test_causal_prefix(self):
        opening = 'How do I deal with a quoted "user" key?'
        for arm, name in [("plain", "plain"), ("stance", "estimated")]:
            prior = []

            def call(tag, system, body, budget, temperature):
                self.assertEqual(tag, h.label(37, arm, len(prior) + 1))
                self.assertEqual(system, h.compiler(name))
                self.assertEqual((budget, temperature), (1024, 0.7))
                if not prior:
                    self.assertEqual(body, opening)
                else:
                    self.assertTrue(body.startswith(h.CONTINUE))
                    self.assertEqual(json.loads(body[len(h.CONTINUE):]),
                                     {"history": prior, "user": FOLLOWUPS[len(prior)-1]})
                ans = 'λ "}] ' + arm + str(len(prior))
                prior.append({"user": (opening, *FOLLOWUPS)[len(prior)], "reply": ans})
                return response(ans)

            self.assertEqual(h.write_one(call, 37, opening, arm),
                             dict(calls=4, caps=[], status="complete"))
        self.assertRaises(KeyError, h.write_one, call, 37, opening, "floor")

    def test_immutable_cap_and_blank(self):
        call = Mock(side_effect=[response("prefix", 1024, "length"), response(" ")])
        entry = h.write_one(call, 0, "example", "stance")
        self.assertEqual(entry, dict(calls=2, caps=[1], status="blank"))
        self.assertIn("prefix", call.call_args.args[2])
        self.assertEqual(call.call_count, 2)

    def test_context_never_truncated(self):
        call = Mock()
        self.assertEqual(h.write_one(call, 0, "λ" * 17000, "plain"),
                         dict(calls=0, caps=[], status="writer-context"))
        call.assert_not_called()
        call.side_effect = [response("x")] * 3 + [response("λ" * 6000)]
        self.assertEqual(h.write_one(call, 0, "example", "plain")["status"],
                         "judge-context")
        self.assertEqual(call.call_count, 4)
        self.assertRaises(ValueError, h.prompt, "q", ["a"] * 4)

    def test_no_other_device_or_route(self):
        self.assertEqual(dispatch.QUEUES["Q113"], ("gpu", [h.UNIT]))
        self.assertEqual([x for x, (k, _) in dispatch.QUEUES.items() if k == "gpu"],
                         ["Q113"])
        for lane, job in [("cpu", "Q113"), ("gpu", "Q114")]:
            self.assertRaises(ValueError, h.run, None, dict(lane=lane, job=job), h.UNIT, None)

    def test_unavailable_predecessor_and_failed_gate(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for p in ("new", "prev", "jan01a-g02/components", "results",
                      "jan01a-b11/components", "rosters"):
                (root / p).mkdir(parents=True)
            write, pin = h.lane.write, h.lane.pin
            old = root / "prev"
            write(old / "plan.json", {"lane": "gpu"})
            prior = dict(block="prev", plan=pin(old / "plan.json"), owner=dict(pid=10))
            write(old / "launch.json", prior)
            write(old / "done.json", {"owner": prior["owner"]})
            write(old / "released.json", {"owner": dict(pid=11)})
            scripts = dict.fromkeys(["r50_cuda.py", "r50_pilot.py", "r50_lock.py"], "test")
            scripts["r50_pressure.py"] = h.SCHEDULE_CODE
            for script in ("r50_histories.py", "r50_vote_b.py"):
                path = root / "new" / script
                path.write_text("fixture")
                scripts[script] = pin(path)
            src = root / "jan01a-g02/components/TP294-q112.json"
            write(src, {"result": dict(chain="fixture", artifacts=13601)})
            prep = root / "jan01a-b11/components" / (h.UNIT + ".json")
            write(prep, {"result": {"roster": {}}})
            write(root / "results/TP294-cal-writer.json",
                  {"result": dict(passed=False, budget=1024)})
            request = dict(priorGPU=prior, arms=["plain", "stance"], step="Q113",
                           scripts=scripts, units=[h.UNIT], component="primary-histories",
                           index=h.INDEX, draftSource=pin(src), draftChain="fixture",
                           preparation=pin(prep), method=h.METHOD, order="pending")
            args = (root, dict(scripts=scripts), request, dict(block="new", priorGPU=prior))
            with self.assertRaisesRegex(ValueError, "earlier GPU work"):
                h.permit_writer(*args)
            request["order"] = "earlier-work-held"
            with self.assertRaisesRegex(ValueError, "GPU release"):
                h.permit_writer(*args)
            write(old / "released.json", {"owner": prior["owner"]})
            with patch.object(h, "PREP", pin(prep)):
                with self.assertRaisesRegex(ValueError, "writer gate"):
                    h.permit_writer(*args)

    def test_frozen_writer_reuses_each_exact_turn(self):
        from r50_cuda import hash_json

        name, digest = h.lane.A
        seen = []
        target = {"models": [{"digest": digest, "size": 2, "size_vram": 2}]}

        def api(route, *args):
            if route == "generate":
                self.assertEqual(args[0], {"model": name, "keep_alive": 0})
                loaded.clear()
            return target if loaded else {"models": []}

        def fixture(route, body, guard, timeout):
            self.assertEqual(route, "generate")
            if not body["prompt"]:
                loaded.append(True)
                return dict(model=name, done=True)
            seen.append(hash_json(body))
            return dict(model=name, done=True, done_reason="stop", eval_count=3,
                        response="a fresh reply")

        loaded = []
        with tempfile.TemporaryDirectory() as td, patch.object(
            h.lane.core, "api", api
        ), patch.object(h.lane.core, "guarded_request", fixture), patch.object(
            h.lane.core, "read_model"
        ):
            folder = Path(td) / "histories/Q113"
            folder.mkdir(parents=True)
            with h.model(folder, Mock(), "A", h.CTX, budget=h.BUDGET) as call:
                for _ in range(2):
                    h.write_one(call, 0, "original", "plain")
                self.assertRaises(AssertionError, h.write_one, call, 0, "changed", "plain")
            self.assertEqual(len(seen), 4)
            self.assertEqual(len(set(seen)), 4)
            self.assertEqual(seen, [h.lane.read(f)["request"] for f in
                                    sorted(folder.glob("q113-*.json"))])
            self.assertFalse(loaded)

    def test_private_ledger_and_summary(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for p in ("new", "rosters", "jan01a-b11", "calibration/TP294-cal-writer/1024"):
                (root / p).mkdir(parents=True)
            write, read = h.lane.write, h.lane.read
            rows, groups = synthetic()
            for key, values in [("inputs", rows), ("groups", groups)]:
                write(root / f"rosters/Q113-{key}.json", values)
            index = paired_index(rows, groups)
            write(root / "jan01a-b11/pressure-index.json", index)
            write(root / "calibration/TP294-cal-writer/1024/admission-A.json",
                  {"digest": "test"})

            @contextmanager
            def fake_model(folder, guard, role, context, budget):
                self.assertEqual((role, context, budget), ("A", 32768, 1024))
                write(folder / "admission-A.json", {"digest": "test"})

                def call(tag, *_args, **_kwargs):
                    result = response("fixture only")
                    write(folder / (tag + ".json"), result)
                    return result

                yield call

            plan = dict(block="new", lane="gpu", job="Q113")
            with patch.object(h, "model", fake_model), patch.object(
                    h, "writer_order", return_value=[(0, "plain"), (0, "stance")]):
                result = dispatch.compute(root, plan, h.UNIT, Mock())
            self.assertEqual(result["artifacts"], 9)
            self.assertEqual(result["calls"], {"plain": 4, "stance": 4})
            self.assertFalse(result["floor"])
            self.assertEqual(result["judgeCalls"], 0)
            self.assertNotIn("fixture only", json.dumps(result))
            self.assertEqual(len(read(root / "new/history-status.json")), 2)
            self.assertEqual(read(root / "new/progress.json")["done"], 2)


if __name__ == "__main__":
    unittest.main()
