"""Bind the original released TP88 calculation and restore its saved AUC rows."""

import hashlib
import json

import numpy as np
from word_table_lane import pin, read

CARD = "TP88-discrimination"
ORIGINAL = "d04f23983dc310d7940a3ad1c3cda7c45fe16814878bba761d94718e0deefc51"
COUNTS = {"ed": 1001, "envent": 460}


def register(day):
    old = day / (CARD + "-a")
    ctl = day / (CARD + "-admission")
    original = pin(day / (CARD + "-plan.json"))
    proof = read(old / "exit-verification.json")
    owner = read(old / "owner.json")["native"]
    if (
        original != ORIGINAL
        or read(ctl / "armed.json")["plan"] != original
        or not all(
            proof.get(k) is True
            for k in (
                "nativeExited",
                "releaseMatches",
                "localLeaseAbsent",
                "sharedLeaseAbsent",
            )
        )
        or read(old / "released.json")["native"] != owner
        or (owner["pid"], owner["created_ticks"]) != (374968, 134404015014916161)
        or not read(old / "failed.json")["reason"].startswith("Resource gate:")
    ):
        raise ValueError("Expected the original released TP88 memory stop")
    names = {
        f"a-{source}-{i:04d}.json" for source, n in COUNTS.items() for i in range(n)
    }
    metadata = {
        "input.json",
        "owner.json",
        "released.json",
        "failed.json",
        "exit-verification.json",
        "progress.json",
    }
    if {p.name for p in old.iterdir()} != names | metadata:
        raise ValueError("Saved TP88 first-build prefix differs")
    return {
        "originalPlan": original,
        "observerStop": pin(ctl / "stopped.json"),
        "savedRows": {k: pin(old / k) for k in sorted(names)},
        "originalMetadata": {k: pin(old / k) for k in sorted(metadata)},
    }


def load_prefix(day, plan, source, check):
    old = day / (CARD + "-a")
    if (
        pin(day / (CARD + "-plan.json")) != plan["originalPlan"]
        or pin(day / (CARD + "-admission/stopped.json")) != plan["observerStop"]
        or any(pin(old / k) != v for k, v in plan["originalMetadata"].items())
        or read(old / "input.json") != source
    ):
        raise ValueError("Stopped inputs, release or registration changed")
    result = {}
    for key, size in COUNTS.items():
        result[key] = {}
        for i in range(size):
            if i % 64 == 0:
                check()
            name = f"a-{key}-{i:04d}.json"
            raw = (old / name).read_bytes()
            if hashlib.sha256(raw).hexdigest() != plan["savedRows"][name]:
                raise ValueError("Stored orientation differs from the registered bytes")
            result[key][i - 1] = {
                k: np.asarray(v, dtype=float) for k, v in json.loads(raw).items()
            }
    return result
