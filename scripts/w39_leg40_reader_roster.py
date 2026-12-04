"""Bind the two workstation judgments to TP120's original signed opening order."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS, CHANGE, validate
from rapid_gpu import require_pin
from w39_leg40 import write

TIMES = ("landed", "neither", "ahead")


def ordered_rows(folder, proof, check, prefix):
    protocol = lane.pin(folder / "protocol.json")
    if proof["protocolPin"] != protocol:
        raise ValueError("Source protocol differs")
    digest = hashlib.sha256()
    valid = size = 0
    with (folder / "rows.jsonl").open("rb") as src:
        for i in range(proof["rows"]):
            if i % 2048 == 0:
                check()
            raw = src.readline()
            row = json.loads(raw)
            if row["index"] != i or row["binding"] != protocol:
                raise ValueError("Saved row order or binding differs")
            digest.update(raw)
            size += len(raw)
            valid += row["values"] is not None
            yield row
        if not prefix and src.readline():
            raise ValueError("Unregistered trailing original G24 score")
    if digest.hexdigest() != proof["prefixPin" if prefix else "rowsPin"] or valid != proof["valid"]:
        raise ValueError("Saved score ledger differs")
    if prefix and size != proof["prefixBytes"]:
        raise ValueError("Signed prefix size differs")


def measure(week, check):
    dest = week / "cards/TP120-reader-roster"
    dest.mkdir(exist_ok=True, parents=True)
    meta = lane.read(week / "leg40/inputs/filler-order.json")
    order = week / "leg40/inputs" / meta["file"]
    require_pin(order, meta["pin"])
    with gzip.open(order, "rt", encoding="utf8") as src:
        roster = json.load(src)
    if len(roster) != len(set(roster)) or (len(roster), meta["first"]) != (304346, 74259):
        raise ValueError("Original Q57 roster differs")
    ids = roster[:meta["first"]]
    old, need, timing = (week / "jobs" / k for k in ("G24", "G33", "G35"))
    base = lane.read(old / "done.json")["arms"]["W-need"]
    marks = {row["id"]: row["values"] for row in ordered_rows(old / "W-need", base, check, False)}
    if len(marks) != base["rows"] or base["rows"] != 30000:
        raise ValueError("Duplicate or missing G24 ID")
    new = [key for key in ids if key not in marks]
    npf, tpf = (lane.read(p / "roster-prefix.json") for p in (need, timing))
    if len(new) != npf["rows"] or len(new) != 49459 or len(ids) != tpf["rows"]:
        raise ValueError("Roster coverage differs")
    for key, row in zip(new, ordered_rows(need / "W-need", npf, check, True), strict=True):
        if row["id"] != key:
            raise ValueError("G33 opening differs")
        marks[key] = row["values"]
    values = np.full((len(ids), 3), -1, dtype=np.int8)
    for i, (key, row) in enumerate(zip(ids, ordered_rows(timing / "W-r40_timing", tpf, check, True), strict=True)):
        if row["id"] != key:
            raise ValueError("G35 opening differs")
        v = marks[key]
        if v is not None:
            if validate(v) is None:
                raise ValueError("Invalid need or change")
            values[i, :2] = list(NEEDS).index(v["need"]), list(CHANGE).index(v["change"])
        v = row["values"]
        if v is not None:
            if set(v) != {"timing"}:
                raise ValueError("Invalid timing")
            values[i, 2] = TIMES.index(v["timing"])
    data = dest / "codes.npy"
    if data.exists():
        if not np.array_equal(values, np.load(data, allow_pickle=False)):
            raise ValueError("Saved numeric roster differs")
    else:
        tmp = data.with_suffix(".partial")
        with tmp.open("wb") as stream:
            np.save(stream, values, allow_pickle=False)
        tmp.replace(data)
    write(dest / "result.json", {"card": dest.name, "rows": len(ids), "earlier": len(ids)-len(new),
          "newNeed": len(new), "needValid": int((values[:, 0] >= 0).sum()), "timingValid": tpf["valid"],
          "codesPin": lane.pin(data), "orderedPin": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
          "G24": base["rowsPin"], "G33": npf["prefixPin"], "G35": tpf["prefixPin"], "sourceOrder": meta["pin"],
          "levels": [list(NEEDS), list(CHANGE), list(TIMES)], "missing": -1,
          "limit": "This binds the workstation reader to the signed roster. Agreement requires reader B."})
    return 0
