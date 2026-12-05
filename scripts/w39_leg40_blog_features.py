"""Bind all saved B feature segments to the original blog roster for TP105(b)."""

import gzip
import hashlib
import json
from collections import Counter
from itertools import chain

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write


def lines(path):
    with gzip.open(path, "rt", encoding="utf8") as f:
        yield from map(json.loads, f)


def compact(path, expected):
    receipt = path / "receipt.json"
    require_pin(receipt, expected)
    proof = lane.read(receipt)
    if not (proof["nativeExited"] and proof["priorLocksReleased"]):
        raise ValueError("Missing original exit or release")
    data = path / "whole-authors.jsonl.gz"
    require_pin(data, proof["compactPin"])
    count = valid = 0
    for ordinal, key, value, _ in lines(data):
        count += 1
        valid += value is not None
        yield ordinal, key, value
    if (count, valid) != (proof["rows"], proof["valid"]):
        raise ValueError("Original complete-author count changed")


def partial(folder, roster_pin):
    require_pin(folder / "protocol.json", "7494f34c9131a3adfc045be215368172a4dfdb0785a814f404b3b3ff170f28c1")
    files = sorted(folder.glob("row-*.json"))
    if len(files) != 297:
        raise ValueError("Partial Q24b boundary differs")
    for i, f in enumerate(files):
        row = lane.read(f)
        binding = row["binding"]
        if (f.name != f"row-{i:06}.json" or row["index"] != i or binding["ordinal"] != 3522
                or binding["rosterPin"] != roster_pin or binding["modelPin"] != lane.B[1]
                or binding["role"] != "B" or binding["job"] != "Q24b" or binding["start"] != 0):
            raise ValueError("Partial Q24b readout differs")
        yield 3522, row["id"], row["values"]


def suffix(path):
    proof = lane.read(path / "done.json")
    data = path / "rows.jsonl"
    require_pin(data, proof["rowsPin"])
    with data.open(encoding="utf8") as f:
        for row in map(json.loads, f):
            yield None, row["id"], row["values"]["B-features"]


def feature_sources(week):
    old = week.parent / "week-20261122"
    original = old / "Q24-return-20261127-a"
    cut = week.parent / "rapid-20261127/Q24b-return-cutoff"
    job = week / "jobs/Q24b"
    roster = old / "Q24-roster-a.jsonl.gz"
    rp = "dd5579d130c2fa4b415e862c17aca6574cc78e7ec460d3c4fc45e542e60277fd"
    require_pin(roster, rp)
    require_pin(old / "jobs/Q24b/failed.json", "2a857121923ef646364463a2e90de1015d5a5023d857e6ada41a3b6aa9012d7a")
    require_pin(job / "done.json", "73c4afbc18fe590d7f58bc31ffad2d3eed52636bcc478c022d0ef6783e5a5024")
    sources = chain(compact(original, "9403c28730500a1e9a1f5597b4d1c19423774464ffb4d10c1c24de6b2148fcd2"),
                    compact(cut, "ca713a9f5408fa3084412c50b9ec1589c06a947e9c144a8774406b73cd5132f1"),
                    partial(old / "jobs/Q24b/author-03522/from-0/B", rp), suffix(job))
    return roster, rp, sources, [lane.pin(p / "receipt.json") for p in (original, cut)] + [lane.pin(job / "done.json")]


def measure(week, check):
    roster, rp, sources, receipts = feature_sources(week)
    order = week / "copies/blog-order.json"
    proof = lane.read(order)
    chrono = order.parent / proof["file"]
    require_pin(chrono, proof["pin"])
    dated = {key for group in lines(chrono) for key in group}
    if len(dated) != proof["rows"]:
        raise ValueError("Chronological opening order differs")
    seen = set()
    counts = Counter()
    digest = hashlib.sha256()
    for author, group in enumerate(lines(roster)):
        check()
        valid = ordered = 0
        for k, _ in group:
            ordinal, key, value = next(sources)
            if key != k or key in seen or (ordinal is not None and ordinal != author):
                raise ValueError("Feature rows and original author boundaries differ")
            seen.add(key)
            digest.update((key + "\n").encode())
            if value is None:
                continue
            if len(value) != 8 or any(type(v) != int or not 1 <= v <= 5 for v in value):
                raise ValueError("Feature answers are not eight integers on the original 1–5 scale")
            valid += 1
            ordered += key in dated
        counts["authors"] += 1
        counts["rows"] += len(group)
        counts["valid"] += valid
        if valid >= 100:
            counts["eligibleAuthors"] += 1
            counts["eligibleRows"] += valid
            counts["datedEligibleRowsInCappedOrder"] += ordered
            counts["eligibleAuthorsWithCompleteCappedOrder"] += int(ordered == valid)
    if next(sources, None) is not None or counts["rows"] != 372842 or not dated.issubset(seen):
        raise ValueError("Incomplete or extra feature ledger")
    write(week / "cards/TP128-blog-intake/result.json", {
        "card": "TP128-blog-intake", "counts": dict(counts), "rosterPin": rp,
        "orderPin": digest.hexdigest(), "sourceReceipts": receipts,
        "parts": [207795, 33047, 297, 131703], "limit": "Coverage counts only. The Q45 chronological file keeps at most 200 openings per author. TP105(b) still needs its full parity order, 100-topic adjustment and rotated comparisons.",
    })
    return 0
