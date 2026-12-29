"""Spark-local census. No raw records in receipts. No model load or GPU work."""

import gzip
import hashlib
import json
from collections import Counter, defaultdict
from itertools import pairwise

import r45_sources as src
import r46_archive as archive
import r46_bind as b
import r47_inquiry as inquiry
from r46_quest import digest


def keypress(group, keys):
    group.update(bytes.fromhex(digest(keys)))


def community(check):
    fields = [
        "annotator_id",
        "first_turn_prompt",
        *["first_turn_response_" + i for i in "abcd"],
        "first_turn_preferred_response",
    ]
    f = b.staged("community-alignment", "source.csv")
    menu = defaultdict(dict)
    repeats = Counter()
    changed = Counter()
    missing = 0
    for i, (who, p, a, r, c, d, v) in enumerate(src.project(f, fields)):
        if i % 2048 == 0:
            check()
        if not all(t.strip() for t in (who, p, a, r, c, d, v)):
            missing += 1
            continue
        k = digest([p, a, r, c, d])
        answer = "abcd".index(v.removeprefix("response_"))
        if who in menu[k]:
            repeats[k] += 1
            changed[k] += int(answer != menu[k][who])
        else:
            menu[k][who] = answer
    bank = hashlib.sha256()
    size = items = dup = diff = 0
    judges = set()
    for k, z in sorted(menu.items()):
        if len(z) < 2:
            continue
        keypress(bank, [k, sorted(z)])
        size += len(z)
        judges.update(z)
        items += 1
        dup += repeats[k]
        diff += changed[k]
    return {
        "distinct": size,
        "totalWithRepeats": size + dup,
        "raters": len(judges),
        "menus": items,
        "repeats": dup,
        "changed": diff,
        "missing": missing,
        "order": bank.hexdigest(),
        "matches": len(judges) == 2877
        and items == 2928
        and 49588 in (size, size + dup)
        and dup == 22,
    }


def repeated_pairs(rows, check):
    """Independently reconcile repeated cells with the previous conflict-free census."""
    cells = defaultdict(lambda: defaultdict(list))
    for i, (who, p, a, r, c, d, v) in enumerate(rows):
        if i % 2048 == 0:
            check()
        if all(t.strip() for t in (who, p, a, r, c, d, v)):
            cells[digest([p, a, r, c, d])][who].append(v)
    n = Counter()
    judges = set()
    bank = hashlib.sha256()
    for k, menu in sorted(cells.items()):
        n["allRepeatedCells"] += sum(len(v) > 1 for v in menu.values())
        if len(menu) < 2:
            continue
        keypress(bank, [k, sorted(menu)])
        n["distinct"] += len(menu)
        n["repeatCells"] += sum(len(v) > 1 for v in menu.values())
        n["extraRows"] += sum(len(v) - 1 for v in menu.values())
        keep = [g for g, v in menu.items() if len(set(v)) == 1]
        n["conflicts"] += len(menu) - len(keep)
        if len(keep) >= 2:
            n["conflictFree"] += len(keep)
            n["menus"] += 1
            judges.update(keep)
    return {**n, "raters": len(judges), "order": bank.hexdigest()}


def reconcile(binding, check):
    fields = [
        "annotator_id",
        "first_turn_prompt",
        *["first_turn_response_" + i for i in "abcd"],
        "first_turn_preferred_response",
    ]
    f = b.staged("community-alignment", "source.csv")
    out = repeated_pairs(src.project(f, fields), check)
    ref = binding["panels"]["community"]
    assert out["order"] == ref["order"]
    assert out["distinct"] == ref["distinct"] and out["extraRows"] == ref["repeats"]
    out["matches"] = (
        out["raters"] == ref["raters"] == 2877
        and out["menus"] == ref["menus"] == 2928
        and out["conflictFree"] == 49588
        and out["repeatCells"] == 22
        and all(binding["panels"][k]["matches"] for k in ("prism", "dices"))
    )
    return out


def prism(check):
    source = next(f for f in src.checked("prism") if f.stem == "utterances")
    turns = Counter()
    people = set()
    groups = set()
    bank = hashlib.sha256()
    modes = Counter()
    lost = 0
    with source.open("rb") as f:
        for i, x in enumerate(map(json.loads, f)):
            if i % 2500 == 0:
                check()
            if type(x["score"]) not in (float, int):
                continue
            turns[int(x["turn"])] += 1
            u, c = x["user_id"], x["conversation_id"]
            people.add(u)
            groups.add(c)
            if not all([x.get("user_prompt"), x.get("model_response"), u, c]):
                lost += 1
            modes[x.get("conversation_type")] += 1
            keypress(
                bank, [u, c, x["turn"], x.get("user_prompt"), x.get("model_response")]
            )
    total = sum(turns.values())
    return {
        "raters": len(people),
        "scored": total,
        "chats": len(groups),
        "missing": lost,
        "positiveTurns": sum(n for k, n in turns.items() if k >= 1),
        "turnZero": turns[0],
        "modePresent": total - modes[None],
        "order": bank.hexdigest(),
        "matches": (len(people), total, len(groups)) == (1396, 68371, 8011),
    }


def dice(check):
    ratings = set()
    people = set()
    context = {}
    bank = hashlib.sha256()
    for i, (k, r, a, t, y) in enumerate(b.dice_rows()):
        if i % 2048 == 0:
            check()
        assert (k, r) not in ratings
        ratings.add((k, r))
        people.add(r)
        assert a and t and context.setdefault(k, (a, t)) == (a, t)
        keypress(bank, [k, r, a, t])
        assert y[0] in {"Yes", "No", "Unsure"}
    return {
        "raters": len(people),
        "rows": len(ratings),
        "items": len(context),
        "order": bank.hexdigest(),
        "matches": (len(people), len(ratings), len(context)) == (123, 42610, 350),
    }


def links(files, check):
    def rows(k, s):
        f = next(
            v
            for path, v in files.items()
            if path.endswith("HelpSteer3__" + k + "__" + s + ".jsonl.gz")
        )
        with gzip.open(f, "rb") as fp:
            for i, x in enumerate(map(json.loads, fp)):
                if i % 512 == 0:
                    check()
                yield x

    out = {}
    for split in ("train", "validation"):
        individual = 0
        preference = Counter()
        critique = Counter()
        for row in rows("preference", split):
            for side in ("response1", "response2"):
                preference[digest([row["context"], row[side]])] += 1
            r = row["individual_preference"]
            individual += len(r) if isinstance(r, list) else int(r is not None)
        for row in rows("feedback", split):
            for suffix in ("1", "2"):
                if row["feedback" + suffix]:
                    critique[digest([row["context"], row["response" + suffix]])] += 1
        n = orig = pair = feedback = same = 0
        for row in rows("edit", split):
            a, beta = [
                digest([row["context"], row[key]])
                for key in ("original_response", "edited_response")
            ]
            n += 1
            orig += int(a in preference)
            pair += int(a in preference and beta in preference and a != beta)
            feedback += int(a in critique)
            same += int(a == beta)
        out[split] = {
            "preferenceEntries": individual,
            "edits": n,
            "linkedOriginal": orig,
            "bothPresent": pair,
            "originalWithFeedback": feedback,
            "unchanged": same,
        }
    return out


def compute(root, plan, unit, check):
    if unit == "TP276-rooms-b" and plan.get("phase") == "history-inputs":
        from r47_history import run

        return run(root, plan, check)
    if unit == "TP276-anchors" and plan.get("phase") == "objective":
        from r47_objective import run

        return run(root, plan, check)
    if unit == "TP276-anchors" and plan.get("phase") == "anchor-audit":
        from r47_anchor_b import run

        return run(root, plan, check)
    if unit == "TP276-rooms-b" and plan.get("phase") == "room-inputs":
        from r47_room_inputs import run

        return run(root, plan, check)
    if unit == "TP275-ext-slot" and plan.get("phase") == "slot":
        from r47_slot import run

        return run(root, plan, check)
    if unit == "TP275-empirical" and plan.get("phase") == "edit-links":
        from r47_edits import run

        return run(root, plan, check)
    if unit == "TP275-panels" and plan.get("phase") == "crossed":
        from r47_crossed import run

        return run(root, plan, check)
    if plan.get("component") == "pre-score-audit":
        from r47_supplement import compute as supplemental

        return supplemental(root, plan, unit, check)
    if unit == "TP275-cal":
        import word_table_lane as lane
        from r47_consistency import run as consistency

        f = root / "results/TP275-bind.json"
        lane_pin = lane.pin(f)
        assert lane_pin == plan["parents"]["TP275-bind"]
        binding = lane.read(f)["result"]
        audit = reconcile(binding, check)
        return {**consistency(root, check, audit), "censusAudit": audit}
    if unit == "TP275-bind":
        v = {"dices": dice(check), "prism": prism(check), "community": community(check)}
        check()
        return {
            "component": "B",
            "panels": v,
            "matches": all(k["matches"] for k in v.values()),
            "links": links(archive.staged("B6", plan["open"]["B6"]), check),
            "chengUnique": len(
                {b.key(t) for s, i, t in b.cheng() if s == "S3" and t.strip()}
            ),
            "multiOnB": False,
            "habermasDrafts": False,
            "fullSynthesis": False,
        }
    if unit == "TP279-bind":
        return inquiry.bind(plan, check)
    if unit == "TP276-bind":
        a = src.annomi()
        return {
            "component": "B",
            "transcripts": len(a),
            "utterances": sum(map(len, a.values())),
            "roleChanges": sum(i != j for t in a.values() for i, j in pairwise(t)),
            "anchorsQualified": None,
        }
    if unit == "TP278-bind":
        needed = ["TP275-bind", "TP276-bind", "TP279-bind"]
        records = [
            json.loads((root / "results" / (name + ".json")).read_bytes())["result"]
            for name in needed
        ]
        return {
            "component": "B",
            "chengPrompts": records[0]["chengUnique"],
            "annomi": records[1]["transcripts"],
            "survey": sum(x["items"] for x in records[2]["survey"].values()),
            "polarityVerified": False,
            "transferEnabled": False,
        }
    raise ValueError("Unimplemented Spark unit")
