"""Replay CoAuthor privately. Resolve only logged, visible and verified decisions."""

import hashlib
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

import word_table_lane as lane
from w39_dec18b import ROSTER, digest


def code(ep):
    options = ep["options"]
    if not ep["usable"]:
        return "broken", None
    if len(options) != 5:
        return "other size", None
    if len({o["trimmed"] for o in options}) != 5:
        return "duplicate", None
    if ep["decision"] == "ignore":
        return "ignored", None
    if ep["decision"] == "dismiss":
        return "dismissal", 0
    if ep["decision"] not in ["edit", "accept"] or not ep["verified_insertion"]:
        return "unverified", None
    if len(ep["matched_option_indices"]) != 1 or not ep["logged_index_agrees"]:
        return "ambiguous", None
    return ep["decision"], [x["index"] for x in options].index(ep["selected_index"]) + 1


def fixtures():
    a = {
        "options": [{"index": i, "trimmed": str(i)} for i in [4, 2, 0, 1, 3]],
        "usable": True,
        "decision": "accept",
        "verified_insertion": True,
        "matched_option_indices": [2],
        "logged_index_agrees": True,
        "selected_index": 2,
    }
    for edit, want in [
        ({}, 2),
        ({"decision": "edit"}, 2),
        ({"decision": "dismiss"}, 0),
        ({"decision": "ignore"}, None),
        ({"logged_index_agrees": False}, None),
        ({"matched_option_indices": [2, 4]}, None),
        ({"usable": False}, None),
        ({"options": a["options"][:4]}, None),
        ({"verified_insertion": False}, None),
        ({"options": [a["options"][0]] * 5}, None),
    ]:
        assert code({**a, **edit})[1] == want
    from tompathy_engine.adapters.replay import replay

    opts = [{"index": i, "original": str(i), "trimmed": str(i)} for i in range(5)]
    events = [
        {"eventName": "system-initialize", "currentDoc": "\n"},
        {"eventName": "suggestion-open", "currentSuggestions": opts},
        {"eventName": "suggestion-select", "currentSuggestionIndex": 2},
        {
            "eventName": "text-insert",
            "eventSource": "api",
            "textDelta": {"ops": [{"insert": "2"}]},
        },
        {
            "eventName": "text-delete",
            "eventSource": "user",
            "textDelta": {"ops": [{"delete": 1}]},
        },
    ]
    log = []
    assert replay(events, retention=True) == replay(
        events,
        retention=True,
        observe_change=lambda i, owners: log.append(owners.count(1)),
    )
    assert log == [1, 0]


def fold_map(writers, source):
    keys = sorted(set(writers), key=lambda k: digest([0, source, "person", k]))
    return {
        k: "train"
        if i < len(keys) * 3 // 5
        else "calibration"
        if i < len(keys) * 4 // 5
        else "test"
        for i, k in enumerate(keys)
    }


def records(events, row, ledger):
    from tompathy_engine.adapters.quill import suggestions, units
    from tompathy_engine.adapters.replay import replay
    from tompathy_engine.ledger.ids import digest as did
    from tompathy_engine.ledger.ids import maker_id

    sid = did(["coauthor", row["session"]])
    person = maker_id("coauthor", row["writer"])
    clock = [e.get("eventTimestamp", e.get("timestamp")) for e in events]
    assert clock and clock == sorted(clock)
    ticks = 0
    active = {}
    observed = defaultdict(dict)
    inserted = {}

    def changed(i, owners):
        nonlocal ticks
        ticks += 1
        if events[i].get("eventSource") == "api":
            for label in set(owners) - {None}:
                if label not in inserted:
                    inserted[label] = owners.count(label)
                    active[label] = ticks
        for label, start in list(active.items()):
            step = ticks - start
            if step in (5, 20, 50):
                observed[label][str(step)] = owners.count(label)
                if step == 50:
                    del active[label]

    replayed = replay(events, retention=True, observe_change=changed)
    assert replayed["reconstructed"]
    rows = []
    seen = set()
    requests = [i for i, e in enumerate(events) if e["eventName"] == "suggestion-get"]
    prior = -1
    for ep in replayed["events"]:
        i = ep["ordinal"]
        key = did([sid, i])
        if key not in ledger:
            continue
        who, act, logged, task = ledger[key]
        assert who == person and act == ep["decision"]
        seen.add(key)
        status, y = code(ep)
        if y:
            assert logged == key + ":" + str(ep["selected_index"])
        request = any(prior < j < i for j in requests)
        prior = i
        resolution = [
            e
            for e in events[i + 1 : ep["cutoff_ordinal"]]
            if e["eventName"] in ("suggestion-select", "suggestion-close")
        ]
        verify = suggestions(events[i]["currentSuggestions"]) == ep["options"]
        if y == 0:
            verify = (
                verify
                and bool(resolution)
                and not any(e["eventName"] == "suggestion-select" for e in resolution)
            )
        if y:
            verify = verify and any(
                e["eventName"] == "suggestion-select"
                and e.get("currentSuggestionIndex") == ep["options"][y - 1]["index"]
                for e in resolution
            )
        if not verify:
            raise ValueError("Unreconciled selection")
        lengths = {}
        if y:
            count = inserted[i]
            assert (
                count
                == len(
                    units(
                        ep["options"][y - 1]["original"]
                        .replace("\r\n", "\n")
                        .replace("\r", "\n")
                    )
                )
                and count > 0
            )
            lengths = {
                k: round(v / count, 9)
                for k, v in {
                    **observed[i],
                    "end": replayed["session_retained_units"].get(i, 0),
                }.items()
            }
            assert 0 <= min(lengths.values()) <= max(lengths.values()) <= 1
        rows.append(
            {
                "id": key,
                "user": person,
                "session": sid,
                "task": task,
                "genre": row["domain"],
                "start": clock[0],
                "end": clock[-1],
                "open": clock[i],
                "requested": request,
                "action": act,
                "status": status,
                "y": y,
                "retention": lengths,
                "reopen": ep["reopens"],
                "duplicate": len({o["trimmed"] for o in ep["options"]})
                < len(ep["options"]),
                "menu": [o["trimmed"] for o in ep["options"]],
                "prefix": ep["document"][-512:],
                "audit": bool(verify),
            }
        )
    return {
        "rows": rows,
        "raw": len(replayed["events"]),
        "requests": len(requests),
        "unbound": len(replayed["events"]) - len(seen),
    }


def ledger_rows(w, check):
    import pyarrow.parquet as pq

    original = lane.read(
        w.parents[1] / "docs/exchange/r42/block-91/results/TP196-bind.json"
    )["aggregate"]
    src = w.parent / "readers/tp19-b"
    assert lane.pin(src / "intake.json") == original["intakePin"]
    ledger = {}
    sha = hashlib.sha256()
    for j, path in enumerate(
        sorted((src / "ledger/batches").glob("*/Decision.parquet"))
    ):
        if not j % 20:
            check()
        sha.update(bytes.fromhex(lane.pin(path)))
        for value in pq.read_table(path, columns=["payload"], use_threads=False).column(
            0
        ):
            z = json.loads(value.as_py())
            key = z["decision_id"]
            if key in ledger:
                raise ValueError("Duplicate ledger event")
            ledger[key] = (
                z["maker_id"],
                z["action"],
                z["taken"],
                z["context"]["prompt_id"],
            )
    assert sha.hexdigest() == original["ledgerPin"] and len(ledger) == 16855
    return ledger


def bind(w, name, dest, check):
    from tompathy_engine.ledger.ids import digest as did

    fixtures()
    cfg = lane.read(w.parent / "bench/two-day-input-config.json")
    root = Path(cfg["rawRoot"]).resolve()
    assert lane.pin(Path(cfg["rawRoster"])) == ROSTER
    raw = lane.read(Path(cfg["rawRoster"]))
    assert len(raw) == 1445
    ledger = ledger_rows(w, check)
    splits = fold_map([v[0] for v in ledger.values()], "CoAuthor")
    splitfile = dest / "split.json"
    if splitfile.exists():
        assert lane.read(splitfile) == splits
    else:
        lane.write(splitfile, splits)
    skipped = {
        r["session"]
        for r in lane.read(w.parent / "readers/tp19-b/intake.json")["excluded"]
    }
    parts = dest / "parts"
    parts.mkdir(exist_ok=True)
    result = []
    tot = Counter()
    for j, r in enumerate(raw):
        if r["session"] in skipped:
            continue
        check()
        path = (root / r["path"]).resolve()
        assert (
            path.is_relative_to(root / "corpora/coauthor")
            and lane.pin(path) == r["source_sha256"]
        )
        file = parts / (did(["coauthor", r["session"]]) + ".json")
        if file.exists():
            obj = lane.read(file)
            assert (
                obj["source"] == r["source_sha256"]
                and obj["operator"] == lane.pin(__file__)
                and digest(obj["data"]) == obj["pin"]
            )
            out = obj["data"]
        else:
            events = [
                json.loads(s)
                for s in path.read_text(encoding="utf8").splitlines()
                if s.strip()
            ]
            out = records(events, r, ledger)
            lane.write(
                file,
                {
                    "data": out,
                    "pin": digest(out),
                    "source": r["source_sha256"],
                    "operator": lane.pin(__file__),
                },
            )
        result.extend(out["rows"])
        tot.update({k: v for k, v in out.items() if k != "rows"})
        if j % 20 == 0:
            lane.write(
                dest / "progress.json",
                {"sessionIndex": j, "bound": len(result), "at": lane.now()},
            )
    if len(result) != len(ledger) or {r["id"] for r in result} != set(ledger):
        raise ValueError("Lost decision")
    groups = defaultdict(list)
    for r in result:
        groups[r["status"]].append(r)
        r["fold"] = splits[r["user"]]
    audit = []
    for k, group in sorted(groups.items()):
        chosen = sorted(group, key=lambda r: digest([0, "audit", r["id"]]))[:40]
        assert all(r["audit"] for r in chosen)
        audit += chosen
    assert len(audit) >= 100
    path = dest / "menus.jsonl"
    tmp = path.with_suffix(".partial")
    with tmp.open("w", encoding="utf8", newline="\n") as f:
        for r in sorted(
            result,
            key=lambda z: (z["user"], z["start"], z["session"], z["open"], z["id"]),
        ):
            f.write(json.dumps(r, ensure_ascii=True) + "\n")
    os.replace(tmp, path)
    accepted = [e for e in result if e["y"]]
    return {
        "people": len(splits),
        "splits": dict(Counter(splits.values())),
        "splitPin": lane.pin(splitfile),
        "rosterPin": ROSTER,
        "menusPin": lane.pin(path),
        "logs": len(raw),
        "omittedLogs": len(skipped),
        "events": dict(tot),
        "bound": len(result),
        "eligible": sum(r["y"] is not None for r in result),
        "requested": sum(r["requested"] for r in result),
        "reopened": sum(bool(r["reopen"]) for r in result),
        "duplicate": sum(r["duplicate"] for r in result),
        "audited": len(audit),
        "byStatus": {k: len(g) for k, g in groups.items()},
        "byAction": dict(Counter(r["action"] for r in result)),
        "accepted": len(accepted),
        "lost20": sum("20" not in r["retention"] for r in accepted),
        "completeLoss": sum(r["retention"]["end"] == 0 for r in accepted),
    }
