"""Recover only unambiguous report timing from the pinned original B and W sentence marks."""

import gzip
import hashlib
import json
import os

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

SENTENCE_RECEIPT = "2785c2963d8abe38f2b9ea1002fa7084f92baf70714f559d56222e6ad3ea6dc1"
WORKSTATION_NEEDS = "968afa401541b899aa3a32808df1a8cc31406a7baf0d67b943bf9608c62d8c1d"


def unanimous(parents, raw, counts):
    if (
        not np.array_equal(np.bincount(parents, minlength=len(counts)), counts)
        or not np.isin(raw, [-1, 0, 1, 2, 3]).all()
    ):
        raise ValueError("Invalid registered sentence roster or timing label")
    labels = np.minimum(raw, 2)
    low = np.full(len(counts), 4, dtype=int)
    high = np.full(len(counts), -2, dtype=int)
    np.minimum.at(low, parents, labels)
    np.maximum.at(high, parents, labels)
    return np.where((low == high) & (low >= 0), high, -1).astype("int8")


def prepare(week, check):
    from day_gpu import MANIFEST
    from day_need import CHANGE, NEEDS
    from rapid_inputs import key

    folder = week / "copies"
    old = week.parent / "rapid-20261127"
    short = old / "TP65-inputs-a"
    require_pin(short / "receipt.json", SENTENCE_RECEIPT)
    ref = lane.read(short / "receipt.json")["result"]["files"]["aligned.npz"]
    require_pin(short / "aligned.npz", ref)
    w = week.parent / "day-20261128/G16-verification"
    require_pin(w / "binding.json", WORKSTATION_NEEDS)
    binding = lane.read(w / "binding.json")
    if binding["changeOrder"] != list(CHANGE) or binding["needOrder"] != list(NEEDS):
        raise ValueError("Workstation need label order changed")
    require_pin(w / "marks.npy", binding["arrayPin"])
    wmarks = np.load(w / "marks.npy", allow_pickle=False)
    require_pin(old / "inputs/inputs.json", MANIFEST)
    roster = lane.read(old / "inputs/inputs.json")
    carry = lane.read(folder / "carry/manifest.json")
    ordered, values, counts = [], {}, {}
    with np.load(short / "aligned.npz", allow_pickle=False) as a:
        parent, marks, ns = a["parents"], a["marks"], a["counts"]
        codes = np.column_stack([unanimous(parent, marks[:, j, 0], ns) for j in (0, 1)])
        origins, native = a["source"], a["original"]
    for panel in ("ed", "envent"):
        check()
        path = old / "inputs" / (panel + ".jsonl.gz")
        require_pin(path, roster["files"][path.name])
        with gzip.open(path, "rt", encoding="utf8") as stream:
            incoming = [r["id"] for r in map(json.loads, stream)]
        wd = dict(
            zip(
                incoming,
                wmarks[len(ordered) : len(ordered) + len(incoming)],
                strict=True,
            )
        )
        ordered.extend(incoming)
        path = folder / "carry" / (panel + "-ids.npy")
        require_pin(path, carry["files"][path.name])
        ids = np.load(path, allow_pickle=False)
        if set(ids) != set(wd) or len(wd) != len(ids):
            raise ValueError("Original need roster differs")
        use = origins == panel
        timing = {
            key(panel, original): pair
            for original, pair in zip(native[use], codes[use], strict=True)
        }
        if not set(timing) <= set(ids) or len(timing) != use.sum():
            raise ValueError("Original timing roster differs")
        t = np.array([timing.get(i, [-1, -1]) for i in ids], dtype=np.int8)
        values[panel + "Timing"] = t
        values[panel + "WNeed"] = np.array([wd[i] for i in ids])
        values[panel + "Ids"] = ids
        counts[panel] = {
            "reports": len(ids),
            "noSentenceRoster": len(ids) - len(timing),
            "usableB": int((t[:, 0] >= 0).sum()),
            "usableW": int((t[:, 1] >= 0).sum()),
        }
    if (
        hashlib.sha256("\n".join(ordered).encode()).hexdigest()
        != binding["orderedInputPin"]
    ):
        raise ValueError(
            "Workstation need marks no longer align with the original full roster"
        )
    out = folder / "key-timing.npz"
    tmp = out.with_suffix(".partial")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, **values)
    os.replace(tmp, out)
    lane.write(
        folder / "key-timing.json",
        {
            "pin": lane.pin(out),
            "file": out.name,
            "counts": counts,
            "timingSource": ref,
            "needSource": binding["arrayPin"],
            "rule": "All sentences must have a valid mark and agree after already/ongoing collapse to landed. Mixed, incomplete and absent reports receive -1.",
        },
    )
