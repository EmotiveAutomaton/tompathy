"""One conversation order for Q51 and its first 50,000 workstation messages."""

import gzip
import hashlib
import json
import os
import zipfile

import word_table_lane as lane
from day_archive_jobs import AREA, FILES, WIKI, opaque
from rapid_gpu import require_pin
from w39_rosters import copied
from w39_standing_inputs import Q33_RECEIPT

NAME = "G27-order"
TOTAL = 391294
PREFIX = 50000
SALT_PIN = "78d0a2eb57382635c9746b480b57aa63b16a83b94cf7e2d9ede21530ab655f22"


def group_conversations(messages, expected, check):
    """Keep first archive appearance between conversations and archive order within each."""
    groups = {}
    seen = set()
    for i, msg in enumerate(messages):
        if i % 512 == 0:
            check()
        key = msg["id"]
        if key in seen or not key or not msg["conversation"] or not isinstance(msg["text"], str):
            raise ValueError("Invalid or repeated talk-page message")
        seen.add(key)
        groups.setdefault(msg["conversation"], []).append({"id": key, "text": msg["text"]})
    if len(seen) != expected:
        raise ValueError("Talk-page roster count differs")
    return [msg for group in groups.values() for msg in group]


def ordered_rows(week, check):
    original = week.parent / "day-20261128"
    salt = original / "archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    require_pin(original / "archive-b/jobs/Q33/receipt.json", Q33_RECEIPT)
    require_pin(AREA / WIKI, FILES[WIKI])
    secret = salt.read_bytes()
    with zipfile.ZipFile(AREA / WIKI) as archive, archive.open("wiki-corpus/utterances.jsonl") as stream:
        messages = ({"id": opaque(secret, "message", row["id"]),
                     "conversation": opaque(secret, "conversation", row["root"]), "text": row["text"]}
                    for row in map(json.loads, stream))
        return group_conversations(messages, TOTAL, check)


def id_pin(rows):
    return hashlib.sha256("\n".join(row["id"] for row in rows).encode()).hexdigest()


def prepare(week, check):
    folder = week / "copies"
    folder.mkdir(exist_ok=True, parents=True)
    file = folder / (NAME + ".jsonl.gz")
    marker = folder / (NAME + ".json")
    rows = ordered_rows(week, check)
    prefix = rows[:PREFIX]
    proof = {"file": file.name, "rows": PREFIX, "fullRows": TOTAL, "fullOrderPin": id_pin(rows),
             "prefixOrderPin": id_pin(prefix), "archivePin": FILES[WIKI], "Q33Receipt": Q33_RECEIPT,
             "order": "First conversation appearance, then original archive order inside each conversation."}
    partial = file.with_suffix(".partial")
    with partial.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as out:
        for i, row in enumerate(prefix):
            if i % 512 == 0:
                check()
            out.write((json.dumps(row, ensure_ascii=False) + "\n").encode())
    proof["pin"] = lane.pin(partial)
    if marker.exists() and lane.read(marker) != proof:
        raise ValueError("Existing talk-page transfer manifest differs")
    if file.exists():
        require_pin(file, proof["pin"])
        partial.unlink()
    else:
        os.replace(partial, file)
    if not marker.exists():
        lane.write(marker, proof)


def roster(week, job, check):
    marker = lane.read(week / "copies" / (NAME + ".json"))
    if (marker["rows"], marker["fullRows"], marker["archivePin"], marker["Q33Receipt"]) != (
        PREFIX, TOTAL, FILES[WIKI], Q33_RECEIPT
    ):
        raise ValueError("Talk-page receipt differs from the registered source")
    if job == "G27":
        rows = copied(week, NAME)
        if any(set(row) != {"id", "text"} for row in rows):
            raise ValueError("Unexpected workstation transfer fields")
    elif job == "Q51":
        rows = ordered_rows(week, check)
        if id_pin(rows) != marker["fullOrderPin"]:
            raise ValueError("Full conversation order differs")
    else:
        raise ValueError("Unexpected talk-page reader")
    if id_pin(rows[:PREFIX]) != marker["prefixOrderPin"]:
        raise ValueError("Workstation prefix differs from Spark conversation order")
    return rows
