"""Apply TP101's selected field on the registered rosters, reusing its exact pilot answers."""

import json
import os

import rapid_gpu as gpu
import word_table_lane as lane
from w39_rate import arm, protocol
from w39_rosters import OLD, copied, pilot
from w39_source import SUPPORT, WAVES

GATE = "d035a3cef7ed613bc2b1d9dd00e180cc01f35ed6d0eb2975be7f35c10743c429"
SIZES = {"ed": 24850, "envent": 6600, "Q30-change": 25910, SUPPORT: 1104, WAVES: 3456}


def roster(week, source):
    if source in ("ed", "envent"):
        from day_gpu import MANIFEST, need_rows

        old = week.parent / OLD
        gpu.require_pin(old / "inputs/inputs.json", MANIFEST)
        groups = need_rows(old, lane.read(old / "inputs/inputs.json"))
        rows = groups[int(source == "envent")]
    else:
        rows = copied(week, source)
        if source == WAVES:
            rows = [r for r in rows if r["kind"] == "long"]
    if len(rows) != SIZES[source] or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Selected field roster size or uniqueness differs")
    return rows


def run(week, out, source, role, guard):
    gate = week / "cards/TP101/gate/gate.json"
    gpu.require_pin(gate, GATE)
    params = lane.read(gate)
    allowed = [(key, v["wording"]) for key, v in params["parameters"].items() if v["ask"]]
    if allowed != [("loss_named", 2)]:
        raise ValueError("Selected wording differs from verified TP101 gate")
    rows = roster(week, source)
    old = "Q38" if role == "B" else "G17"
    key = role + "-loss_named"
    base = week / "jobs" / old
    gpu.require_pin(base / "done.json", params["sourcePins"][old])
    proof = lane.read(base / "done.json")["arms"][key]
    pilot_rows = {}
    text_by_id = {r["id"]: r["text"] for r in rows}
    if source in ("ed", "envent"):
        binding = base / key / "protocol.json"
        gpu.require_pin(binding, proof["protocolPin"])
        saved = lane.read(binding)
        prompt, schema, _ = protocol("loss_named")
        model, digest = lane.MODELS[role]
        reference = pilot(week)
        if (saved["model"], saved["digest"], saved["prompt"], saved["schema"], saved["inputPin"]) != (
            model, digest, prompt, schema, gpu.marks.digest("\n".join(r["id"] for r in reference))
        ):
            raise ValueError("Pilot field protocol differs")
        if saved["think"] or saved["options"] != dict(temperature=0,seed=23,num_ctx=4096,num_predict=256,num_thread=2 if role=="W" else 3):
            raise ValueError("Pilot model settings differ")
        raw = base / key / "rows.jsonl"
        gpu.require_pin(raw, proof["rowsPin"])
        with raw.open(encoding="utf8") as stream:
            for i, (original, row) in enumerate(zip(reference, map(json.loads, stream), strict=True)):
                ident = original["id"]
                if row["id"] != ident or row["index"] != i or row["binding"] != proof["protocolPin"]:
                    raise ValueError("Pilot order differs")
                if ident in text_by_id:
                    if original["text"] != text_by_id[ident]:
                        raise ValueError("Pilot text differs")
                    pilot_rows[ident] = row["values"]
        if len(pilot_rows) != (1000 if source == "ed" else 500):
            raise ValueError("Pilot overlap differs")
    new = [r for r in rows if r["id"] not in pilot_rows]
    receipt = arm(week, out / key, new, role, "loss_named", guard)
    raw = out / key / "rows.jsonl"
    gpu.require_pin(raw, receipt["rowsPin"])
    dst = out / "rows.jsonl"
    tmp = dst.with_suffix(".partial")
    valid = 0
    with raw.open(encoding="utf8") as f, tmp.open("w",encoding="utf8",newline="\n") as stream:
        for i, r in enumerate(rows):
            if i % 1000 == 0:
                guard.check()
            ident = r["id"]
            if ident in pilot_rows:
                value = pilot_rows[ident]
            else:
                entry = json.loads(f.readline())
                if entry["id"] != ident or entry["binding"] != receipt["protocolPin"]:
                    raise ValueError("New field answer differs from bound order")
                value = entry["values"]
            valid += value is not None
            stream.write(json.dumps(dict(id=ident, values={key:value}))+"\n")
        if f.read(1):
            raise ValueError("Extra field answer")
    os.replace(tmp,dst)
    return dict(rows=len(rows),valid=valid,rowsPin=lane.pin(dst),arms={key:receipt},
                reusedPilotRows=len(pilot_rows),pilotReceiptPin=params["sourcePins"][old],gatePin=GATE)
