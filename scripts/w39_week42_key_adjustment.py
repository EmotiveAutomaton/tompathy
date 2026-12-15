"""Fit the original chat-to-event channel rules with length and signed pleasantness in every rule."""

import importlib.util
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_key_events import load_panels
from w39_selected_field import roster
from w39_week42_cards import old_panels
from w39_week42_lead import answer_panel
from w39_week42_loss_bands import band_row
from w39_week42_parent_pairs import signed

PARENT = "04fa38ede54565b0f03c183eec70f6fa9d805bc184ab4e33241a4552d96b12cc"
FILE = "c05d5eee83acf1ed37fa8391016e34799f3e081606af8dcf6d8df7e52ba54d4f"
OPERATOR = "709ce22a75bd61fb90c86ace08570c64f2b536ebb4045e6e231f79b881bfca3f"
PARENT_FILE = "week42/inputs/parents/TP100-events.json"
LEVELS = tuple(range(list(NEEDS).index("none")))
DIFFERENCES = {"SEV_NONE": "NONE", "SEV_ONE": "ONE"}


def operator(week, adjusted):
    path = week / "bundle40/ops/op_keys_carry.py"
    require_pin(path, OPERATOR)
    spec = importlib.util.spec_from_file_location("bound_keys_carry", path)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    if adjusted:
        original = op._design

        def design(keys, levels, which):
            return np.column_stack((original(keys, levels, which), keys["plain"]))

        op._design = design
    return op


def plain_inputs(week, panels):
    answers, segments = answer_panel(week, "G55", 24850)
    who, keys, first, _, event_pin = old_panels(week, "events")
    ratings = [dict(zip(answers, signed(np.asarray(list(answers.values()), float)), strict=True)),
               dict(zip(keys, signed(first), strict=True))]
    counts = {}
    for label, panel, lookup in zip(("ed", "envent"), panels, ratings, strict=True):
        records = roster(week, label)
        ids = np.load(week / "copies/carry" / (label + "-ids.npy"), allow_pickle=False)
        words = {r["id"]: len(r["text"].split()) for r in records}
        if len(ids) != len(set(ids)) or set(ids) != set(words) or set(ids) != set(lookup) or min(words.values()) < 1:
            raise ValueError("Plain features and the original corpus must share all opaque IDs")
        if label == "ed" and list(answers) != [r["id"] for r in records]:
            raise ValueError("G55 order differs from its chat roster")
        if label == "envent":
            by_id = dict(zip(ids, panel["writer"], strict=True))
            if len(set(zip(who, [by_id[k] for k in keys], strict=True))) != len(set(who)) or len(set(who)) != len(set(panel["writer"])):
                raise ValueError("Original event writer partitions differ")
        plain = np.array([[np.log(words[k]), lookup[k]] for k in ids])
        good = np.isfinite(plain[:, 1])
        counts[label] = int((~good).sum())
        for entry in panel["keys"].values():
            entry["plain"] = plain
            # A missing comparator is excluded from all three models on this arm.
            # The earlier parent retains its original sample.
            entry["need"] = np.where(good, entry["need"], -1)
    return counts, {"G55": segments, "events": event_pin}


STORY_PARENT = "2cbe969c3f430be7cdea362cd9a47dcab027fafc1a9b7cc5f25322c9cfbd9be0"


def story_rows(week, check):
    import json

    from w39_rosters import marked

    rows = marked(week, check)
    with (week / "jobs/Q43/rows.jsonl").open(encoding="utf8") as f:
        if len(rows) != 25910 or [json.loads(line)["id"] for line in f] != [r["id"] for r in rows]:
            raise ValueError("Selected story sentences differ from the held panel")
    return rows


def story_plain(week, panels, rows):
    missing, sources = {}, {}
    for panel, name, job, n in zip(panels, ("ed", "stories"), ("G55", "G57"), (24850, 49395), strict=True):
        answers, sources[job] = answer_panel(week, job, n)
        if name == "ed":
            records = roster(week, "ed")
            ids = np.load(week / "copies/carry/ed-ids.npy", allow_pickle=False).tolist()
            if list(answers) != [r["id"] for r in records] or set(ids) != set(answers):
                raise ValueError("Chat appraisal membership differs")
        else:
            records = rows
            ids = [r["id"] for r in rows]
        words = {r["id"]: len(r["text"].split()) for r in records}
        if len(ids) != len(panel["writer"]) or len(set(ids)) != len(ids) or min(words.values()) < 1:
            raise ValueError("Invalid original channel test order or length")
        scores = signed(np.asarray([answers[k] for k in ids], float))
        plain = np.column_stack((np.log([words[k] for k in ids]), scores))
        missing[name] = int((~np.isfinite(plain).all(1)).sum())
        if missing[name]:
            raise ValueError("Plain controls cannot silently reduce a complete comparison")
        for entry in panel["keys"].values():
            entry["plain"] = plain
    return missing, sources


def inputs(week, check, adjusted, *, story=False):
    if story:
        file = week / "cards/TP100-stories/result.json"
        require_pin(file, STORY_PARENT)
        panels, census = load_panels(week, True, False, False, check)
        pins = {"parent": STORY_PARENT, "operator": OPERATOR,
                "carry": lane.pin(week / "copies/carry/manifest.json"),
                "timing": lane.pin(week / "copies/key-timing.json")}
        missing = {}
        if adjusted:
            missing, pins["appraisals"] = story_plain(week, panels, story_rows(week, check))
        return lane.read(file), panels, census, missing, pins
    require_pin(week / PARENT_FILE, FILE)
    source = lane.read(week / PARENT_FILE)
    if source["workerReceiptPin"] != PARENT:
        raise ValueError("Unexpected original TP100 source")
    panels, census = load_panels(week, False, False, False, check)
    pins = {"parent": PARENT, "publishedParent": FILE, "operator": OPERATOR,
            "carry": lane.pin(week / "copies/carry/manifest.json"),
            "timing": lane.pin(week / "copies/key-timing.json")}
    missing = {}
    if adjusted:
        missing, pins["appraisals"] = plain_inputs(week, panels)
    return source["result"], panels, census, missing, pins


def fit(week, name, check, *, chat_reader=None, dest=None):
    parent, (train, test), census, missing, pins = inputs(week, check, True, story=name.endswith("-stories"))
    if chat_reader is not None:
        from w39_week42_chat_transfer import change_chat

        change_chat(week, train, chat_reader, pins)
    folder = dest if dest is not None else week / "cards" / name
    op = operator(week, True)
    tables = {}
    controls = {}
    for key, old in parent["tables"].items():
        check()
        role, channel = key.split("/")
        p = folder / (role + "-" + channel + ".json")
        if p.exists():
            cell = lane.read(p)
            if cell["pins"] != pins or cell["key"] != key:
                raise ValueError("Saved channel fit has different inputs")
            result = cell["result"]
        else:
            result = op.run(train["y"][:, train["labels"].index(channel)], train["keys"][role],
                            test["y"][:, test["labels"].index(channel)], test["keys"][role],
                            test["writer"], LEVELS, B=2000, seed=23)
            lane.write(p, {"pins": pins, "key": key, "result": result})
        if result["void"] or result["n_fit"] > old["result"]["n_fit"] or result["n_new"] > old["result"]["n_new"]:
            raise ValueError("Invalid matched fit")
        rules = {kind: op.verdict(result, kind, 0.02 if kind == "several_not_above_none" else None)
                 for kind in old["operatorVerdicts"]}
        tables[key] = {"result": result, "rules": rules, "original": old["result"],
                       "originalDisposition": old["disposition"]}
        if channel in ("SADNESS", "PRIDE"):
            controls[key] = result["skill_NONE_lo"] > 0
    for key, row in tables.items():
        role = key.split("/")[0]
        row["positiveControls"] = all(controls[role + "/" + c] for c in ("SADNESS", "PRIDE"))
    return {"unit": name, "pins": pins, "counts": census, "missingPlain": missing, "tables": tables,
            "controls": controls, "method": "The original chat ridge design, folds, single-need selection, penalty and 2,000 held-out writer resamples are retained. Log word count and signed pleasantness enter every rule. All rules use the same complete cases. " + ("W read both chat and stories." if name.endswith("-stories") else "W read chat and B read events."),
            "limit": parent["limit"], "missing": parent["missing"]}


def rotated_bands(week, name, check, *, prepared=None, masks=None, adjusted_parent="TP163-TP100-events"):
    adjusted = name.endswith("-adj")
    story = "-stories" in name
    if story and prepared is None:
        adjusted_parent = "TP163-TP100-stories"
    parent, (train, test), census, missing, pins = prepared or inputs(week, check, adjusted, story=story)
    op = operator(week, adjusted)
    if adjusted:
        p = week / "cards" / adjusted_parent / "result.json"
        data = lane.read(p)
        if data["pins"] != pins:
            raise ValueError("Adjusted model bindings differ")
        pins["adjustedParent"] = lane.pin(p)
        table = {k: v for k, v in data["tables"].items() if "result" in v}
    else:
        table = {k: v for k, v in parent["tables"].items() if "result" in v}
    folder = week / "cards" / name
    draws = []
    for i in range(200):
        check()
        p = folder / f"draw-{i:03}.json"
        if p.exists():
            draw = lane.read(p)
            if draw["pins"] != pins or draw["index"] != i:
                raise ValueError("Changed direction or source in a saved rotation")
        else:
            rotated = [a["x"] @ heads(a["w"], "TP100", "rot", i).T for a in (train, test)]
            values = {}
            for key, cell in table.items():
                role, channel = key.split("/")
                y_fit = rotated[0][:, train["labels"].index(channel)]
                y_new = rotated[1][:, test["labels"].index(channel)]
                mask = op._valid(test["keys"][role], y_new)
                if masks is not None:
                    mask &= masks[channel]
                keys = {k: v[mask] for k, v in test["keys"][role].items()}
                pred = op.predict_rules(y_fit, train["keys"][role], keys, LEVELS,
                                        chosen_need=cell["result"]["chosen_need"])["pred"]
                skill = {k: op._spearman(v, y_new[mask]) for k, v in pred.items()}
                values[key] = {k: skill["SEVERAL"] - skill[other] for k, other in DIFFERENCES.items()}
            draw = {"pins": pins, "index": i, "values": values}
            lane.write(p, draw)
        draws.append(draw["values"])
    out = {}
    for key, cell in table.items():
        out[key] = {}
        for diff in DIFFERENCES:
            lo, hi = np.percentile([d[key][diff] for d in draws], [2.5, 97.5])
            out[key][diff] = band_row(cell["result"]["diff_" + diff], lo, hi)
        if not adjusted:
            z = cell["result"]
            out[key]["originalSEV_NONE"] = [z["band_lo"], z["band_hi"]]
    return {"unit": name, "pins": pins, "counts": census, "missingPlain": missing,
            "bands": out, "adjusted": adjusted, "rotations": 200,
            "method": "Each draw jointly rotates the original channel directions. The ridge rules fit chat and score held-out " + ("story sentences" if story else "events") + " with the parent's selected single need held fixed for its direction comparison.",
            "limit": parent["limit"]}


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
        raise RuntimeError("Channel transfer adjustment stopped before its aggregate")
    d = lane.read(out)
    if d["unit"] != name or d["pins"]["parent"] != (STORY_PARENT if "-stories" in name else PARENT):
        raise ValueError("Channel transfer receipt does not match the registered parent")
    return d


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    task = fit if unit in ("TP163-TP100-events", "TP163-TP100-stories") else rotated_bands
    data = task(wk, unit, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"])))
    lane.write(wk / "cards" / unit / "operator-result.json", data)
