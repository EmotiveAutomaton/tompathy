"""Reader entries for the December 12 top-up. The existing GPU worker owns the lease."""

import json
import os
import re

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_rate import arm

REVISION_PIN = "18951a2ec8c4b63b11d6a30d8e03658a3569a9729d6ae8bc90d1ddb57876201c"
LABEL_PROMPT = (
    "Here is one question that people answered about themselves, or one score that was recorded about them: "
    "[wording]. Answer two things. A. Which of these three is it? NET: the person's own overall verdict on "
    "how something went or on how she feels in general (examples: how satisfied she was; how pleasant it was). "
    "SINGLE: about one particular need or thing in her life (examples: how competent she felt; how often she "
    "sees friends; how worried she is about money). OTHERS: set by what other people decided or did about "
    "her (examples: an award given by readers; how much her partner liked her; a role others granted her). "
    "B. Is it about something that has not happened yet or may happen (a worry, a concern, an expectation)? "
    "FORWARD or NOT. Reply with the two words only."
)


def labels(reply):
    match = re.fullmatch(r"(NET|SINGLE|OTHERS)\s+(FORWARD|NOT)", reply)
    return {"kind": match[1], "time": match[2]} if match else None


def protocol(kind):
    if kind == "r43_outcome":
        return LABEL_PROMPT, None, labels
    if kind == "r43_asks_back":
        from w39_week41_gpu import closed_fields
        from w39_week42_gpu import BATTLE

        return closed_fields({"asks_back": (BATTLE["asks_back"], ("yes", "no"))})
    raise ValueError("Unregistered top-up prompt")


def inputs(path, pin, size, fields):
    require_pin(path, pin)
    with path.open(encoding="utf8") as stream:
        rows = [json.loads(line) for line in stream]
    if len(rows) != size or any(
        set(row) != {"id", *fields} or not isinstance(row["id"], str) or not row["id"]
        or any(not isinstance(row[key], str) for key in fields)
        for row in rows
    ) or len({row["id"] for row in rows}) != size:
        raise ValueError("Blind input fields, identifiers or census differ")
    return rows


def sides(rows, fields):
    return [{"id": row["id"] + "-" + field, "text": row[field]} for row in rows for field in fields]


def deliver_revisions(folder, rows, scores, score_pin, protocol_pin, expected_valid):
    """Produce an atomic, text-free workstation exchange, with a manifest written last."""
    fields = lane.core.FEATURES
    require_pin(scores, score_pin)
    target = folder / "G62-codes.jsonl"
    tmp = target.with_suffix(".partial")
    valid = 0
    with scores.open(encoding="utf8") as source, tmp.open("wb") as dest:
        for ordinal, (event, side) in enumerate((row, s) for row in rows for s in ("old", "new")):
            record = json.loads(next(source))
            if (record["index"] != ordinal or record["id"] != event["id"] + "-" + side
                    or record["binding"] != protocol_pin):
                raise ValueError("Revision scores differ from the registered protocol or sentence order")
            values = record["values"]
            if values is not None:
                if (not event[side].strip() or not isinstance(values, list) or len(values) != len(fields)
                        or any(type(v) is not int or not 1 <= v <= 5 for v in values)):
                    raise ValueError("Invalid revision appraisal")
                valid += 1
            entry = {"id": event["id"], "side": side, **dict(zip(fields, values or [None] * len(fields), strict=True))}
            dest.write((json.dumps(entry, separators=(",", ":")) + "\n").encode())
        if next(source, None) is not None or valid != expected_valid:
            raise ValueError("Revision counts differ from the completed reader pass")
        dest.flush()
        os.fsync(dest.fileno())
    digest = lane.pin(tmp)
    if target.exists():
        require_pin(target, digest)
        tmp.unlink()
    else:
        tmp.rename(target)
    manifest = {"job": "G62", "sourceUnit": "T92-export", "consumer": "T92-meter", "sourcePin": REVISION_PIN,
                "sourceScoresPin": score_pin, "protocolPin": protocol_pin,
                "file": target.name, "sha256": digest, "events": len(rows),
                "rows": 2 * len(rows), "valid": valid, "fields": ["id", "side", *fields],
                "scale": "1 to 5; all eight null on an empty or unanswered sentence"}
    path = folder / "G62-manifest.json"
    if path.exists() and lane.read(path) != manifest:
        raise ValueError("Previously delivered revision manifest differs")
    lane.write(path, manifest)
    return manifest


def return_revisions(week, block):
    """Deliver to T92-meter after the registered dispatcher has observed G62's exit."""
    from word_table_g3_follow import native_alive

    directory = week / "week42/blocks" / f"{block:02d}" / "workstation_gpu"
    dispatch = lane.read(directory / "status.json")["units"]["G62"]
    if dispatch["state"] != "done" or dispatch["exit"] != 0 or not dispatch["nativeExited"]:
        raise ValueError("The workstation dispatcher has not recorded G62 completion")
    job = week / "jobs/G62"
    receipt = lane.read(job / "done.json")
    owner = lane.read(job / "owner.json")
    if (receipt["owner"] != owner or owner["job"] != "G62" or native_alive(owner)
            or receipt["sourcePin"] != REVISION_PIN):
        raise ValueError("G62 owner or blind intake changed")
    root = week.parent / "bench/T92-G62"
    rows = inputs(root / "reader.jsonl", REVISION_PIN, 616, ("old", "new"))
    folder = job / "W-features"
    panel = lane.read(folder / "done.json")
    if panel != receipt["arm"] or panel["rows"] != 2 * len(rows):
        raise ValueError("G62 arm and job counts differ")
    require_pin(folder / "protocol.json", panel["protocolPin"])
    protocol = lane.read(folder / "protocol.json")
    if (protocol["schema"]["required"] != list(lane.core.FEATURES)
            or protocol["inputPin"] != hash_ids(row["id"] for row in sides(rows, ("old", "new")))):
        raise ValueError("G62 appraisal schema or roster differs")
    result = deliver_revisions(root, rows, folder / "rows.jsonl", panel["rowsPin"], panel["protocolPin"], panel["valid"])
    require_pin(root / "G62-codes.jsonl", result["sha256"])
    return result


def run(week, out, job, guard):
    role = "B" if job.startswith("Q") else "W"
    root = week / "week42/inputs"
    guard.check()
    if job == "G62":
        exchange = week.parent / "bench/T92-G62"
        rows = inputs(exchange / "reader.jsonl", REVISION_PIN, 616, ("old", "new"))
        panel = arm(week, out / "W-features", sides(rows, ("old", "new")), role, "features", guard)
        guard.check()
        return {"arm": panel, "rows": panel["rows"], "sourcePin": REVISION_PIN}
    if job in ("G61", "Q89"):
        from w39_week42_topup_labels import COVERAGE_PIN

        folder = root / "outcome-labels"
        source = lane.read(folder / "manifest.json")
        if (source["unit"] != "TP177-list" or source["state"] != "filed" or source["rows"] != 60
                or source.get("coveragePin") != COVERAGE_PIN
                or not re.fullmatch(r"[0-9a-f]{64}", source.get("sourceReceiptPin", ""))):
            raise ValueError("The registered outcome list has not been filed")
        pin = source["payloadPin"]
        rows = inputs(folder / "blind.jsonl", pin, source["rows"], ("wording",))
        items = [{"id": r["id"], "text": r["wording"]} for r in rows]
        if any(not row["text"].strip() for row in items) or hash_ids(r["id"] for r in rows) != source["orderPin"]:
            raise ValueError("Incomplete outcome wording or changed order")
        panels = [("r43_outcome", items)]
    elif job in ("G63", "Q90"):
        folder = root / "arena-second"
        if job == "G63":
            receipt = lane.read(week / "week42/verified/topup-T6.json")
            if receipt["transfer"] != "T6" or not receipt["verifiedDestination"] or receipt["rows"] != 300:
                raise ValueError("Second-draw gate delivery is unverified")
            path, pin, count = folder / "gate300.jsonl", receipt["sha256"], 300
            order = receipt["orderPin"]
        else:
            from w39_week42_topup_battles import FIRST

            result = lane.read(week / "cards/TP179-draw/result.json")
            require_pin(folder / "source.json", result["drawPin"])
            proof = lane.read(folder / "source.json")
            if proof["firstDrawPin"] != FIRST or proof["battles"] != 20000:
                raise ValueError("Unexpected Arena second draw")
            path, pin, count = folder / "blind.jsonl", proof["payloadPin"], 20000
            order = proof["orderPin"]
        rows = inputs(path, pin, count, ("prompt", "a", "b"))
        if hash_ids(r["id"] for r in rows) != order:
            raise ValueError("Second-draw order differs")
        answers = sides(rows, ("a", "b"))
        panels = [("r42_finished", answers), ("r43_asks_back", answers)]
        if job == "Q90":
            panels.append(("r42_learn", [{"id": r["id"], "text": r["prompt"]} for r in rows]))
    else:
        raise ValueError("Unregistered top-up reader job")
    binding = out / "input-binding.json"
    proof = {"sourcePin": pin, "orderPin": hash_ids(r["id"] for r in rows)}
    if binding.exists() and lane.read(binding) != proof:
        raise ValueError("Changed reader source on resume")
    lane.write(binding, proof)
    results = {}
    for kind, items in panels:
        guard.check()
        results[kind] = arm(week, out / (role + "-" + kind), items, role, kind, guard)
    return dict(proof, arms=results, rows=sum(row["rows"] for row in results.values()))
