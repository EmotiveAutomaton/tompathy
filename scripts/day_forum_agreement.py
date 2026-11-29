"""Extend the saved TP77 forum panel with G13r's completed forum suffix."""

import hashlib
import json

import numpy as np
from day_cpu import DAY
from day_standing_prefix_check import agreement
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_head_check import bound, read
from rapid_marks import digest
from rapid_q29_agreement import CLASSES, JOINS, Q29, WHO, decode
from rapid_standing_agreement import table
from word_table_lane import write

OLD = "820b8b5012480e1a0061474fcb138b81c56613f53f8b3ea3056b554182d25b4d"
PREFIX = "1dbbe71bac7943546ce1832cab53872dd5c08b299ed944cdae9d754c750a82d5"
SUFFIX = "690657c23c9370de51de1a5cc35e3ba2339c35f97490b84849cc6df04514daa3"
COMPLETE = "dac8225e0340b56222db69ed09757a6061481aac71458a145d4ae82c6f3e5b81"
JOINED = "6b9327ff7fdb89019da769134c5c40d42d446834bd8e8ef737e6101d37d6771f"


def suffix(folder, keys, first, check, expected):
    if {p.name for p in folder.glob("from-*.json")} != {
        f"from-{i:06d}.json" for i in range(first, len(keys))
    }:
        raise ValueError("Forum suffix file inventory differs")
    hs = hashlib.sha256()
    rows = []
    for i in range(first, len(keys)):
        if i == first or i % 64 == 0:
            check()
        raw = (folder / f"from-{i:06d}.json").read_bytes()
        hs.update(hashlib.sha256(raw).digest())
        (row,) = json.loads(raw)
        if row["id"] != keys[i]:
            raise ValueError("Forum suffix ordinal differs")
        rows.append(decode(row))
    if hs.hexdigest() != expected:
        raise ValueError("Forum suffix content differs")
    return np.asarray(rows, dtype=np.int8)


def run(out, check):
    previous = ROOT / "TP77-Q29-a"
    if confirmed(previous) != OLD:
        raise ValueError("Original verified comparison differs")
    old = read(bound(previous / "receipt.json", OLD))["result"]
    arm = DAY / "late/jobs/G13r"
    prefix = read(bound(arm / "W-prefix.json", PREFIX))
    done = read(bound(arm / "W/complete.json", COMPLETE))
    joined = read(bound(arm / "W-joined.json", JOINED))
    keys = [r[0] for r in read(bound(ROOT / "Q29-inputs/local-parent-joins.json", JOINS))["go"]]
    n = len(keys)
    first = prefix["nextOrdinal"]
    if (
        n != len(set(keys)) or n != 17755 or first != 17124
        or old["BReceipt"] != Q29 or prefix["firstOrdinal"] != 0 or prefix["valid"] != first
        or joined != {"job": "G13r", "prefixRows": first, "prefixValid": first,
                      "rows": n, "suffixRows": n-first, "valid": n}
        or done["rows"] != n-first or done["valid"] != n-first
        or done["inputPin"] != digest("\n".join(keys))
    ):
        raise ValueError("Different forum completion or reader roster")
    source_protocol = read(bound(ROOT / "jobs/G13-Q29/W/protocol.json", prefix["protocolPin"]))
    active_protocol = read(bound(arm / "W/protocol.json", done["protocolPin"]))
    if active_protocol != {**source_protocol, "inputPin": done["inputPin"]}:
        raise ValueError("Reader, prompt, options or widths differ")
    hs = hashlib.sha256()
    for i in range(first):
        hs.update(bytes.fromhex(prefix["files"][f"from-{i:06d}.json"]))
    if hs.hexdigest() != old["WResponsesPin"] or len(prefix["files"]) != first:
        raise ValueError("Original prefix differs from the verified comparison")
    with np.load(bound(previous / "aligned.npz", old["alignedPin"]), allow_pickle=False) as f:
        b, w = f["B"], f["W"]
        people = f["authors"][f["parent"]]
    if b.shape != (n, 2) or w.shape != (n, 2) or len(people) != n or np.any(w[first:] != -1):
        raise ValueError("Unexpected old aligned arrays or filled suffix")
    w[first:] = suffix(arm / "W", keys, first, check, SUFFIX)
    if np.any(w < 0):
        raise ValueError("Recovered W observations differ from completed valid count")
    source = {"BReceipt": Q29, "prefixComparisonReceipt": OLD, "alignmentPin": old["alignedPin"],
              "prefixPin": PREFIX, "suffixPin": SUFFIX, "completeArmPin": COMPLETE, "joinedPin": JOINED,
              "inputPin": done["inputPin"], "originalRows": first, "addedRows": n-first,
              "forumSentences": n, "writers": len(np.unique(people)), "draws": 2000}
    write(out / "input.json", source)
    builds = []
    for tag, fn in (("a", table), ("b", agreement)):
        results = {
            field: fn(x, y, people, levels, check)
            for field, x, y, levels in (
                ("change", np.sign(b[:, 0]), np.sign(w[:, 0]), ["no change", "change"]),
                ("when", b[:, 0], w[:, 0], list(CLASSES)),
                ("whose", b[:, 1], w[:, 1], list(WHO)),
            )
        }
        write(out / f"build-{tag}.json", results)
        builds.append(results)
    return source, builds
