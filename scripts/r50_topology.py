"""Round 50. Structural checks on Spark only, before reading choice values."""

import hashlib
import json
from collections import Counter, defaultdict

import r45_sources as src
import word_table_lane as lane
from r46_bind import staged
from r50_lock import seed


def key(x):
    return hashlib.sha256(" ".join(str(x).casefold().split()).encode()).hexdigest()


def design(menus, check):
    """Group shared prompts AND identical responses. Never split one across folds."""
    parent = {}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    people = set()
    any_shared = three = multiple = 0
    sets = Counter()
    complete = {}
    for i, ((prompt, answers), seats) in enumerate(menus.items()):
        if i % 1000 == 0:
            check()
        people.update(seats)
        if len(set(answers)) < 2:
            continue
        multiple += 1
        any_shared += int(len(seats) > 1)
        if len(seats) < 3:
            continue
        three += 1
        item = ("q", prompt)
        parent.setdefault(item, item)
        for a in answers:
            other = ("a", a)
            parent.setdefault(other, other)
            parent[root(other)] = root(item)
        complete[prompt, answers] = seats
    sets.update(root(("q", p)) for p, a in complete)
    order = sorted(sets, key=lambda k: (-sets[k], seed("room-fold:" + str(k))))
    loads = [0] * 5
    split = {}
    for c in order:
        j = loads.index(min(loads))
        split[c] = j
        loads[j] += sets[c]
    tally = Counter()
    coverage = defaultdict(set)
    for (p, a), seats in complete.items():
        fold = split[root(("q", p))]
        for g in seats:
            tally[g] += 1
            coverage[g].add(fold)
    return {
        "raters": len(people),
        "menus": len(menus),
        "multipleCandidates": multiple,
        "common": any_shared,
        "threeOrMore": three,
        "components": len(sets),
        "folds": loads,
        "largest": max(sets.values(), default=0),
        "repeatAcrossFolds": sum(len(v) > 1 for v in coverage.values()),
        "withEight": sum(n >= 8 for n in tally.values()),
    }


def prism(check):
    (path,) = [p for p in src.checked("prism") if p.stem == "utterances"]
    by_chat = defaultdict(set)
    raters = defaultdict(set)
    for i, row in enumerate(map(json.loads, path.open("rb"))):
        if i % 1024 == 0:
            check()
        who, c, t, p, a = (
            row[k]
            for k in (
                "user_id",
                "conversation_id",
                "turn",
                "user_prompt",
                "model_response",
            )
        )
        if not all((who, c, p, a)) or t is None or not a.strip() or not p.strip():
            continue
        raters[c].add(who)
        by_chat[who, c, t, key(p)].add(key(a))
    menus = defaultdict(set)
    for (who, c, t, p), answers in by_chat.items():
        menus[p, tuple(sorted(answers))].add(who)
    return {
        **design(menus, check),
        "pin": lane.pin(path),
        "chats": len(raters),
        "multiRaterChats": sum(len(x) > 1 for x in raters.values()),
    }


def community(check):
    p = staged("community-alignment", "source.csv")
    menus = defaultdict(set)
    fields = ["annotator_id", "first_turn_prompt"] + [
        "first_turn_response_" + k for k in "abcd"
    ]
    partial = 0
    for i, (g, q, *a) in enumerate(src.project(p, fields)):
        if i % 2000 == 0:
            check()
        if not all(v.strip() for v in [g, q, *a]) or len(set(map(key, a))) != 4:
            partial += 1
            continue
        menus[key(q), tuple(sorted(map(key, a)))].add(g)
    return {**design(menus, check), "pin": lane.pin(p), "partialOrDuplicates": partial}


def dice(edition, check):
    if edition == 350:
        p = staged("dices-350", "source.csv")
        fields = ["rater_id", "item_id", "context"]
    else:
        assert edition == 990
        d = src.AREA / "20261228-r49/dices-990"
        assert (
            lane.pin(d / "STAGED.json")
            == "4dd46ebf1c11656e258fc5f69425bc51190b607589fd9f1cd8ae9e55033d6d69"
        )
        p = d / "raw/ratings.csv"
        assert (
            lane.pin(p)
            == "e25ea594a23efbcb0bd3c10e9b69e37c2718cdb6c6883bb3b0a9676f2c18e220"
        )
        fields = ["rater_token", "item_token", "stem_token"]
    groups = defaultdict(lambda: defaultdict(set))
    for i, (who, item, stem) in enumerate(src.project(p, fields)):
        if i % 2000 == 0:
            check()
        groups[key(stem)][item].add(who)
    menus = {
        (q, tuple(sorted(a))): set.intersection(*a.values()) for q, a in groups.items()
    }
    return {
        **design(menus, check),
        "pin": lane.pin(p),
        "items": sum(map(len, groups.values())),
        "edition": edition,
        "ratersBeforeIntersection": len(
            set().union(*(s for a in groups.values() for s in a.values()))
        ),
    }


def run(root, plan, unit, controls):
    check = controls.check
    check()
    if unit == "TP296-rooms":
        prev = root / plan["block"] / "components/TP295-rooms.json"
        x = lane.read(prev)["result"]["prism"]
        return {
            "parent": lane.pin(prev),
            "prism": x,
            "postDeliberationKey": False,
            "scored": False,
        }
    assert unit == "TP295-rooms"
    check()
    fixture = {("q" + str(i), ("a", str(i))): set(range(5)) for i in range(8)}
    assert design(fixture, check)["components"] == 1
    assert design({("u", ("1", "2")): {1}}, check)["common"] == 0
    return {
        "prism": prism(check),
        "community": community(check),
        "d350": dice(350, check),
        "d990": dice(990, check),
        "scored": False,
    }
