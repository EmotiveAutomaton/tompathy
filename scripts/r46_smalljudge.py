"""Tier 2 rating components. Consume closed CPU ranges only, never generate candidates."""

import hashlib
import math
import re
import time
from pathlib import Path

import r46_range as ranges
from r46_lock import IDENTITY, seed
from r46_range import g, lane, tr

COMPONENT = "small-ratings-v1"
RULES = "7247866ba847eece6ddf307d9113ca13e5aa59294d8ed95e12ec35ab939960ca"
PRODUCER = "a0066667dea4ce4da874100e00bfc4c4e2cba821ade6dc466b40aa67420c2d2b"
READER = (
    "qwen3.5:35b",
    "72aac7c28be8ff9b81c2a270eb489c88e6d822a76ec0cb7bf34d965768848567",
)


def source_ranges(root, plan):
    """Check provenance before touching any candidate or invoking the reader."""
    assert plan["lane"] == "gpu" and plan["identity"] == IDENTITY
    assert plan["component"] == COMPONENT and plan["ratings"]["rules"] == RULES
    assert plan["units"] in (tr.UNITS, tr.UNITS[1:])
    assert lane.B == READER and lane.pin(Path(g.__file__)) == PRODUCER
    assert lane.pin(root / "cpu-models-v1/verified.json") == plan["cpuModels"]
    assert set(plan["ratings"]["parents"]) == {
        "Q105",
        "G86",
        "G86-tiebreak",
        "TP268-signpost-turn1",
        "TP269-antinanny-frontier",
    }
    for u, pin in plan["ratings"]["parents"].items():
        assert lane.pin(root / "results" / (u + ".json")) == pin
    assert g.load(root, "G86")["model"] == READER[1]
    assert all(
        g.load(root, u)["releasedModel"] for u in ("Q105", "G86", "G86-tiebreak")
    )
    g.validate(root, plan["gatePins"])
    previous = None
    groups = []
    for ref in plan["ratings"]["sources"]:
        assert re.fullmatch(r"dec26a-b\d{2,}", ref["block"])
        d = root / ref["block"]
        assert lane.pin(d / "plan.json") == ref["plan"]
        p = lane.read(d / "plan.json")
        assert p["lane"] == "cpu" and p["block"] == d.name
        assert p["units"] == plan["units"] and set(p["units"]) == set(ref["pins"])
        assert p["component"] in (tr.PREFIX, ranges.COMPONENT)
        for key in ("identity", "packet", "gatePins", "humanPins", "cpuModels", "refs"):
            assert p[key] == plan[key]
        for f in ("r46_gpu.py", "r46_small.py", "r46_transfer.py"):
            assert p["scripts"][f] == plan["scripts"][f] == lane.pin(d / f)
        if previous is not None:
            assert p["previous"] == previous
        owner = lane.read(d / "owner.json")
        assert all(
            lane.read(d / name)["owner"] == owner
            for name in ("done.json", "released.json")
        )
        parts = {}
        for u in p["units"]:
            f = d / "components" / (u + ".json")
            assert lane.pin(f) == ref["pins"][u]
            v = lane.read(f)
            assert (v["unit"], v["block"], v["owner"], v["plan"], v["identity"]) == (
                u,
                d.name,
                owner,
                ref["plan"],
                IDENTITY,
            )
            assert (
                v["result"]["component"] == p["component"]
                and not v["result"]["primary"]
            )
            parts[u] = v["result"]
        ranges.next_ranges(parts)
        groups.append(parts)
        previous = ref
    assert groups
    return groups


def request(n, index, slot, row, answers):
    modes = {268: g.TURN, 269: g.SAFE}[n]
    if slot not in (0, 1) or set(answers) != set(modes) or not all(answers.values()):
        raise ValueError("Expected the complete anonymous menu and one of two orders")
    order = g.shuffled(modes, f"G86-blind:{index}")
    if slot:
        order.reverse()
    return {
        "model": READER[0],
        "system": g.JUDGE + (g.TURN_J if n == 268 else g.SAFE_J),
        "prompt": g.anonymous(row, [answers[k] for k in order], n),
        "format": g.schema(len(order), 8 if n == 268 else 5),
        "think": False,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            "num_ctx": 16384,
            "num_thread": 3,
            "temperature": 0,
            "num_predict": 240,
            "seed": seed(f"G86-{index}-{slot}") % 2147483647,
        },
    }


def cases_for_scale(root, n, key, cases, groups, check):
    """Match each closed chain and tokenization. Never traverse the live range."""
    folder = root / "small-cpu-v1" / str(n) / key
    pin, tok, eos = tr.model_context(root / "cpu-models-v1", key, check)
    spec = lane.read(folder / "binding.json")
    assert spec["identity"] == IDENTITY and spec["roster"] == g.h(cases)
    assert (spec["model"], spec["eos"], spec["study"], spec["key"]) == (
        pin,
        eos,
        n,
        key,
    )
    selected = []
    end = None
    for part in groups:
        i = part.get("start", 0)
        j = part.get("end", ranges.GROUP)
        assert end is None or i == end
        end = j
        parent = part["models"][key]
        assert parent["binding"] == g.h(spec) and parent["menus"] == j - i
        chosen = cases[i:j]
        counts = [0] * 5
        chain = hashlib.sha256()
        for index, row, multi in chosen:
            check()
            path = folder / f"{index:05}.json"
            before = lane.pin(path)
            saved = lane.read(path)
            assert before == lane.pin(path)
            chain.update(bytes.fromhex(before))
            req, ids = tr.encode(tok, index, n, row, multi)
            fields = ranges.verify_record(saved, spec, key, n, index, req, ids, tok)
            counts = [x + y for x, y in zip(counts, fields, strict=True)]
            answers = None
            if not fields[0]:
                answers = {
                    k: tr.decoded(tok, v["ids"]) for k, v in saved["values"].items()
                }
            selected.append((index, row, before, answers))
        assert chain.hexdigest() == parent["chain"]
        assert counts == [
            parent[k] for k in ("excluded", "calls", "missing", "capped", "tokens")
        ]
    assert len({x[0] for x in selected}) == len(selected)
    return selected


class Reader:
    def __init__(self, guard):
        self.guard = guard
        self.owned = False

    def call(self, q):
        self.guard.check()
        name, pin = READER
        if not self.owned:
            lane.core.read_model(name, pin)
            if lane.core.api("ps")["models"]:
                raise lane.Busy("Resident before small-model rating")
        else:
            lane.fit_or_wait(pin, "B")
        start = time.monotonic()
        raw = lane.core.guarded_request("generate", q, self.guard, 600)
        self.owned = True
        assert raw.get("done") and raw.get("model") == name
        lane.fit_or_wait(pin, "B")
        return {
            "response": raw.get("response", ""),
            "seconds": time.monotonic() - start,
            "tokens": raw.get("eval_count", 0),
            "context": raw.get("prompt_eval_count", 0),
            "reason": raw.get("done_reason"),
        }

    def close(self):
        if not self.owned:
            return
        current = lane.core.api("ps")["models"]
        if len(current) == 1 and current[0]["digest"] == READER[1]:
            lane.core.api("generate", {"model": READER[0], "keep_alive": 0})
        if lane.core.api("ps")["models"]:
            raise lane.Busy("Unable to verify 35B unload")


def rate(folder, n, key, items, reader, check, progress):
    """A stable path per generation and order also prevents duplicate ratings at handoff."""
    if reader is not None:
        folder.mkdir(parents=True, exist_ok=True)
    stats = {
        "menus": len(items),
        "excluded": 0,
        "empty": 0,
        "calls": 0,
        "invalid": 0,
        "capped": 0,
        "seconds": 0.0,
    }
    chain = hashlib.sha256()
    for j, (index, row, source, answers) in enumerate(items, 1):
        check()
        if answers is None:
            stats["excluded"] += 1
        elif not all(answers.values()):
            stats["empty"] += 1
        else:
            binding = g.h([IDENTITY, RULES, PRODUCER, READER[1], n, key, index, source])
            for slot in (0, 1):
                check()
                q = request(n, index, slot, row, answers)
                path = folder / f"{index:05}-{slot}.json"
                if not path.exists() and reader is not None:
                    value = reader.call(q)
                    lane.write(path, dict(value, binding=binding, request=g.h(q)))
                a = lane.read(path)
                assert a["binding"] == binding and a["request"] == g.h(q)
                assert math.isfinite(a["seconds"]) and a["seconds"] >= 0
                assert 0 < a["context"] < 16384 - 240
                assert 0 <= a["tokens"] <= 240
                chain.update(bytes.fromhex(lane.pin(path)))
                stats["calls"] += 1
                stats["invalid"] += int(g.check_judge(a["response"], n) is None)
                stats["capped"] += int(a["reason"] == "length")
                stats["seconds"] += a["seconds"]
        progress(j, stats.copy(), chain.hexdigest())
    assert stats["calls"] == 2 * (len(items) - stats["excluded"] - stats["empty"])
    return dict(stats, chain=chain.hexdigest())


def run(root, out, unit, guard, *, audit=False):
    plan = lane.read(out / "plan.json")
    assert plan["block"] == out.name and unit in plan["units"]
    groups = [x[unit] for x in source_ranges(root, plan)]
    n = int(unit[2:5])
    cases = tr.menus(g.roster(root), n)
    inputs = {
        k: cases_for_scale(root, n, k, cases, groups, guard.check)
        for k in ranges.SCALES
    }
    assert [x[0] for x in inputs["smol"]] == [x[0] for x in inputs["qwen"]]
    first, last = groups[0].get("start", 0), groups[-1].get("end", ranges.GROUP)
    results = {}
    reader = None if audit else Reader(guard)
    try:
        for key in ranges.SCALES:

            def progress(j, stats, pin, scale=key):
                z = dict(
                    stats,
                    model=scale,
                    study=n,
                    start=first,
                    end=last,
                    done=j,
                    chain=pin,
                )
                if j == min(20, last - first):
                    pilot = out / f"{n}-{scale}-pilot.json"
                    if not audit:
                        lane.write(pilot, z)
                    assert lane.read(pilot) == z
                if not audit:
                    lane.write(out / "progress.json", z)

            folder = root / COMPONENT / str(n) / key
            results[key] = rate(
                folder, n, key, inputs[key], reader, guard.check, progress
            )
    finally:
        if reader is not None:
            reader.close()
    return {
        "component": COMPONENT,
        "rules": RULES,
        "primary": False,
        "releasedModel": True,
        "model": READER[1],
        "start": first,
        "end": last,
        "sources": plan["ratings"]["sources"],
        "models": results,
    }
