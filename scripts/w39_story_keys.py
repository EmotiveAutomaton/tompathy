"""Bind the two independent need marks to the same original marked story sentences."""

import json

import numpy as np
import week_spark as fit
import word_table_lane as lane
from day_need import CHANGE, NEEDS
from rapid_gpu import require_pin
from w39_anxiety_loss import outside_tags
from w39_cards import CHANNELS
from w39_key_events import arm_inputs
from w39_rosters import stories
from w39_story import panel


def held_panel(week, check, *, keep_tags=False, include_scores=False):
    full, _, _, _, _, _, x, weights, _, _, *original_scores = panel(week, check, include_sentence_scores=include_scores)
    _, parts, folder, receipt = stories(week)
    when, selected = [], []
    offset = 0
    for path in sorted((folder / "sentence").glob("from-*.json")):
        check()
        require_pin(path, receipt["artifacts"]["sentence/" + path.name])
        for row in lane.read(path):
            if parts[offset]["id"] != row["id"]:
                raise ValueError("Changed Q30 sentence order")
            value = row["values"]
            if value and value["change"] is True:
                selected.append(offset)
                when.append(
                    {"none": 0, "ahead": 1, "already": 2, "ongoing": 2}[value["when"]]
                )
            offset += 1
    if offset != len(parts) or len(selected) != 25910:
        raise ValueError("Changed Q30 change-mark roster")
    who = {r["id"]: r["writer"] for r in full}
    writer = np.unique([who[parts[i]["story"]] for i in selected], return_inverse=True)[
        1
    ]
    keys = {}
    for role, job in (("B", "Q43"), ("W", "G20")):
        dest = week / "jobs" / job
        done = lane.read(dest / "done.json")
        require_pin(dest / "rows.jsonl", done["rowsPin"])
        marks = []
        with (dest / "rows.jsonl").open(encoding="utf8") as stream:
            for i, row in zip(selected, map(json.loads, stream), strict=True):
                if row["id"] != parts[i]["id"]:
                    raise ValueError("Need marks disagree with original Q30 order")
                value = row["values"][role + "-need"]
                marks.append(
                    (-1, -1)
                    if value is None
                    else (
                        list(NEEDS).index(value["need"]),
                        list(CHANGE).index(value["change"]),
                    )
                )
        keys[role] = arm_inputs(np.asarray(when), np.array(marks))
    tags = fit.MODELS / "tags.npz"
    require_pin(tags, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"])
    with np.load(tags, allow_pickle=False) as f:
        residual = weights if keep_tags else outside_tags(weights, f["weights"])
    x = x[selected]
    counts = {
        "sentences": len(selected),
        "writers": len(np.unique(writer)),
        "allSentences": len(parts),
        "valid": {role: int((v["need"] >= 0).sum()) for role, v in keys.items()},
    }
    return {
        "x": x,
        "w": residual,
        "y": x @ residual.T,
        **({"scores": original_scores[0][selected]} if include_scores else {}),
        "keys": keys,
        "labels": list(CHANNELS),
        "writer": writer,
    }, counts
