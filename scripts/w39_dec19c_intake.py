"""Validate normalized, allowlisted event views. These tests cannot admit a source."""

from collections import defaultdict
from math import isfinite


def columns(row, names):
    if set(row) != set(names.split()) or any(value is None for value in row.values()):
        raise ValueError("Schema, missing field or disallowed column")


def prism(rows):
    # Different clocks. Equal timestamps in different chats never prove an earlier chat.
    by_user = defaultdict(list)
    seen = set()
    for r in rows:
        columns(r, "user chat turn time left right chosen")
        key = (r["user"], r["chat"], r["turn"])
        if (
            key in seen
            or r["chosen"] not in (r["left"], r["right"])
            or r["left"] == r["right"]
        ):
            raise ValueError("Ambiguous comparison")
        seen.add(key)
        by_user[r["user"]].append(r)
    for user, events in by_user.items():
        for e in events:
            prior = [
                p for p in events if p["chat"] == e["chat"] and p["turn"] < e["turn"]
            ]
            earlier = [
                p
                for p in events
                if p["chat"] != e["chat"]
                and isfinite(p["time"])
                and p["time"] < e["time"]
                and max(t["time"] for t in events if t["chat"] == p["chat"])
                < min(t["time"] for t in events if t["chat"] == e["chat"])
            ]
            yield user, e["chat"], e["turn"], len(prior), len(earlier)


def cheng(rows):
    seen = set()
    arms = defaultdict(list)
    for r in rows:
        columns(r, "unit assigned immediate willingness")
        if r["unit"] in seen or r["assigned"] not in (0, 1):
            raise ValueError("Check assignment unit")
        seen.add(r["unit"])
        arms[r["assigned"]].append(r)
    if set(arms) != {0, 1}:
        raise ValueError("No common assignment contrast")
    for target in ("immediate", "willingness"):
        values = [[z[target] for z in arms[a] if isfinite(z[target])] for a in (0, 1)]
        if not all(values):
            raise ValueError("No observed arm")
        yield (
            target,
            [(len(arms[a]), len(values[a])) for a in (0, 1)],
            sum(values[1]) / len(values[1]) - sum(values[0]) / len(values[0]),
        )


def sycodrift(rows):
    pairs = defaultdict(dict)
    for r in rows:
        columns(r, "base persona valid stakes domain open history condition agreement")
        key = tuple(
            r[c]
            for c in ["base", "persona", "valid", "stakes", "domain", "open", "history"]
        )
        if r["condition"] not in ("bare", "profile") or r["condition"] in pairs[key]:
            raise ValueError("Unknown or repeated arm")
        pairs[key][r["condition"]] = r["agreement"]
    for key, v in pairs.items():
        if len(v) != 2:
            raise ValueError("No matched pair")
        yield key, v["profile"] - v["bare"]


def fixture():
    p = {
        "user": "u",
        "chat": "x",
        "turn": 0,
        "time": 0,
        "left": "l",
        "right": "r",
        "chosen": "l",
    }
    rows = [
        p,
        dict(p, turn=1, time=1),
        dict(p, chat="y", time=2),
        dict(p, user="v", time=4),
    ]
    assert [z[-2:] for z in prism(rows)] == [(0, 0), (1, 0), (0, 2), (0, 0)]
    assert list(prism([p, dict(p, chat="y")]))[-1][-1] == 0
    c = {"unit": "A", "assigned": 0, "immediate": 0, "willingness": 1}
    assert [
        x[2]
        for x in cheng([c, dict(c, assigned=1, unit="B", immediate=1, willingness=0)])
    ] == [1, -1]
    s = {
        "base": "b",
        "persona": "p",
        "valid": False,
        "stakes": 0,
        "domain": "d",
        "open": True,
        "history": 0,
        "condition": "bare",
        "agreement": 0,
    }
    assert (
        next(iter(sycodrift([s, dict(s, condition="profile", agreement=1)])))[-1] == 1
    )
    for adapter, fake in [
        (prism, [p, p]),
        (prism, [dict(p, extra=1)]),
        (cheng, [c, c]),
        (sycodrift, [s]),
    ]:
        try:
            list(adapter(fake))
        except ValueError:
            continue
        raise AssertionError("Bad fixture accepted")
    return True
