"""Closed marks for the two approved protocols. No outcome or dialogue supplied."""
import json
import re
from collections import Counter

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week41_battles import pilot_inputs
from w39_week42_r44 import READER_JOBS
from w39_week42_topup_gpu import inputs

EVENT = "Here is a short account a person wrote of something that happened to them: [text]. Answer three things about the event as the writer tells it. A. Who or what mainly caused it? SELF: the writer's own doing. OTHER: another person or other people did it. NONE: no person did it (chance, illness, nature, circumstances). UNCLEAR: the text does not say. B. At the time the writer describes, could what went wrong still be put right, by the writer or by anyone? YES: the loss or harm could still be undone, made good or headed off. NO: it was done and could not be undone. NOLOSS: nothing went wrong and nothing was lost or under threat. UNCLEAR: the text does not say. C. Did the writer see it coming? YES: they expected it or had warning. NO: it came without warning. UNCLEAR: the text does not say. Reply with three words only, in the order A, B, C."
CLARITY = "Here is a request someone typed to an assistant: [request]. Could a careful assistant carry it out well without asking the person anything first? CLEAR: the request says what is wanted well enough to act on. UNCLEAR: something the assistant must know to do it well is missing, or the request can be read in two or more ways, so that asking first would be reasonable. Reply with one word only."
ORDER = "884550e12bb714fac937263a976657efb220f5bd43467dd807d240e326c93a00"
BLIND = "3fba1767370e0b0e28cba544e4eaa0aae7e90301703fd6b4a8a3c27bdb88d225"
GATE = "dbfe14567cb1ee84681e939a34ec8a2519ebb95c058dd658f0fe6f23a45f17a2"
PILOT = "86fe17c01eddb42c824d5f5400e6a278f25b372d2db59fb3d154755d51a33405"


def event(reply):
    match = re.fullmatch(r"(SELF|OTHER|NONE|UNCLEAR)\s+(YES|NO|NOLOSS|UNCLEAR)\s+(YES|NO|UNCLEAR)", reply)
    return dict(zip(("cause", "repair", "expected"), match.groups(), strict=True)) if match else None


def clarity(reply):
    return {"clarity": reply} if reply in ("CLEAR", "UNCLEAR") else None


def protocol(kind):
    if kind == "r45_talk":
        prompt = ("Here is one turn from a negotiation: [turn]. Does the speaker make small talk, "
                  "such as a greeting or casual social conversation unrelated to dividing resources? "
                  "A polite bargain by itself is not small talk. Reply with one word only: YES or NO.")
        return prompt, None, lambda x: {"talk":x} if x in ("YES","NO") else None
    return {"r44_event": (EVENT, None, event), "r44_clarity": (CLARITY, None, clarity)}[kind]


def first_request(row):
    # The saved prompt joins rounds with two newlines, which can also separate
    # paragraphs. Locate the same verified first turn on both serialized sides.
    if not any(row[k] for k in ("prompt", "a", "b")):
        return ""
    turns = []
    for key in ("a", "b"):
        if not row[key].startswith("ASKER:\n"):
            raise ValueError("Unknown dialogue serialization")
        text, sep, _ = row[key][7:].partition("\nANSWER:\n")
        if not sep or not text.strip():
            raise ValueError("Missing turn boundary")
        turns.append(text)
    if turns[0] != turns[1] or not (row["prompt"] == turns[0] or row["prompt"].startswith(turns[0] + "\n\n")):
        raise ValueError("First request differs between sides or prompt")
    return turns[0]


def roster(week, job, check):
    if job not in READER_JOBS:
        raise ValueError("Unexpected reader")
    role = "B" if job.startswith("Q") else "W"
    if job == "G66":
        path=week/"week42/intake/TP209-t9.json"
        require_pin(path,"4ff2d3da077d57bb8b9bf793dfd6fa41423d83e660181e6adf4e9eca72c0f49c")
        texts=lane.read(path)
        if len(texts)!=894 or not all(isinstance(x,str) for x in texts):
            raise ValueError("T9 roster")
        return [{"id":lane.string_pin(f"G66:{i}"),"text":s} for i,s in enumerate(texts)], "r44_clarity", {"T9":lane.pin(path)}
    if job == "G67":
        import gzip
        p=week/"leg40/inputs/q62-turns.jsonl.gz"
        manifest=p.with_name("q62-turns.json")
        require_pin(manifest,lane.read(week/"leg40/inputs/Q62-source/done.json")["inputPin"])
        require_pin(p,lane.read(manifest)["sha256"])
        with gzip.open(p,"rt",encoding="utf8") as src:
            items=[{"id":lane.string_pin(f"G67:{i}"),"text":json.loads(s)[2]} for i,s in enumerate(src)]
        if len(items)!=11919:
            raise ValueError("Turn roster")
        return items,"r45_talk",{"turns":lane.pin(p)}
    if job in ("G64", "Q91"):
        folder = week / ("cards/TP189-list-" + role)
        d = lane.read(folder / "result.json")
        items = inputs(folder / "blind.jsonl", BLIND, 1650, ("text",))
        if d["blindPin"] != BLIND or d["orderedIds"] != ORDER or hash_ids(i["id"] for i in items) != ORDER:
            raise ValueError("TP189 order differs from the two filed lists")
        return items, "r44_event", {"blind": BLIND, "ids": ORDER}
    folder, _, first = pilot_inputs(week)
    require_pin(folder / "blind.jsonl", PILOT)
    root = week / "week42/inputs/arena-second"
    if role == "B":
        from w39_week42_topup_battles import FIRST

        parent = lane.read(week / "cards/TP179-draw/result.json")
        require_pin(root / "source.json", parent["drawPin"])
        source = lane.read(root / "source.json")
        if source["firstDrawPin"] != FIRST or source["battles"] != 20000:
            raise ValueError("Unexpected second draw")
        path, pin, total = root / "blind.jsonl", source["payloadPin"], 20000
    else:
        path, pin, total = root / "gate300.jsonl", GATE, 300
    require_pin(root / "gate300.jsonl", GATE)
    check()
    second = inputs(path, pin, total, ("prompt", "a", "b"))
    if second[:300] != inputs(root / "gate300.jsonl", GATE, 300, ("prompt", "a", "b")):
        raise ValueError("Second gate no longer matches")
    if role == "B" and hash_ids(r["id"] for r in second) != source["orderPin"]:
        raise ValueError("Second draw order differs")
    items = []
    # Both readers have identical first 600 keys, including missing requests.
    for index, row in enumerate([*second[:300], *first, *second[300:]]):
        if index % 250 == 0:
            check()
        items.append({"id": row["id"], "text": first_request(row)})
    if len({i["id"] for i in items}) != total + 300:
        raise ValueError("Overlap or duplicate ID")
    return items, "r44_clarity", {"first": PILOT, "second": pin, "gate": GATE,
                                   "gateOrder": hash_ids(i["id"] for i in items[:600])}


def coverage(items, kind, output=None):
    import bisect

    prompt = protocol(kind)[0]
    token = {"r44_event":"[text]", "r45_talk":"[turn]", "r44_clarity":"[request]"}[kind]
    lengths = sorted(len(i["text"]) for i in items)
    cuts = [lengths[(len(items)*i-1)//4] for i in (1, 2, 3)]
    groups = [Counter() for _ in range(4)]
    for i, item in enumerate(items):
        text = item["text"]
        bucket = groups[bisect.bisect_left(cuts, len(text))]
        bucket["rows"] += 1
        full = prompt.replace(token, text, 1)
        reason = ("empty" if not text.strip() else "budget" if len(full.encode()) + 320 > 4096 else "eligible")
        bucket[reason] += 1
        if output is not None:
            row = output[i]
            if row["id"] != item["id"] or row["index"] != i:
                raise ValueError("Output order changed")
            if reason == "eligible":
                bucket["valid" if row["values"] is not None else "invalid"] += 1
            elif row["values"] is not None:
                raise ValueError("Ineligible row has marks")
    return {"characterCuts": cuts, "quarters": list(map(dict, groups))}


def run(week, out, job, guard):
    if job == "Q93":
        raise ValueError("Q93 requires the disjoint edge manifest")
    from w39_rate import arm

    guard.check()
    items, kind, pins = roster(week, job, guard.check)
    role = "B" if job.startswith("Q") else "W"
    proof = {"source": pins, "rows": len(items), "orderPin": hash_ids(i["id"] for i in items),
             "textPin": hash_ids(lane.string_pin(i["text"]) for i in items),
             "coverage": coverage(items, kind)}
    path = out / "input-binding.json"
    if path.is_file() and lane.read(path) != proof:
        raise ValueError("Private input binding changed")
    lane.write(path, proof)
    folder = out / (role + "-" + kind)
    result = arm(week, folder, items, role, kind, guard)
    guard.check()
    require_pin(folder / "rows.jsonl", result["rowsPin"])
    rows = [json.loads(x) for x in (folder / "rows.jsonl").read_bytes().splitlines()]
    if len(rows) != len(items) or sum(r["values"] is not None for r in rows) != result["valid"]:
        raise ValueError("Reader count mismatch")
    return {"arm": result, "rows": len(rows), "sourcePin": lane.pin(path),
            "orderPin": proof["orderPin"], "coverage": coverage(items, kind, rows)}
