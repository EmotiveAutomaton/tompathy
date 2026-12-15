"""Repeat the channel-key test on exactly the original word-exclusion samples."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_key_events import load_panels
from w39_leg40_gpu import WORD, documents
from w39_leg40_matrix import as_keys
from w39_week42_key_adjustment import (
    LEVELS,
    OPERATOR,
    operator,
    plain_inputs,
    rotated_bands,
    story_plain,
    story_rows,
)

PARENT = "84cffbfe13c94534ac9b753e8d81123f092a7deed31a3738c9add6aa226a58b5"
TOP = "c3382839c6774b99aab09670a6d6ba9e9c7f84b16429e86f9ff4b9125902ee74"
STORY_PARENT = "d3cb6b8c621f3016ca0a84fd48456f8e3902d4e18db65a2c79315fb378f40e1f"
ADJUSTED_PINS = {
    "events": "3a4bed4bc01978548632e4feb255d7999461e24794f47ab15e80e991b59fe637",
    "stories": "5a6460f9629836fba35976328121725012a70eddd1ace9193c92ba6d1c86ede6",
}


def channel_call(cells):
    main = [c for c in cells if c["reader"] in ("B", "W")]
    both = any(
        {c["reader"] for c in main if c["source"] == source and c["word"] == "met"} == {"B", "W"}
        for source in ADJUSTED_PINS
    )
    if both and not any(c["word"] == "missed" for c in cells):
        return "several"
    if len(main) == 4 and all(c["call"] == "one as well" for c in main):
        return "one key"
    return "could not say"


def tally(week, check):
    cells = {}
    for source, pin in ADJUSTED_PINS.items():
        check()
        unit = "TP163-TP114-b-" + source
        p = week / "cards" / unit / "result.json"
        if os.name == "nt":
            block = "30" if source == "events" else "77"
            p = week / "week42/verified" / block / (unit + ".json")
        require_pin(p, pin)
        table = lane.read(p)["tables"]
        labels = {key.split("/")[1] for key in table}
        if len(labels) != {"events": 9, "stories": 10}[source] or set(table) != {
            role + "/" + channel for role in ("B", "W", "agreed") for channel in labels
        }:
            raise ValueError("Incomplete masked table")
        for key, item in table.items():
            role, channel = key.split("/")
            cells.setdefault(channel, []).append({
                "reader": role, "source": source, "call": item["call"],
                "word": item.get("verdict", {}).get("word", "unavailable"),
            })
    if len(cells) != 10 or len(cells["SHAME"]) != 3:
        raise ValueError("Unexpected channel membership across sources")
    return {"unit": "TP163-TP114-a", "pins": ADJUSTED_PINS, "cells": cells,
            "calls": {channel: channel_call(values) for channel, values in cells.items()},
            "limit": "An agreed-mark miss vetoes several. SHAME lacks an event head and cannot meet the four-cell one-key rule."}


def run(week, name, check, *, chat_reader=None, dest=None):
    story = "-stories" in name
    target = "stories" if story else "events"
    adjusted_name = "TP163-TP114-b-" + target
    margin = 0 if story else .0054
    p = week / ("cards/TP114-b-" + target + "/result.json")
    require_pin(p, STORY_PARENT if story else PARENT)
    parent = lane.read(p)
    top = week / "jobs/Q60/top50.json"
    require_pin(top, TOP)
    if lane.read(top.parent / "done.json")["topPin"] != TOP or parent["top50Pin"] != TOP:
        raise ValueError("The original per-channel word exclusions changed")
    words = lane.read(top)
    panels, counts = load_panels(week, story, False, False, check)
    a, b = panels
    for panel in panels:
        panel["keys"] = as_keys(panel)
    if story:
        rows = story_rows(week, check)
    else:
        _, rows = documents(week)
        ids = np.load(week / "copies/carry/envent-ids.npy", allow_pickle=False)
        if ids.tolist() != [r["id"] for r in rows] or len(ids) != len(b["writer"]):
            raise ValueError("The masked evaluation roster differs")
    tokens = [set(WORD.findall(r["text"].casefold())) for r in rows]
    masks = {ch: np.array([s.isdisjoint(words[ch]) for s in tokens]) for ch in b["labels"]}
    adj = name == adjusted_name or name.endswith("-adj")
    pins = {"parent": lane.pin(p), "operator": OPERATOR, "words": TOP, "carry": lane.pin(week / "copies/carry/manifest.json"),
            "timing": lane.pin(week / "copies/key-timing.json")}
    missing = {}
    if adj:
        missing, pins["appraisals"] = story_plain(week, panels, rows) if story else plain_inputs(week, panels)
    if chat_reader is not None:
        from w39_week42_chat_transfer import change_chat

        change_chat(week, a, chat_reader, pins)
    folder = dest if dest is not None else week / "cards" / name
    op = operator(week, adj)
    for key, old in parent["tables"].items():
        role, ch = key.split("/")
        keep = masks[ch]
        valid = keep & op._valid(b["keys"][role], b["y"][:, b["labels"].index(ch)])
        if (int(keep.sum()), int(valid.sum()), len(set(b["writer"][valid]))) != (
            old["retainedBeforeMarkExclusions"], old["texts"], old["writers"]
        ):
            raise ValueError("Original masked text or writer census differs for " + key)
    if name != adjusted_name:
        data = rotated_bands(week, name, check, prepared=(parent, panels, counts, missing, pins),
                             masks=masks, adjusted_parent=adjusted_name)
        data["method"] += " Each channel uses its own original 50-word exclusion on the evaluation sample."
        return data
    table = {}
    for key, old in parent["tables"].items():
        check()
        role, ch = key.split("/")
        keep = masks[ch]
        cell = {k: old[k] for k in ("retainedBeforeMarkExclusions", "texts", "writers")}
        cell["originalCall"] = old["call"]
        if "result" not in old:
            cell.update(call="could not say", reason=old["reason"])
        else:
            f = folder / (role + "-" + ch + ".json")
            if f.exists():
                saved = lane.read(f)
                if saved["pins"] != pins or saved["key"] != key:
                    raise ValueError("Saved masked key fit has different inputs")
                z = saved["result"]
            else:
                z = op.run(a["y"][:, a["labels"].index(ch)], a["keys"][role],
                           b["y"][keep, b["labels"].index(ch)], {k: v[keep] for k, v in b["keys"][role].items()},
                           b["writer"][keep], LEVELS, B=2000, seed=23)
                lane.write(f, {"pins": pins, "key": key, "result": z})
            if (z["n_fit"], z["n_new"], z["n_clusters_new"]) != (old["result"]["n_fit"], cell["texts"], cell["writers"]):
                raise ValueError("Adjusted model lost original eligible observations")
            cell.update(result=z, originalDifference=old["result"]["diff_SEV_ONE"],
                        call="several" if z["diff_SEV_ONE_lo"] > 0 else "one as well" if z["diff_SEV_ONE_hi"] <= margin else "could not say",
                        verdict=op.verdict(z, "several_beats_one"))
        table[key] = cell
    return {"unit": name, "pins": pins, "counts": counts, "missingPlain": missing, "tables": table,
            "method": f"Use the original channel-specific masks on held-out {target} only. Add length and signed pleasantness to every model trained on chat. Retain the original samples, single-need selection rules, confidence intervals and the {margin} equivalence margin.",
            "limit": parent["limit"]}


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
        raise RuntimeError("The masked channel comparison stopped before its aggregate")
    data = lane.read(out)
    if data["unit"] != name or data["pins"]["parent"] != (STORY_PARENT if "-stories" in name else PARENT):
        raise ValueError("The original masked channel source differs")
    return data


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               run(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
