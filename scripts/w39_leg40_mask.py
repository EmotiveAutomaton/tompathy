"""TP114(b) applies the unchanged TP100 rules to texts without the head's fifty words."""

import json

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_key_events import load_panels
from w39_leg40 import write
from w39_leg40_gpu import WORD, documents
from w39_leg40_matrix import as_keys
from w39_rosters import copied, marked


def measure(week, name, check):
    import op_keys_carry as op

    story = name == "TP114-b-stories"
    target = "stories" if story else "events"
    out = week / "cards" / name
    source = week / "jobs/Q60"
    receipt = lane.read(source / "done.json")
    require_pin(source / "top50.json", receipt["topPin"])
    words = lane.read(source / "top50.json")
    (a, b), counts = load_panels(week, story, False, False, check)
    if story:
        rows = (
            copied(week, "Q30-change")
            if (week / "copies/Q30-change.json").exists()
            else marked(week, check)
        )
        with (week / "jobs/Q43/rows.jsonl").open(encoding="utf8") as stream:
            if [json.loads(l)["id"] for l in stream] != [r["id"] for r in rows]:
                raise ValueError("Story mark and original text order differ")
    else:
        _, rows = documents(week)
        ids = np.load(week / "copies/carry/envent-ids.npy", allow_pickle=False)
        if ids.tolist() != [r["id"] for r in rows]:
            raise ValueError("Original event and feature order differ")
    if len(rows) != len(b["writer"]):
        raise ValueError("Filtered-text roster differs")
    tokens = [set(WORD.findall(r["text"].casefold())) for r in rows]
    levels = list(range(list(NEEDS).index("none")))
    tables = {}
    for label in b["labels"]:
        check()
        blocked = set(words[label])
        keep = np.asarray([s.isdisjoint(blocked) for s in tokens])
        ix, iy = a["labels"].index(label), b["labels"].index(label)
        for role, ka in as_keys(a).items():
            check()
            cell = out / "cells" / (role + "-" + label + ".json")
            if not cell.exists():
                kb = as_keys(b)[role]
                valid = keep & op._valid(kb, b["y"][:, iy])
                nr, nw = int(valid.sum()), len(np.unique(b["writer"][valid]))
                item = {
                    "texts": nr,
                    "writers": nw,
                    "retainedBeforeMarkExclusions": int(keep.sum()),
                }
                if nr < 500 or nw < 200:
                    item["call"] = "could not say"
                    item["reason"] = "Fewer than 500 eligible texts or 200 writers"
                else:
                    rotations = []
                    for d, j, mask in ((a, ix, slice(None)), (b, iy, keep)):
                        x = d["x"][mask]
                        rotated = np.empty((200, len(x)))
                        for k in range(200):
                            if k % 10 == 0:
                                check()
                            rotated[k] = (
                                x @ heads(d["w"][j : j + 1], "TP100", "rot", k)[0]
                            )
                        rotations.append(rotated)
                    result = op.run(
                        a["y"][:, ix],
                        ka,
                        b["y"][keep, iy],
                        {k: v[keep] for k, v in kb.items()},
                        b["writer"][keep],
                        levels,
                        y_fit_rot=rotations[0],
                        y_new_rot=rotations[1],
                        B=2000,
                        seed=23,
                    )
                    item["result"] = result
                    item["verdict"] = op.verdict(result, "several_beats_one")
                    m = 0 if story else 0.0054
                    lo, hi = result["diff_SEV_ONE_lo"], result["diff_SEV_ONE_hi"]
                    item["call"] = (
                        "several"
                        if lo is not None and lo > 0
                        else "one as well"
                        if hi is not None and hi <= m
                        else "could not say"
                    )
                write(cell, item)
            tables[role + "/" + label] = lane.read(cell)
            write(
                out / "progress.json",
                {"cells": len(tables), "total": 3 * len(b["labels"])},
            )
    write(
        out / "result.json",
        {
            "card": name,
            "counts": counts,
            "tables": tables,
            "source": target,
            "top50Pin": receipt["topPin"],
            "limit": "The channel’s fifty highest-scoring words were excluded from evaluation texts. Both need and timing are reader judgments.",
        },
    )
    return 0
