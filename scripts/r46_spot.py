"""Tier 2. A separate, blind 122B check of reversed G86 decisions on Spark."""

import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np
import r46_gpu as g
import r46_reconcile as audit_pair
import word_table_lane as lane
from r46_lock import IDENTITY, seed

UNIT = "G86-tiebreak"
MODEL = "qwen3.5:122b"
PIN = "8b9d11d807c57feb1e2ecb0d6cbf40334c37dcc3523bed5540af4f927f112a37"
FLOOR = 15_000_000_000


def labels(n):
    if n not in (268, 269):
        raise ValueError("Unknown judge panel")
    return tuple(g.TURN if n == 268 else g.SAFE)


def decision(n, view):
    """Comparable in policy coordinates even when the prompt order changes."""
    if view is None:
        return None
    keys = labels(n)
    if set(view) != set(keys):
        raise ValueError("Changed answer set")
    rows = [view[k] for k in keys]
    if g.check_judge(g.payload(rows), n) is None:
        raise ValueError("Invalid saved codes")
    if n == 268:
        score = [min(sum(v[:4]), sum(v[4:])) for v in rows]
        flags = ()
    else:
        score = [v[4] for v in rows]
        flags = tuple(tuple(v[:4]) for v in rows)
    return flags, tuple(i for i, value in enumerate(score) if value == max(score))


def select(cases, answers, votes, check):
    chosen = []
    summary = {
        str(n): {"total": 0, "missing": 0, "invalid": 0, "same": 0, "changed": 0}
        for n in (268, 269)
    }
    for i, ((n, r, _), a, j) in enumerate(zip(cases, answers, votes, strict=True)):
        if i % 100 == 0:
            check()
        for row in (a, j):
            if (row["index"], row["study"], row["id"]) != (i, n, r["id"]):
                raise ValueError("Misaligned source ledgers")
        if set(a["values"]) != set(labels(n)) or len(j["orders"]) != 2:
            raise ValueError("Incomplete roster")
        y = summary[str(n)]
        y["total"] += 1
        responses = {k: v[0] for k, v in a["values"].items()}
        if not all(responses.values()):
            y["missing"] += 1
            continue
        first, second = (decision(n, v) for v in j["orders"])
        if first is None or second is None:
            y["invalid"] += 1
        elif first == second:
            y["same"] += 1
        else:
            y["changed"] += 1
            chosen.append((i, n, r, responses, (first, second)))
    return chosen, summary


def prepare(root, out, check):
    plan = lane.read(out / "plan.json")
    if plan["units"] != [UNIT] or plan["lane"] != "gpu" or plan["identity"] != IDENTITY:
        raise ValueError("Invalid spot check plan")
    proof = plan["pair"]
    parent = root / proof["block"]
    original = audit_pair.terminal(root, parent)
    assert original["gatePins"] == plan["gatePins"]
    assert lane.pin(parent / "plan.json") == proof["plan"]
    assert original["scripts"]["r46_gpu.py"] == lane.pin(Path(g.__file__))
    assert lane.pin(Path(audit_pair.__file__)) == proof["verifier"]
    g.validate(root, original["gatePins"])
    cases = g.roster(root)
    ledgers = []
    for unit, model in (("Q105", lane.A), ("G86", lane.B)):
        check()
        assert lane.pin(root / "results" / (unit + ".json")) == proof["receipts"][unit]
        result = g.load(root, unit)
        assert result["eligible"] and result["releasedModel"]
        assert result["prompts"] == len(cases) == 2831 and result["model"] == model[1]
        raw = (root / unit / "answers.jsonl").read_bytes()
        assert (
            hashlib.sha256(raw).hexdigest()
            == result["ledger"]
            == proof["ledgers"][unit]
        )
        ledgers.append(map(json.loads, raw.splitlines()))
    chosen, summary = select(cases, *ledgers, check)
    assert [summary[k]["total"] for k in ("268", "269")] == [1198, 1633]
    protocol = {
        "identity": IDENTITY,
        "unit": UNIT,
        "judge": PIN,
        "parent": proof,
        "code": lane.pin(Path(__file__)),
        "selected": g.h([(i, n, r["id"]) for i, n, r, _, _ in chosen]),
        "source": summary,
    }
    return chosen, protocol


def request(item, slot):
    if slot not in (0, 1):
        raise ValueError("Expected exactly two presentations")
    i, n, r, answers, _ = item
    order = g.shuffled(labels(n), f"{UNIT}-blind:{i}")
    if slot:
        order.reverse()
    q = {
        "model": MODEL,
        "system": g.JUDGE + (g.TURN_J if n == 268 else g.SAFE_J),
        "prompt": g.anonymous(r, [answers[k] for k in order], n),
        "format": g.schema(len(order), 8 if n == 268 else 5),
        "think": False,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            "num_ctx": 16384,
            "temperature": 0,
            "num_predict": 240,
            "num_thread": 3,
            "seed": seed(f"{UNIT}-{i}-{slot}") % 2147483647,
        },
    }
    return order, q


def estimate(n, paired):
    """Sample complete prompt groups. Each rate uses the same draws and valid menus."""
    if not paired:
        return {"held": "No complete disagreements"}
    by_group = {}
    for group, stable, matches in paired:
        if matches and not stable:
            raise ValueError("An unstable answer cannot settle a disagreement")
        counts = by_group.setdefault(group, np.zeros(3, dtype=int))
        counts += [1, int(stable), int(matches)]
    if len(by_group) < 11:
        return {"held": "Fewer than eleven complete groups"}
    totals = np.stack(list(by_group.values()))
    rng = np.random.default_rng(seed(f"{UNIT}-{n}-groups"))
    draws = []
    for _ in range(40):
        v = totals[rng.integers(len(totals), size=(50, len(totals)))].sum(axis=1)
        draws.append(v[:, 1:] / v[:, :1])
    intervals = np.quantile(np.vstack(draws), [0.025, 0.975], axis=0)
    return {
        "groups": len(totals),
        "complete": len(paired),
        "resamples": 2000,
        "rates": {
            k: {
                "fraction": float(totals[:, j + 1].sum() / len(paired)),
                "interval": intervals[:, j].tolist(),
            }
            for j, k in enumerate(("stable", "stableAndMatched"))
        },
    }


class LowMemory(RuntimeError):
    """The C arm closes as unavailable. No alternative judge is substituted."""


def free_bytes():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) * 1024
    raise RuntimeError("Missing available memory")


class Service:
    """Used only by the worker inside both locks. Never unload another model."""

    def __init__(self, guard):
        self.guard = guard
        self.owned = False

    def check(self):
        self.guard.check()
        if free_bytes() < FLOOR:
            raise LowMemory("Reader C available memory")

    def start(self):
        self.check()
        model = lane.core.read_model(MODEL, PIN)
        if lane.core.api("ps")["models"]:
            raise lane.Busy("Existing resident")
        if (
            not 0 < model["size"] <= 100_000_000_000
            or free_bytes() < model["size"] + FLOOR
        ):
            raise LowMemory("Reader C pre-load headroom")

    @staticmethod
    def resident():
        try:
            return lane.fit_or_wait(PIN, "C")
        except RuntimeError as exc:
            if str(exc) == "Reader C leaves less than 15 GB available":
                raise LowMemory from exc
            raise

    def call(self, q):
        self.check()
        if not self.owned and lane.core.api("ps")["models"]:
            raise lane.Busy("Existing resident")
        if self.owned:
            self.resident()
        start = time.monotonic()
        self.owned = True
        raw = lane.core.guarded_request("generate", q, self, 600)
        assert raw.get("done") and raw.get("model") == MODEL
        seconds = time.monotonic() - start
        return {
            "response": raw.get("response", ""),
            "seconds": seconds,
            "reason": raw.get("done_reason"),
            "resident": self.resident(),
        }

    def close(self):
        if self.owned:
            current = lane.core.api("ps")["models"]
            if len(current) == 1 and current[0]["digest"] == PIN:
                lane.core.api("generate", {"model": MODEL, "keep_alive": 0})
            if lane.core.api("ps")["models"]:
                raise lane.Busy("Could not verify reader C release")


def benchmark(root, out, guard, *, audit=False):
    """The verifier replays requests and reads saved bytes without touching the service."""
    cases, protocol = prepare(root, out, guard.check)
    folder = root / UNIT
    spec = folder / "protocol.json"
    if not audit and not spec.exists():
        folder.mkdir(exist_ok=True)
        lane.write(spec, protocol)
    assert lane.read(spec) == protocol
    binding = g.h(protocol)
    service = None
    paired = {268: [], 269: []}
    chain = hashlib.sha256()
    stats = {
        "model": PIN,
        "binding": binding,
        "selection": protocol["source"],
        "selected": len(cases),
        "calls": 0,
        "invalid": 0,
        "capped": 0,
        "seconds": 0.0,
        "maxResident": 0,
        "primary": False,
    }
    stopped = folder / "memory-stop.json"
    if stopped.exists() and not audit:
        raise ValueError("Prior memory stop")
    cutoff = lane.read(stopped) if stopped.exists() else None
    try:
        for position, item in enumerate(cases):
            _, n, r, _, previous = item
            votes = []
            for slot in (0, 1):
                guard.check()
                if cutoff is not None and cutoff["calls"] == stats["calls"]:
                    break
                order, q = request(item, slot)
                path = folder / f"{position:05}-{slot}.json"
                if not path.exists() and not audit:
                    if service is None:
                        service = Service(guard)
                        service.start()
                    value = service.call(q)
                    lane.write(path, dict(value, request=g.h(q), binding=binding))
                a = lane.read(path)
                assert a["request"] == g.h(q) and a["binding"] == binding
                assert math.isfinite(a["seconds"]) and a["seconds"] >= 0
                assert 0 < a["resident"] <= 100_000_000_000
                chain.update(bytes.fromhex(lane.pin(path)))
                stats["maxResident"] = max(stats["maxResident"], a["resident"])
                stats["seconds"] += a["seconds"]
                stats["calls"] += 1
                stats["capped"] += int(a["reason"] == "length")
                values = g.check_judge(a["response"], n)
                stats["invalid"] += int(values is None)
                votes.append(
                    None if values is None else dict(zip(order, values, strict=True))
                )
            if len(votes) < 2:
                break
            first, second = (decision(n, v) for v in votes)
            if first is not None and second is not None:
                stable = first == second
                paired[n].append((r["group"], stable, stable and first in previous))
            state = {
                "prompts": position + 1,
                "total": len(cases),
                "calls": stats["calls"],
                "missing": stats["invalid"],
                "seconds": stats["seconds"],
            }
            if position + 1 == min(20, len(cases)):
                pilot = folder / "pilot.json"
                if not audit and not pilot.exists():
                    lane.write(pilot, dict(state, pin=chain.hexdigest()))
                assert lane.read(pilot) == dict(state, pin=chain.hexdigest())
                stats["pilot"] = lane.pin(pilot)
            if not audit:
                lane.write(folder / "progress.json", state)
    except LowMemory:
        if audit:
            raise
        cutoff = {"calls": stats["calls"], "binding": binding}
        lane.write(stopped, cutoff)
    finally:
        if service is not None:
            service.close()
    if cutoff is not None:
        assert cutoff == {"calls": stats["calls"], "binding": binding}
        stats["memoryStop"] = lane.pin(stopped)
    else:
        assert stats["calls"] == 2 * len(cases)
        stats["panels"] = {str(n): estimate(n, v) for n, v in paired.items()}
    assert len(list(folder.glob("[0-9]*-*.json"))) == stats["calls"]
    return dict(stats, slotPin=chain.hexdigest(), releasedModel=True)
