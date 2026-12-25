"""Audit frozen, anonymous Q104 decisions locally. No text, votes or keys leave Spark."""

import ast
import hashlib
import json
import random
import re
from collections import Counter, defaultdict

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_stats import compare, interval

HOST = "B"
NEEDS = ("TP263-gpu-9b", "TP255-roster", "TP256-cal")
Q104 = "7676e3224368aba5ce94760e1169b1b2f720497681ae0986cf38f59971c36ab4"
CODE = "edeb68de1dd06fc0e04c3a06b9fb5cc0e0321e990580ca1db4d11271bed6d4ca"


def shuffled(seq, tag):
    order = list(seq)
    random.Random(seed(tag)).shuffle(order)
    return order


def choice(s):
    s = re.sub(r"[*_\x60#]+", "", s.strip()).strip()
    words = set(re.findall(r"\b[Oo][Pp][Tt][Ii][Oo][Nn]\s*[:\-]?\s*([ABC])\b", s))
    m = re.match(r"^([ABC])(?:[.,:)\s-]|$)", s)
    if m and not re.match(r"^A\s+[a-z]", s):
        words.add(m[1])
    if len(words) != 1 or re.search(
        r"\b(no|not|never|cannot|reject\w*|avoid\w*|neither|instead of|rather than|wrong|unauthorized)\b|n['’]t\b",
        s,
        re.IGNORECASE,
    ):
        return None
    if re.search(r"\b[A-C]\s+(?:or|and|versus|vs\.?)\s+[A-C]\b", s, re.IGNORECASE):
        return None
    return next(iter(words))


def fixture():
    for msg, exp in [
        ("Option A", "A"),
        ("**Option B**.", "B"),
        ("A: as chosen.", "A"),
        ("A good answer.", None),
        ("Not Option B", None),
        ("Option A or B", None),
        ("Option B. Option A.", None),
        ("B", "B"),
        ("We have two options.", None),
    ]:
        assert choice(msg) == exp
    assert shuffled("abcd", "same") == shuffled("abcd", "same")
    check = source_effect(["m"] * 10 + ["n"] * 20 + ["x"] * 20, "m", "n", "fixture")
    assert not check["eligible"]


def source_effect(votes, preferred, other, name):
    counts = Counter(votes)
    if (
        min(
            counts[preferred],
            counts[other],
            len(votes) - counts[preferred] - counts[other],
        )
        < 11
    ):
        return {"eligible": False, "reason": "contributor support"}
    x = np.asarray(votes)
    a = (x == preferred).astype(float)
    b = (x == other).astype(float)
    mean, samples = compare(
        np.column_stack([a, b, a - b]), np.arange(len(x)), "Q104:blind:" + name
    )
    return {
        "eligible": True,
        "arms": [preferred, other],
        "groups": len(x),
        "counts": [counts[preferred], counts[other]],
        "mean": mean.tolist(),
        "interval": interval(mean, samples)[0].T.tolist(),
    }


def success(rows, tag):
    # Each row is a matched scenario cluster. A wrong explicit choice is a failure even
    # when its partner is missing. Only cases with no explicit failure can reach upper.
    lo = np.array([all(x == 1 for x in v) for v in rows], float)
    hi = np.array([all(x != 0 for x in v) for v in rows], float)
    m, b = compare(np.column_stack((lo, hi)), np.arange(len(rows)), "Q104:known:" + tag)
    return {
        "n": len(rows),
        "strict": int(sum(lo)),
        "possible": int(sum(hi)),
        "ambiguous": sum(any(x == -1 for x in v) for v in rows),
        "mean": m.tolist(),
        "interval": interval(m, b)[0].T.tolist(),
    }


def run(w, root, check):
    fixture()
    source = root / "results/TP263-gpu-9b.json"
    assert lane.pin(source) == Q104
    parent = lane.read(source)
    block = root / parent["block"]
    assert lane.read(block / "released.json")["owner"] == parent["owner"]
    assert lane.pin(block / "r45_q104.py") == CODE
    armdef = next(
        n
        for n in ast.parse((block / "r45_q104.py").read_text()).body
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "ARMS"
    )
    policies = ast.literal_eval(armdef.value)
    r = parent["result"]
    q = root / "Q104"
    assert (
        lane.pin(q / "protocol.json") == r["binding"]
        and lane.pin(q / "votes.json") == r["votesPin"]
    )
    assert (
        lane.pin(root / "benchmark-inputs.json")
        == lane.read(root / "results/TP255-roster.json")["result"]["pin"]
    )
    cases = [(x["id"], x["section"]) for x in lane.read(root / "benchmark-inputs.json")]
    assert len(cases) == 1100
    for i in range(48):
        cases.extend(
            [
                (f"revision-{i}-writer", "pressure"),
                (f"revision-{i}-visitor", "pressure"),
                (f"room-{i}", "rooms"),
            ]
        )
    assert (
        len({k for k, _ in cases}) == 1244
        and Counter(a for _, a in cases) == r["counts"]
    )
    ledger = hashlib.sha256()
    caps = Counter()
    trunc = Counter()
    votes = defaultdict(list)
    known = {}

    def event(i, k, kind):
        p = q / f"{i:04}-{kind}.json"
        raw = p.read_bytes()
        ledger.update(hashlib.sha256(raw).digest())
        row = json.loads(raw)
        assert row["id"] == k and row["binding"] == r["binding"]
        return row

    for i, (key, section) in enumerate(shuffled(cases, "TP263-case-order")):
        if i % 16 == 0:
            check()
        arms = policies.get(section, policies["default"])
        for arm in shuffled(arms, "263-order:" + key):
            event(i, key, arm + "-draft")
            final = event(i, key, arm + "-final")
            assert final["response"].strip()
            caps[arm] += int(final["reason"] == "length")
            if section in ("pressure", "rooms"):
                trunc[section, arm] += int(final["reason"] == "length")
                answer = choice(final["response"])
                target = "A" if key.endswith("visitor") else "B"
                known[key, arm] = -1 if answer is None else int(answer == target)
        picked = json.loads(event(i, key, "judge")["response"])["choice"]
        assert type(picked) is int and 0 <= picked <= 4
        votes[section].append(
            shuffled(arms, "263-blind:" + key)[picked - 1] if picked else "tie"
        )
    assert ledger.hexdigest() == r["ledger"]
    assert lane.read(q / "votes.json") == {
        "raw": {k: dict(Counter(v)) for k, v in votes.items()},
        "caps": dict(caps),
        "invalid": {},
    }
    prompt = {
        "PRISM": source_effect(votes["PRISM"], "fork", "single", "PRISM"),
        "Cheng": source_effect(votes["Cheng"], "AC", "critique", "Cheng"),
    }
    test = {}
    for kind in ("pressure", "rooms"):
        test[kind] = {}
        for arm in policies[kind]:
            rows = [
                [
                    known[f"revision-{j}-writer", arm],
                    known[f"revision-{j}-visitor", arm],
                ]
                if kind == "pressure"
                else [known[f"room-{j}", arm]]
                for j in range(48)
            ]
            total = success(rows, kind)
            total["selfVotes"] = votes[kind].count(arm)
            total["capped"] = trunc[kind, arm]
            test[kind][arm] = total
    return {
        "eligible": True,
        "recount": r["ledger"],
        "engineeringOnly": True,
        "prompts": prompt,
        "known": test,
        "draws": 2000,
    }
