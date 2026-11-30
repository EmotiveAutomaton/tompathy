"""Reconcile the frozen Round 39 TP75 prefix with both saved workstation segments."""

import hashlib
import json

from rapid_head_check import bound, read
from rapid_q29_agreement import decode
from rapid_q31_agreement import prepare as agreement

PREFIX = 31476
CUTOFF = "db39a54ceb4a110c7dad8c90969b0618f81137d280cb665dc5e65a233dc11429"
PROTOCOL = "e556a7c8dbe7557d5cfeaba6a08f3070bb658f811a0d15fd2ccf254e946584b7"


def append_saved(folder, target, ids, first, end, check):
    if not 0 <= first < end <= len(ids) or len(target) != len(ids):
        raise ValueError("Invalid saved sentence prefix")
    digest = hashlib.sha256()
    for i in range(first, end):
        if i % 128 == 0:
            check()
        blob = (folder / f"from-{i:06}.json").read_bytes()
        batch = json.loads(blob)
        if len(batch) != 1 or batch[0]["id"] != ids[i]:
            raise ValueError("Continuation does not match the original B sentence order")
        target[i] = decode(batch[0])
        digest.update(hashlib.sha256(blob).digest())
    return digest.hexdigest()


def prepare(week, check):
    day = week.parent / "day-20261128"
    source = read(bound(day / "cutoff-verified.json", CUTOFF))["G13r"]
    folder = day / "late/jobs/G13r/sentence"
    bound(folder / "protocol.json", PROTOCOL)
    released = source["released"]
    if not all(released[k] for k in ("childWaited", "nativeExited", "sharedLeaseReacquired")):
        raise ValueError("The workstation continuation lacks a verified release")
    if source["savedBlogRows"] < PREFIX:
        raise ValueError("Fewer durable rows than the registered prefix")

    def extend(target, ids, first, guard):
        if first != source["prefix"] or first != 11179 or len(ids) != 82548:
            raise ValueError("Original segment or full B roster differs")
        pin = append_saved(folder, target, ids, first, PREFIX, guard)
        return PREFIX, dict(originalRows=first, appendedRows=PREFIX-first,
                            usedRows=PREFIX, availableRows=source["savedBlogRows"],
                            cutoffPin=CUTOFF, protocolPin=PROTOCOL, orderedFileHashesPin=pin)

    out = week / "cards/TP75-blog-agreement"
    out.mkdir(parents=True, exist_ok=True)
    if (out / "table.json").exists():
        raise FileExistsError("A completed agreement table already exists")
    return agreement(out, check, extend_prefix=extend)
