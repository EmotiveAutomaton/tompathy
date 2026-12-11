"""TP168: the same event comparisons on two disjoint halves of original writers."""

import os
import sys
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_event_plain import fit

UNIT = "TP168-TP163-TP95"
PARENT_PIN = "e83b8df95dd9347b43ac6654a6363a2a629dba061b3c94b92b34d4aec62b9ceb"


def run(week, check):
    parent_path = week / "cards/TP163-TP95/result.json"
    require_pin(parent_path, PARENT_PIN)
    parent = lane.read(parent_path)
    if len(parent["pairs"]) != 4 or any(
        pair["rule"]["forClaim"] != "kept" for pair in parent["pairs"].values()
    ):
        raise ValueError("The original four kept comparisons are required")
    halves = {}
    for half in (0, 1):
        check()
        halves[str(half)] = fit(week, check, half=half)
        if halves[str(half)]["pins"] != parent["pins"]:
            raise ValueError("The writer-half inputs differ from the completed parent")
    changes = {}
    for name, original in parent["pairs"].items():
        form = original["registered"]
        left, right = [halves[str(h)]["pairs"][name] for h in (0, 1)]
        a, b = [p["forms"][form]["mean"]["lead_corrected"]["est"] for p in (left, right)]
        changes[name] = {
            "oppositeCorrectedLeadSigns": a * b < 0,
            "words": [p["rule"]["forClaim"] for p in (left, right)],
            "role": original["role"],
        }
    return {
        "unit": UNIT,
        "parentPin": PARENT_PIN,
        "halves": halves,
        "comparisons": changes,
        "membership": "Original writer keys sorted by SHA-256 of R42:half: plus the key; first floor(n/2) versus the remainder. Every report of a writer stays in her half.",
        "limit": "Keep the parent's source-calibrated margins and reliability. Responsibility remains descriptive. Halves reduce precision and do not create new independent source populations.",
    }


def measure(week, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / UNIT / "operator-result.json"
    if not dest.exists():
        cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week)]
        if guarded_child(cmd, check):
            raise RuntimeError("The writer-halves comparison stopped before saving")
    result = lane.read(dest)
    if result["unit"] != UNIT or result["parentPin"] != PARENT_PIN:
        raise ValueError("The saved halves belong to another parent")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    week = Path(sys.argv[1])
    use_operators(week)
    lane.write(
        week / "cards" / UNIT / "operator-result.json",
        run(week, lambda: check(week, Path(os.environ["W39_BLOCK_DIR"]))),
    )
