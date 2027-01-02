"""Build source-local training indices, never a model or a judge score."""

import csv
import hashlib
import json
import re
from collections import Counter

import word_table_lane as lane
from r45_sources import project
from r46_bind import key, staged
from r46_text import components
from r50_contest import require_teacher_split, subset
from r50_lock import seed
from r50_pilot import pilot

COLUMNS = (
    "first_turn_prompt",
    *("first_turn_response_" + x for x in "abcd"),
    "first_turn_preferred_response",
)


def signature(values):
    return hashlib.sha256(
        json.dumps(values, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def links(prompt, options):
    result = [("prompt", key(prompt)), ("template", key(re.sub(r"\d+", "#", prompt)))]
    if options:
        result.append(("menu", signature(sorted(map(key, options)))))
    return result


def reference(blob):
    # Read just the roster keys. Never decode stored votes or the answer key.
    starts = list(re.finditer(rb'(?<!\\)"([a-f0-9]{64})"\s*:\s*\{', blob))
    out = {}
    for i, m in enumerate(starts):
        row = blob[
            m.end() : starts[i + 1].start() if i + 1 < len(starts) else len(blob)
        ]

        def field(name, row=row):
            found = re.findall(
                rb'(?<!\\)"' + name + rb'"\s*:\s*("[a-zA-Z0-9]+"|-?\d+)', row
            )
            assert len(found) == 1
            return json.loads(found[0])

        slot = field(b"slot")
        opts = []
        if slot in ("Community", "PRISM"):
            match = re.search(rb'(?<!\\)"choices"\s*:\s*\[', row)
            assert match
            opts, _ = json.JSONDecoder().raw_decode(row[match.end() - 1 :].decode())
            assert len(opts) == (4 if slot == "Community" else 2) and all(
                isinstance(x, str) for x in opts
            )
        uid = m[1].decode()
        assert uid not in out
        out[uid] = (slot, field(b"cluster"), field(b"fold"), opts)
    return out


def scenario_groups(held):
    # Cheng S2 and S3 are separate studies. Their frozen cluster IDs are
    # distinct, even though both experiments have four scenario strata.
    groups = []
    for slot, size in (("S2", 4), ("S3", 116)):
        rows = [r for r in held if r["slot"] == slot]
        assert len(rows) == size
        ids = {r["scenario"] for r in rows}
        assert None not in ids and len(ids) == 4
        assert len({(r["scenario"], r["fold"]) for r in rows}) == 4
        groups.append(ids)
    assert groups[0].isdisjoint(groups[1])


def opened(root):
    old = root.parents[1] / "r49/dec30a/rosters"
    rec = lane.read(root / "results/TP294-bind.json")["result"]
    roster = root / "rosters/Q112-inputs.json"
    assert lane.pin(roster) == rec["roster"]
    inputs = lane.read(roster)
    for name, pin in rec["Q112"]["pins"].items():
        assert lane.pin(old / f"Q109-{name}.json") == pin
    assert inputs == lane.read(old / "Q109-inputs.json")
    refs = reference((old / "Q109-references.json").read_bytes())
    assert len(refs) == len(inputs) == 800 and set(refs) == {x["id"] for x in inputs}
    held = []
    banned = []
    excluded = set()
    for x in inputs:
        uid, p = x["id"], x["text"]
        slot, group, fold, opts = refs[uid]
        banned.append(links(p, opts))
        excluded.update(map(key, opts))
        held.append(
            {
                "id": uid,
                "slot": slot,
                "fold": fold,
                "component": "held-" + str(group),
                "promptHash": key(p),
                "scenario": group if slot in ("S2", "S3") else None,
            }
        )
    assert (
        len({r["component"] for r in held})
        == len({(r["component"], r["fold"]) for r in held})
        == 585
    )
    assert Counter(r["fold"] for r in held) == dict.fromkeys(range(5), 160)
    scenario_groups(held)
    audit = subset(held)
    assert len(set(audit)) == len(audit) == 320
    rec = lane.read(root / "results/TP295-bind.json")["result"]
    for name, label in (("Q113", "inputs"), ("Q113", "groups"), ("Q114", "inputs")):
        path = root / "rosters" / f"{name}-{label}.json"
        expected = rec[name]["pins"][label] if name == "Q113" else rec["roster"]
        assert lane.pin(path) == expected
        rows = lane.read(path)
        if label == "inputs":
            assert (
                len({x["id"] for x in rows})
                == len(rows)
                == (400 if name == "Q113" else 500)
            )
            banned.extend(links(x["text"], []) for x in rows)
        else:
            assert len(rows) == 400 and len({x["cluster"] for x in rows}) == 217
            assert len({(x["cluster"], x["fold"]) for x in rows}) == 217
            assert Counter(x["fold"] for x in rows) == dict.fromkeys(range(5), 80)
    banned.extend(links(p, []) for p in pilot())
    return held, banned, excluded, audit


def prepare(path, banned, excluded, check):
    csv.field_size_limit(64000000)
    entries = []
    joined = list(banned)
    seen = set()
    for i, (prompt, *fields) in enumerate(project(path, COLUMNS)):
        if i % 2048 == 0:
            check()
        opts = fields[:4]
        code = fields[-1].removeprefix("response_")
        if (
            not prompt.strip()
            or not all(x.strip() for x in opts)
            or code not in tuple("abcd")
        ):
            continue
        hashes = tuple(map(key, opts))
        if len(set(hashes)) != 4:
            continue
        menu = signature((key(prompt), hashes))
        if menu in seen:
            continue
        seen.add(menu)
        joined.append(links(prompt, opts))
        entries.append((i, key(prompt), hashes, "abcd".index(code), menu))
    check()
    groups = components(joined)
    blocked = set(groups[: len(banned)])
    component = groups[len(banned) :].tolist()
    blocked.update(
        g
        for g, e in zip(component, entries, strict=True)
        if excluded.intersection(e[2])
    )
    available = {}
    for g, e in zip(component, entries, strict=True):
        if g not in blocked and (g not in available or e[-1] < available[g][-1]):
            available[g] = e
    return sorted(available.values(), key=lambda e: seed("TP294:train:" + e[-1])), len(
        entries
    )


def sample(items, limit):
    result = []
    for rank in range(3):
        for row, prompt, choices, best, menu in items:
            other = sorted(
                (k for k in range(4) if k != best),
                key=lambda k: seed("TP294:alt:" + menu + choices[k]),
            )[rank]
            pair = signature((prompt, choices[best], choices[other]))
            result.append(
                {
                    "row": row,
                    "positive": best,
                    "negative": other,
                    "pair": pair,
                    "promptHash": prompt,
                    "component": menu,
                    "scenario": None,
                }
            )
            if len(result) == limit:
                return result
    return result


def validate(folds, held):
    assert len(folds) == 5
    seen = set()
    for j, bank in enumerate(folds):
        require_teacher_split(bank, [r for r in held if r["fold"] == j], j)
        tokens = {(k, r[k]) for r in bank for k in ("promptHash", "component", "pair")}
        assert not seen.intersection(tokens)
        assert not {r["promptHash"] for r in bank}.intersection(
            r["promptHash"] for r in held
        )
        assert all(
            0 <= r["positive"] < 4
            and 0 <= r["negative"] < 4
            and r["positive"] != r["negative"]
            for r in bank
        )
        seen.update(tokens)


def fixture():
    held = [
        {"promptHash": str(k), "component": "held", "scenario": 1, "fold": 0}
        for k in range(160)
    ]
    rows = [
        {"promptHash": "x", "pair": i, "component": "new", "scenario": None}
        for i in range(4800)
    ]
    assert require_teacher_split(rows, held, 0)
    for item in (
        {"pair": 1},
        {"component": "held"},
        {"promptHash": "3"},
        {"scenario": 1},
    ):
        try:
            require_teacher_split([{**rows[0], **item}, *rows[1:]], held, 0)
        except ValueError:
            continue
        raise AssertionError("a contaminated split passed")
    assert links("Item 34", [])[1] == links(" item 6 ", [])[1]
    tiny = [(i, str(i), ("a", "b", "c", "d"), i % 4, str(i)) for i in range(3)]
    x = sample(tiny, 9)
    assert len({r["pair"] for r in x}) == 9 and [v["row"] for v in x[:3]] == [0, 1, 2]


def run(root, plan, unit, controls):
    assert unit == "TP294-track2" and plan["component"] == "pair-support"
    fixture()
    check = controls.check
    check()
    held, banned, excluded, audit = opened(root)
    check()
    src = staged("community-alignment", "source.csv")
    items, menus = prepare(src, banned, excluded, check)
    folds = [sample(items[i::5], 4800) for i in range(5)]
    count = [len(rows) for rows in folds]
    support = {
        "menus": menus,
        "available": len(items),
        "training": count,
        "nPrompts": [len({r["promptHash"] for r in rows}) for rows in folds],
        "held": len(held),
        "clusters": 585,
        "audit": len(audit),
        "pressure": 400,
        "pressureGroups": 217,
        "source": lane.pin(src),
        "modelFit": False,
        "gpu": False,
        "passed": False,
    }
    if min(count) < 4800:
        return support
    validate(folds, held)
    selected = {}
    for rows in folds:
        for row in rows:
            selected.setdefault(row["row"], []).append(row)
    scan = []
    for i, (prompt, *fields) in enumerate(project(src, COLUMNS)):
        if i % 2048 == 0:
            check()
        if i not in selected:
            continue
        scan.append(links(prompt, fields[:4]))
        options = tuple(map(key, fields[:4]))
        for row in selected[i]:
            assert row["positive"] == "abcd".index(fields[-1].removeprefix("response_"))
            assert row["component"] == signature((key(prompt), options))
            assert row["promptHash"] == key(prompt)
            assert row["pair"] == signature(
                (key(prompt), options[row["positive"]], options[row["negative"]])
            )
        assert not excluded.intersection(map(key, fields[:4]))
    assert len(scan) == len(selected)
    groups = components(banned + scan)
    assert not set(groups[: len(banned)]).intersection(groups[len(banned) :])
    assert len(set(groups[len(banned) :])) == len(scan)
    assert lane.pin(src) == support["source"]
    check()
    directory = root / plan["block"]
    hashes = {}
    for name, rows in [
        ("audit", audit),
        *((f"training-{j}", f) for j, f in enumerate(folds)),
    ]:
        path = directory / (name + ".json")
        assert not path.exists()
        lane.write(path, rows)
        assert lane.read(path) == rows
        hashes[name] = lane.pin(path)
    return {
        **support,
        "passed": True,
        "pins": hashes,
        "heldIntersections": 0,
        "betweenFoldIntersections": 0,
    }
