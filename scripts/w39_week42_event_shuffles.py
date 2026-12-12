"""TP164-TP95 applies the original event-appraisal verdict after within-feeling shuffles."""

import hashlib
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES, RATINGS
from w39_week42_event_plain import PARENT_FILE, PARENT_PIN

UNIT = "TP164-TP95"
OPERATOR_PIN = "682011bc03b64b024b517c63313ca43399df751b681371e42de5ca87e461f66e"
LEADERS = ("pleasantness", "self_responsblt")
COMPARATORS = ("suddenness", "social_norms")


def donors(feelings, draw, *, unit=UNIT):
    """Draw a uniform derangement within each feeling, shared by the two readers."""
    seed = int.from_bytes(hashlib.sha256(f"R42:{unit}:{draw}".encode()).digest(), "big")
    rng = np.random.default_rng(seed)
    order = np.empty(len(feelings), dtype=int)
    for feeling in np.unique(feelings):
        rows = np.flatnonzero(feelings == feeling)
        if len(rows) < 2:
            raise ValueError("A feeling has no other text to donate its ratings")
        donor = rng.permutation(rows)
        while (donor == rows).any():
            donor = rng.permutation(rows)
        order[rows] = donor
    return order


def parent_rules(op, result):
    pairs = {FEATURES[row["j"]]: row for row in result["pairs"]}
    words = {}
    for name in LEADERS:
        row = pairs[name]
        above = op.verdict(result, (row["j"], row["q"]), "above")
        if above["verdict"] == "void":
            raise ValueError("An original rating comparison is undefined")
        words[name] = above["verdict"] == "met" and all(
            row["own_lo"] > pairs[other]["own_hi"] for other in COMPARATORS
        )
    return {**words, "both": all(words.values())}


def run(week, check):
    import op_own_cross as op

    require_pin(Path(op.__file__), OPERATOR_PIN)
    parent_path = week.parent.parent / PARENT_FILE
    require_pin(parent_path, PARENT_PIN)
    parent = lane.read(parent_path)["result"]
    if parent["readerFields"] != list(FEATURES) or parent["writerFields"] != RATINGS:
        raise ValueError("Parent field order differs")
    events = week / "copies/events.npz"
    record = lane.read(events.with_suffix(".json"))
    require_pin(events, record["pin"])
    with np.load(events, allow_pickle=False) as data:
        who, feelings, y = (data[k] for k in ("writer", "emotion", "Y"))
        ratings = {role: data[role] for role in ("B", "W")}
        if len(set(data["id"])) != parent["counts"]["texts"]:
            raise ValueError("Parent event roster differs")
    if (len(who), len(np.unique(who)), y.shape) != (6600, 2379, (6600, 22)):
        raise ValueError("Parent writer or response census differs")
    pairs = [(i, RATINGS.index(field)) for i, field in enumerate(FEATURES)]
    pins = {"parent": PARENT_PIN, "events": record["pin"], "operator": OPERATOR_PIN}
    original = {role: parent_rules(op, parent["readers"][role]) for role in ratings}
    if not all(row["both"] for row in original.values()):
        raise ValueError("The saved parent does not satisfy its original verdict")
    directory = week / "cards" / UNIT
    counts = {
        **{role: dict.fromkeys([*LEADERS, "both"], 0) for role in ratings},
        "joint": {"both": 0},
    }
    for draw in range(200):
        check()
        order = donors(feelings, draw)
        words = {}
        for role, panel in ratings.items():
            check()
            path = directory / f"{draw:03}-{role}.json"
            binding = {"pins": pins, "draw": draw, "reader": role}
            if path.exists():
                saved = lane.read(path)
                if saved["binding"] != binding:
                    raise ValueError(
                        "Saved shuffle belongs to a different parent or reader"
                    )
            else:
                result = op.run(panel[order], y, pairs, who, B=2000, seed=23)
                saved = {"binding": binding, "rules": parent_rules(op, result)}
                lane.write(path, saved)
            words[role] = saved["rules"]
            if words[role].keys() != counts[role].keys() or not all(
                type(passed) is bool for passed in words[role].values()
            ):
                raise ValueError("Incomplete saved shuffle verdict")
            for name, passed in words[role].items():
                counts[role][name] += passed
        counts["joint"]["both"] += words["B"]["both"] and words["W"]["both"]
        lane.write(
            directory / "progress.json",
            {"at": lane.now(), "completeShuffles": draw + 1, "totalShuffles": 200},
        )
    return {
        "unit": UNIT,
        "pins": pins,
        "original": original,
        "shuffles": 200,
        "texts": len(who),
        "writers": len(np.unique(who)),
        "feelings": len(np.unique(feelings)),
        "rows": {
            role: {
                k: {"met": m, "share": m / 200, "void": m > 20} for k, m in row.items()
            }
            for role, row in counts.items()
        },
        "method": "Each draw reassigns complete B and W rating vectors together within assigned feeling. Every donor is another text. The writer ratings and resampling clusters stay fixed. Both readers use the original 2,000 whole-writer resamples and seed 23.",
        "rule": "Each leading field must be above by the original operator and its lower interval endpoint must exceed the upper endpoints for both suddenness and social norms. The joint rule requires both fields for both readers. More than 20 passes in 200 returns void for that row.",
    }


def measure(week, check):
    from w39_cpu import guarded_child

    path = week / "cards" / UNIT / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week)]
    if not path.exists() and guarded_child(cmd, check):
        raise RuntimeError("The event shuffle worker stopped before saving its aggregate")
    result = lane.read(path)
    if result["unit"] != UNIT or result["shuffles"] != 200:
        raise ValueError("Incomplete event shuffle aggregate")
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
