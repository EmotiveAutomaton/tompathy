"""TP214 development replay for an already authorized, redacted projection.

No source discovery. A projection must preserve the full original conversation
order, including empty and rejected conversations, and all later model groups.
It may never contain the survey file. A separate intake must bind its provenance.
"""

from collections import Counter, defaultdict
from math import log

import numpy as np
from w39_dec18b_prefix import audit, history, length, partition, slope

EXPECTED = {
    "prefix people": 80,
    "later": 968,
    "duplicate": 16,
    "tie": 46,
    "eligible": 906,
    "targets": 520,
    "target chats": 267,
    "target people": 76,
    "depth two": 253,
}
LOSSES = {"pooled": 0.695025, "within": 0.696665}
PREFIX = 400


def reserve(records, blocked=()):
    """Split by person before inspecting votes. Never spend prior reservations."""
    if len(records) < PREFIX:
        raise ValueError("incomplete development prefix")
    seen = set()
    users = []
    for i, rec in enumerate(records):
        if (
            rec["ordinal"] != i
            or not rec["user"]
            or not rec["chat"]
            or rec["chat"] in seen
        ):
            raise ValueError("invalid source order or identity")
        seen.add(rec["chat"])
        users.append(rec["user"])
    development = set(users[:PREFIX])
    if development.intersection(blocked):
        raise ValueError("prefix overlaps a previous reservation")
    return development, partition(users, development | set(blocked))


def prefix_panel(records, blocked=()):
    development, _ = reserve(records, blocked)
    pairs = []
    reasons = Counter()
    for rec in records[:PREFIX]:
        turns = set()
        for row in rec["pairs"]:
            if (row["user"], row["chat"]) != (rec["user"], rec["chat"]) or row[
                "turn"
            ] in turns:
                raise ValueError("bad grouping")
            turns.add(row["turn"])
            reason = audit(row)
            if reason != "opening":
                reasons["later"] += 1
                reasons[reason] += 1
                if reason == "eligible":
                    pairs.append(row)
    return development, pairs, reasons


def person_replay(pairs, guard):
    """Fit on all OTHER prefix people. Adapt only within a strict earlier chat prefix."""
    people = defaultdict(list)
    targets = defaultdict(list)
    for user, p, local, _ in history(pairs):
        people[user].append(p)
        if local:
            targets[user].append((p, local))
    if len(people) < 2 or not targets:
        raise ValueError("no valid held comparison")
    macro = []
    counts = Counter()
    chats = set()
    for u, rows in targets.items():
        guard()
        pooled = slope(0.0, [p for v, group in people.items() if v != u for p in group])
        values = []
        for p, prior in rows:
            assert all(q["chat"] == p["chat"] and q["turn"] < p["turn"] for q in prior)
            sign = 1 if p["options"][0]["chosen"] else -1
            scores = np.array([pooled, slope(pooled, prior)]) * length(p) * sign
            values.append(np.logaddexp(0.0, -scores))
            counts["targets"] += 1
            counts["depth two"] += int(len(prior) >= 2)
            chats.add((u, p["chat"]))
        macro.append(np.mean(values, axis=0))
    counts["target people"] = len(targets)
    counts["target chats"] = len(chats)
    pooled, within = np.mean(macro, axis=0)
    return counts, {
        "pooled": float(pooled),
        "within": float(within),
        "chance": log(2.0),
    }


def replay(records, guard, blocked=()):
    users, pairs, counts = prefix_panel(records, blocked)
    numbers, losses = person_replay(pairs, guard)
    counts.update(numbers)
    counts["prefix people"] = len(users)
    differences = {k: counts[k] - v for k, v in EXPECTED.items() if counts[k] != v}
    errors = {k: losses[k] - v for k, v in LOSSES.items() if abs(losses[k] - v) > 1e-5}
    return {
        "counts": dict(counts),
        "loss": losses,
        "countsOff": differences,
        "lossOff": errors,
        "matched": not (differences or errors),
        "scope": "development prefix only",
    }


def selftest():
    # Two conversations per person. Equal UTF-16 length with unequal code point counts.
    def case(i):
        u = str(i // 2)
        pairs = [
            {
                "user": u,
                "chat": str(i),
                "turn": t,
                "options": [
                    {"text": "🌱", "model": "local", "chosen": True, "score": 3},
                    {"text": "AB", "model": "local", "chosen": False, "score": 1},
                ],
            }
            for t in [0, 1, 2, 3]
        ]
        return {"ordinal": i, "user": u, "chat": str(i), "pairs": pairs}

    rows = [case(i) for i in range(4)]
    check = lambda: None
    pairs = [p for rec in rows for p in rec["pairs"]]
    n, loss = person_replay(pairs, check)
    assert (n["targets"], n["depth two"], n["target people"]) == (8, 4, 2)
    assert loss["within"] == loss["pooled"] == loss["chance"]
    for p in pairs:
        p["options"][1]["text"] = "a longer alternative"
    _, first = person_replay(pairs, check)
    for p in pairs:
        p["options"].reverse()
    _, second = person_replay(pairs, check)
    assert max(abs(first[k] - second[k]) for k in first) < 1e-14
    assert first["within"] < first["pooled"] < first["chance"]
    full = [case(i) for i in range(PREFIX + 2)]
    full[-1]["user"] = full[0]["user"]
    # No later target should even be visited by the replay.
    full[-1]["pairs"] = None
    dev, split = reserve(full)
    assert dev.isdisjoint(split) and len(dev) == 200 and len(split) == 1
    assert len(prefix_panel(full)[1]) == 1200
    for broken, locked in [(full[1:], ()), (full, ["1"]), (full[: PREFIX - 1], ())]:
        try:
            reserve(broken, locked)
        except ValueError:
            continue
        raise AssertionError("bad projection accepted")
    return "TP214 fixture passed: UTF-16, held people, order, history depth, mirror, reservations"
