"""Load the first 30,000 Q45 openings in order for the workstation G24 reader."""

import gzip
import hashlib
import json
from itertools import chain, islice

import word_table_lane as lane
from rapid_gpu import require_pin


def first_openings(groups, count):
    ordered = list(islice(chain.from_iterable(groups), count))
    if len(ordered) != count or len(set(ordered)) != count:
        raise ValueError("Short or repeated blog opening in Q45 prefix")
    return ordered


def roster(week, check):
    src = week.parent / "week-20261122"
    manifest = src / "Q20-inputs-a/receipt.json"
    require_pin(manifest, "84894f9adaa02ad4b51c6078573c6633d8d73be85e91965b5e1644ee646fbb54")
    order = week / "copies/blog-order.json"
    require_pin(order, "279324d0c42f716ab95b1c2fabc523c582cb6f85fbe577f317e75d131746197c")
    file = week / "copies/blog-order.jsonl.gz"
    require_pin(file, lane.read(order)["pin"])
    with gzip.open(file, "rt", encoding="utf8") as stream:
        ordered = first_openings(map(json.loads, stream), 30000)
    if hashlib.sha256("\n".join(ordered).encode()).hexdigest() != (
        "289f27b81214c507cd86f31e677d06c68c49d1731ed28ef50c7338ecb6eb84d3"
    ):
        raise ValueError("G24 differs from the verified first 30,000 Q45 openings")
    return opening_texts(week, ordered, check)


def opening_texts(week, ordered, check):
    src = week.parent / "week-20261122"
    manifest = src / "Q20-inputs-a/receipt.json"
    require_pin(manifest, "84894f9adaa02ad4b51c6078573c6633d8d73be85e91965b5e1644ee646fbb54")
    needed = set(ordered)
    lookup = {}
    file = src / "Q24-roster-a.jsonl.gz"
    require_pin(file, "dd5579d130c2fa4b415e862c17aca6574cc78e7ec460d3c4fc45e542e60277fd")
    with gzip.open(file, "rt", encoding="utf8") as stream:
        for author in map(json.loads, stream):
            for ident, key in author:
                if ident in needed:
                    if ident in lookup:
                        raise ValueError("Repeated original opening")
                    lookup[ident] = key
    if lookup.keys() != needed:
        raise ValueError("Original opening keys incomplete")
    missing = set(lookup.values())
    texts = {}
    for name, pin in sorted(lane.read(manifest)["shards"].items()):
        check()
        file = manifest.parent / "spark-inputs" / name
        require_pin(file, pin)
        with gzip.open(file, "rt", encoding="utf8") as stream:
            for key, text in map(json.loads, stream):
                if key in missing:
                    if hashlib.sha256(text.encode()).hexdigest() != key:
                        raise ValueError("Original opening text differs")
                    texts[key] = text
                    missing.remove(key)
        if not missing:
            break
    if missing:
        raise ValueError("Original opening texts incomplete")
    return [{"id": ident, "text": texts[lookup[ident]]} for ident in ordered]
