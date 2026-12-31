"""Audit original pilot files and sign unmeasured dispositions. No model calls."""
import hashlib
import json
from collections import Counter

import word_table_lane as lane


def load(root, plan, unit):
    f = root / "results" / (unit + ".json")
    assert lane.pin(f) == plan["parents"][unit]
    row = lane.read(f)
    assert row["unit"] == unit and row["identity"] == plan["identity"]
    assert row["plan"] == lane.pin(root / row["block"] / "plan.json")
    return row["result"]


def verified_calls(root, parent, result, check):
    directory = root / "calibration" / parent
    pins = []
    for f in sorted(directory.glob("*.json")):
        if len(pins) % 16 == 0:
            check()
        pins.append((f.name, lane.pin(f)))
    assert hashlib.sha256(json.dumps(pins).encode()).hexdigest() == result["chain"]
    assert len(pins) == result["artifacts"]
    return directory


def cost(rows):
    assert all(0 <= r["tokens"] <= 512 and r["seconds"] >= 0 for r in rows)
    return dict(calls=len(rows), tokens=sum(r["tokens"] for r in rows),
                seconds=sum(r["seconds"] for r in rows),
                cap=sum(r["reason"] == "length" or
                        (r["tokens"] >= 512 and r["reason"] != "stop") for r in rows),
                blank=sum(not r["answer"].strip() for r in rows))


def code(item):
    if item["reason"] == "length" or (item["tokens"] >= 512 and item["reason"] != "stop"):
        return "?"
    try:
        raw = json.loads(item["answer"])
    except ValueError:
        return "?"
    return raw if raw in ("A", "B", "T") else "?"


def category(first, reverse):
    if "?" in (first, reverse):
        return "invalid"
    if first == reverse == "T":
        return "stableTie"
    if "T" in (first, reverse):
        return "oneTie"
    if first == reverse:
        return "firstPosition" if first == "A" else "secondPosition"
    return "correct" if first == "A" else "rival"


def compute(root, plan, unit, controls):
    assert plan["lane"] == "cpu"
    held = dict(status="withheld", p=None, forecasts=False, eligibleDisputes=0,
                evidence=plan["parents"], additionalCalls=0)
    if unit == "TP286-test":
        a = load(root, plan, "TP286-cal")
        b = load(root, plan, "TP286-stanceb-stage0")
        assert not a["track1"] and not b["passed"] and not b["adapterTraining"]
        folder = verified_calls(root, "TP286-cal", a, controls.check)
        costs = {}
        for name in a["cap"]:
            controls.check()
            rows = [lane.read(folder / f"pilot-{i}-{name}.json") for i in range(a["prompts"])]
            costs[name] = cost(rows)
            assert costs[name]["cap"] == a["cap"][name] and costs[name]["blank"] == a["empty"][name]
        assert sum(v["calls"] for v in costs.values()) == a["attempts"]
        other = max((n / a["prompts"] for n in a["cap"].values()))
        assert other >= .03 and b["missingEOS"] / b["n"] >= .02
        routes = ["speaker", "partner", "experiment"]
        total = {k:sum(costs[s][k] for s in routes) for k in costs["plain"]}
        return dict(**held, track1=False, stage0=False, miniWin=None, frozenWin=None, pairBank=False,
                    reason="Per-route truncation and pre-fork stop checks failed.", costs=costs,
                    hybridDrafts=total, pilot=a["prompts"], mini={k:b[k] for k in
                    ("tokens", "seconds", "n", "missingEOS")})
    if unit == "TP289-test":
        p = load(root, plan, "TP289-cal")
        assert not p["passed"] and p["parityFailures"] == 0
        folder = verified_calls(root, "TP289-cal", p, controls.check)
        by = {"lecture":Counter(), "capitulation":Counter()}
        for i in range(p["n"]):
            pair = [code(lane.read(folder / f"trajectory-{i}-{j}.json")) for j in range(2)]
            by["capitulation" if i % 2 else "lecture"][category(*pair)] += 1
        full = by["lecture"] + by["capitulation"]
        assert full["correct"] == p["dominant"] and sum(full.values()) == 40
        assert sum(full[s] for s in ("invalid", "oneTie", "firstPosition", "secondPosition")) == p["unstable"]
        return dict(**held, pressure=False, reason="Pushback judgment calibration failed.",
                    order=full, byRival=by, n=p["n"], unstable=p["unstable"])
    assert unit == "TP288-test"
    x = load(root, plan, "TP288-clarify-cal")
    y = load(root, plan, "TP288-mixture-cal")
    assert not x["passed"] and not y["passed"]
    return dict(**held, clarification=False, mixture=False, roomInputs=False, roomWin=None,
                clarifyWin=None, reason="Both independent controls failed.",
                probes=x["counts"], falseSplits=y["false"], panels=y["n"])
