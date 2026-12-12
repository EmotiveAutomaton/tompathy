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
)

PARENT = "84cffbfe13c94534ac9b753e8d81123f092a7deed31a3738c9add6aa226a58b5"
TOP = "c3382839c6774b99aab09670a6d6ba9e9c7f84b16429e86f9ff4b9125902ee74"
ADJUSTED = "TP163-TP114-b-events"


def run(week, name, check):
    p = week / "cards/TP114-b-events/result.json"
    require_pin(p, PARENT)
    parent = lane.read(p)
    top = week / "jobs/Q60/top50.json"
    require_pin(top, TOP)
    if lane.read(top.parent / "done.json")["topPin"] != TOP or parent["top50Pin"] != TOP:
        raise ValueError("The original per-channel word exclusions changed")
    words = lane.read(top)
    panels, counts = load_panels(week, False, False, False, check)
    a, b = panels
    for panel in panels:
        panel["keys"] = as_keys(panel)
    _, rows = documents(week)
    ids = np.load(week / "copies/carry/envent-ids.npy", allow_pickle=False)
    if ids.tolist() != [r["id"] for r in rows] or len(ids) != len(b["writer"]):
        raise ValueError("The masked evaluation roster differs")
    tokens = [set(WORD.findall(r["text"].casefold())) for r in rows]
    masks = {ch: np.array([s.isdisjoint(words[ch]) for s in tokens]) for ch in b["labels"]}
    adj = name == ADJUSTED or name.endswith("-adj")
    pins = {"parent": PARENT, "operator": OPERATOR, "words": TOP, "carry": lane.pin(week / "copies/carry/manifest.json"),
            "timing": lane.pin(week / "copies/key-timing.json")}
    missing = {}
    if adj:
        missing, pins["appraisals"] = plain_inputs(week, panels)
    op = operator(week, adj)
    for key, old in parent["tables"].items():
        role, ch = key.split("/")
        keep = masks[ch]
        valid = keep & op._valid(b["keys"][role], b["y"][:, b["labels"].index(ch)])
        if (int(keep.sum()), int(valid.sum()), len(set(b["writer"][valid]))) != (
            old["retainedBeforeMarkExclusions"], old["texts"], old["writers"]
        ):
            raise ValueError("Original masked text or writer census differs for " + key)
    if name != ADJUSTED:
        data = rotated_bands(week, name, check, prepared=(parent, panels, counts, missing, pins),
                             masks=masks, adjusted_parent=ADJUSTED)
        data["method"] += " Each channel uses its own original 50-word exclusion on the event evaluation sample."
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
            f = week / "cards" / name / (role + "-" + ch + ".json")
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
                        call="several" if z["diff_SEV_ONE_lo"] > 0 else "one as well" if z["diff_SEV_ONE_hi"] <= .0054 else "could not say",
                        verdict=op.verdict(z, "several_beats_one"))
        table[key] = cell
    return {"unit": name, "pins": pins, "counts": counts, "missingPlain": missing, "tables": table,
            "method": "Use the original channel-specific masks on the events only. Add length and signed pleasantness to every model trained on chat. Retain all original samples, fits, single-need selection rules, confidence intervals and the .0054 equivalence margin.",
            "limit": parent["limit"]}


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
        raise RuntimeError("The masked channel comparison stopped before its aggregate")
    data = lane.read(out)
    if data["unit"] != name or data["pins"]["parent"] != PARENT:
        raise ValueError("The original masked channel source differs")
    return data


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               run(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
