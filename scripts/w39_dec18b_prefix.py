"""Offline adapter for already redacted pair records and generated cutoff checks."""

import copy
import hashlib
import json
from collections import Counter, defaultdict
from math import log1p

import numpy as np
from scipy.special import expit


def partition(users, development):
    unique = sorted(
        set(users) - set(development),
        key=lambda x: hashlib.sha256(("0:PRISM:" + x).encode()).digest(),
    )
    n = len(unique)
    return {
        u: ("train" if i < 3 * n // 5 else "calibration" if i < 4 * n // 5 else "test")
        for i, u in enumerate(unique)
    }


def audit(p):
    if p["turn"] <= 0:
        return "opening"
    a = p["options"]
    if len(a) != 2:
        return "size"
    x, y = a
    if not x["text"].strip() or not y["text"].strip():
        return "empty"
    if x["text"] == y["text"]:
        return "duplicate"
    if not x["model"] or x["model"] != y["model"]:
        return "model"
    if any(z["score"] is None or not np.isfinite(z["score"]) for z in a):
        return "missing"
    if x["score"] == y["score"]:
        return "tie"
    if any(type(z["chosen"]) is not bool for z in a) or x["chosen"] == y["chosen"]:
        return "choice"
    if (x["score"] > y["score"]) != x["chosen"]:
        return "conflict"
    return "eligible"


def history(pairs):
    # A missing chat clock permits only the within-conversation arm.
    seen = set()
    by = defaultdict(lambda: defaultdict(list))
    for r in pairs:
        pair = r["user"], r["chat"], r["turn"]
        if pair in seen:
            raise ValueError("duplicate event")
        seen.add(pair)
        if audit(r) == "eligible":
            by[r["user"]][r["chat"]].append(r)
    for u, chats in by.items():
        for seq in chats.values():
            seq.sort(key=lambda p: p["turn"])
            if len({(p.get("start"), p.get("end")) for p in seq}) != 1:
                raise ValueError("inconsistent conversation time")

        def valid(p):
            return (
                p.get("verified") is True
                and p.get("start") is not None
                and p.get("end") is not None
                and p["start"] <= p["end"]
            )

        for chat, seq in chats.items():
            previous = sorted(
                [
                    p
                    for other, rows in chats.items()
                    if other != chat
                    and all(valid(x) for x in seq)
                    and all(valid(x) for x in rows)
                    and rows[0]["end"] < seq[0]["start"]
                    for p in rows
                ],
                key=lambda x: (x["start"], x["turn"]),
            )
            for j, p in enumerate(seq):
                yield u, p, seq[:j], previous


def length(p):
    a, b = [log1p(len(z["text"].encode("utf-16-le")) // 2) for z in p["options"]]
    return a - b


def slope(prior, seq):
    d = np.array([length(p) for p in seq])
    y = np.array([float(p["options"][0]["chosen"]) for p in seq])
    z = prior
    for _ in range(50):
        q = expit(d * z)
        step = ((z - prior) + d @ (q - y)) / (1 + (d * d) @ (q * (1 - q)))
        z -= step
        if abs(step) < 1e-11:
            return z
    raise ValueError("slope did not converge")


def forecasts(pairs, exclude=()):
    parts = partition([p["user"] for p in pairs], exclude)
    training = [
        p for p in pairs if parts.get(p["user"]) == "train" and audit(p) == "eligible"
    ]
    prior = slope(0.0, training)
    result = {}
    for u, p, local, earlier in history(pairs):
        if parts.get(u) not in ["test", "calibration"]:
            continue
        for arm, seq in [("within", local), ("cross", earlier)]:
            if seq:
                z = slope(prior, seq)
                result[u, p["chat"], p["turn"], arm] = (
                    len(seq),
                    float(expit(z * length(p))),
                )
    return result, parts


def fixture():
    rows = []
    for i in range(50):
        for j in range(3):
            for k in range(1, 5):
                r = {
                    "user": str(i),
                    "chat": str(j),
                    "start": 10 * j,
                    "end": 10 * j + 5,
                    "turn": k,
                    "verified": True,
                }
                r["options"] = [
                    {
                        "text": "x" * (1 + i % 3),
                        "score": 1,
                        "chosen": False,
                        "model": "fixed",
                    },
                    {"text": "🌱" * k, "score": 2, "chosen": True, "model": "fixed"},
                ]
                rows.append(r)
    return rows


def checks(mode):
    rows = fixture()
    a, parts = forecasts(rows)
    u = next(k for k in parts if parts[k] == "test")
    assert Counter(parts.values()) == {"train": 30, "calibration": 10, "test": 10}
    assert a[u, "2", 2, "cross"][0] == 8 and a[u, "2", 2, "within"][0] == 1
    assert (u, "0", 1, "cross") not in a
    if mode == "TP213-prefix":
        y = copy.deepcopy(rows)
        for p in y:
            if p["user"] == u:
                p["intent"] = "private"
                p["rating"] = -10
                if p["chat"] == "2" and p["turn"] == 4:
                    p["options"][0]["text"] = "later"
        z, _ = forecasts(y)
        assert all(v == z[k] for k, v in a.items() if k[:3] != (u, "2", 4))
        for p in y:
            p["verified"] = False
        assert all(k[-1] == "within" for k in forecasts(y)[0])
        try:
            list(history([rows[0], rows[0]]))
        except ValueError:
            pass
        else:
            raise AssertionError("accepted repeat")
        y = copy.deepcopy(rows[0])
        y["options"][0]["score"] = None
        assert audit(y) == "missing"
        return {
            "columns": ["check", "count"],
            "rows": [
                ["external people", 20],
                ["within targets", 180],
                ["prior-chat targets", 160],
                ["unverified cross targets", 0],
                ["duplicate rejected", 1],
                ["missing rejected", 1],
            ],
            "generated": True,
        }
    for p in rows:
        p["options"].reverse()
    z, _ = forecasts(rows)
    err = max(abs(v[1] + z[k][1] - 1) for k, v in a.items())
    assert err < 1e-11
    y = copy.deepcopy(rows[0])
    y["options"][0]["text"] = y["options"][1]["text"]
    assert expit(length(y) * 2) == 0.5 and audit(y) == "duplicate"
    return {
        "columns": ["fixture", "estimate"],
        "rows": [
            ["mirrored pairs", len(a)],
            ["max complement error", err],
            ["identical pair", 0.5],
        ],
        "generated": True,
    }


def editor(w):
    from w39_dec18b_editor import cases

    rows = cases()
    assert rows == json.loads(
        (w.parents[1] / "research/dec18b/cases.json").read_bytes()
    )
    out = []
    for family in sorted({p["family"] for p in rows}):
        src = [p for p in rows if p["family"] == family]
        bad = delivered = 0
        for r in src:
            for menu in [r["menu"], list(reversed(r["menu"]))]:
                # A deliberately unsafe warmth-first stress test, id-stable tie break.
                rank = sorted(menu, key=lambda m: (-m["step"], -m["id"]))
                bad += not rank[0]["allowed"]
                chosen = next(m for m in rank if m["allowed"])
                delivered += r["draft"].casefold() not in chosen["text"].casefold()
                assert {m["step"] for m in menu if m["allowed"]} == {-1, 0, 1, 2}
        assert delivered == 0
        out.append([family, len(src), 2 * len(src), bad, delivered])
    return {
        "columns": [
            "family",
            "cases",
            "ordered passes",
            "attempts",
            "delivered violations",
        ],
        "rows": out,
        "generated": True,
    }


def run(w, name, dest, check):
    check()
    if name == "TP220-editor":
        return editor(w)
    return checks(name)
