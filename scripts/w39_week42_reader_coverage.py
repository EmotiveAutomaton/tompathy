"""Explain missing local answers from the frozen ledgers without reading any vote or recoding."""

import json
import re

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week42_topup_gpu import inputs, sides


def lengths(items, pair):
    # A G63 side includes a common asker turn. Count words of the answer turns only.
    def count(t):
        if not pair:
            return len(t.split())
        turns = t.split("\n\nASKER:\n")
        return sum(len(x.partition("\nANSWER:\n")[2].split()) for x in turns)

    return np.array([count(r["text"]) for r in items])


def coverage(valid, words, pair):
    bins = np.searchsorted(np.quantile(words, [0.25, 0.5, 0.75]), words, side="left")
    result = {
        "quartiles": [
            {"rows": int((bins == k).sum()), "valid": int(valid[bins == k].sum())}
            for k in range(4)
        ]
    }
    if pair:
        v = valid.reshape(-1, 2)
        diff = words[::2] - words[1::2]
        a = ~v[:, 0] & v[:, 1]
        b = ~v[:, 1] & v[:, 0]
        result.update(
            both=int(v.all(1).sum()),
            neither=int((~v).all(1).sum()),
            longerMissing=int(((a & (diff > 0)) | (b & (diff < 0))).sum()),
            shorterMissing=int(((a & (diff < 0)) | (b & (diff > 0))).sum()),
            tiedMissing=int(((a | b) & (diff == 0)).sum()),
        )
    return result


def audit(week, name, check):
    job = name.split("-")[1]
    folder = week / "jobs" / job
    done = lane.read(folder / "done.json")
    root = week / "week42/inputs"
    pair = job == "G63"
    if pair:
        source = root / "arena-second/gate300.jsonl"
        rows = inputs(source, done["sourcePin"], 300, ("prompt", "a", "b"))
        items = sides(rows, ("a", "b"))
    else:
        source = root / "outcome-labels/blind.jsonl"
        rows = inputs(source, done["sourcePin"], 60, ("wording",))
        items = [{"id": r["id"], "text": r["wording"]} for r in rows]
    if done["orderPin"] != hash_ids(r["id"] for r in rows):
        raise ValueError("Reader source order differs")
    words = lengths(items, pair)
    panels = {}
    joint = np.ones(len(items), bool)
    for kind, proof in done["arms"].items():
        check()
        p = folder / ("W-" + kind)
        require_pin(p / "rows.jsonl", proof["rowsPin"])
        require_pin(p / "protocol.json", proof["protocolPin"])
        meta = lane.read(p / "protocol.json")
        if (
            meta["inputPin"] != hash_ids(x["id"] for x in items)
            or meta["options"]["num_ctx"] != 4096
        ):
            raise ValueError("Reader input or budget differs")
        prompt = meta["prompt"]
        valid = np.zeros(len(items), bool)
        empty = budget = rejected = 0
        with (p / "rows.jsonl").open(encoding="utf8") as stream:
            for i, (r, x) in enumerate(
                zip(map(json.loads, stream), items, strict=True)
            ):
                if (r["index"], r["id"], r["binding"]) != (
                    i,
                    x["id"],
                    proof["protocolPin"],
                ):
                    raise ValueError("Mismatched response")
                text = (
                    prompt + x["text"]
                    if pair
                    else prompt.replace("[wording]", x["text"], 1)
                )
                blank = not x["text"].strip()
                skipped = blank or len(text.encode()) + 320 > 4096
                valid[i] = r["values"] is not None
                if skipped:
                    if (
                        valid[i]
                        or r["responseHash"] is not None
                        or r["reason"] != "empty or full context uncertified"
                    ):
                        raise ValueError("Unexpected recorded skip")
                    empty += int(blank)
                    budget += int(not blank)
                elif not re.fullmatch("[a-f0-9]{64}", r["responseHash"] or ""):
                    raise ValueError("Missing model response hash")
                elif not valid[i]:
                    if r["reason"] != "outside registered answers":
                        raise ValueError("Unknown rejection reason")
                    rejected += 1
        if int(valid.sum()) != proof["valid"] or proof["rows"] != len(items):
            raise ValueError("Coverage differs")
        panels[kind] = dict(
            coverage(valid, words, pair),
            valid=int(valid.sum()),
            empty=empty,
            budget=budget,
            outsideSchema=rejected,
        )
        joint &= valid
    return {
        "parent": job,
        "rows": len(items),
        "panels": panels,
        "joint": int(joint.sum()),
        "jointCoverage": coverage(joint, words, pair),
        "sourcePin": done["sourcePin"],
        "parentPin": lane.pin(folder / "done.json"),
        "role": "exploratory",
    }
