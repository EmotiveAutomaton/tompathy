"""TP131 tag directions retained and TP132 criterion shuffles of the original sketch."""

from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from w39_key_events import load_panels
from w39_leg40 import write
from w39_leg40_matrix import as_keys, sketch
from w39_leg40_matrix_shuffles import shuffled_order, writer_blocks


def retained(panels, parent, out, proof, levels, check):
    import op_factored
    import op_keys_carry
    from scipy.stats import spearmanr

    a, b = panels
    fit_keys, test_keys = as_keys(a), as_keys(b)
    result = {}
    for key, base in parent["tables"].items():
        check()
        role, channel = key.split("/")
        file = out / "cells" / (role + "-" + channel + ".json")
        if not file.exists():
            yfit, ynew = (d["y"][:, d["labels"].index(channel)] for d in panels)
            fit, test = fit_keys[role], test_keys[role]
            r = op_factored.run(yfit, fit, ynew, test, b["writer"], levels, B=2000, seed=23)
            if any(r[k] != base["result"][k] for k in ("n_fit", "n_new", "n_clusters_new")):
                raise ValueError("Tag variant changed the cohort")
            # SEVERAL is independent of the single-need choice. Bypass its unused cross-validation.
            pred = op_keys_carry.predict_rules(yfit, fit, test, levels, chosen_need=levels[0])["pred"]["SEVERAL"]
            valid = np.logical_and.reduce([v >= 0 for v in test.values()]) & np.isfinite(ynew)
            control = float(spearmanr(pred[valid], ynew[valid]).statistic)
            passed = np.isclose(control, r["skill_ADD"], rtol=0, atol=.00005)
            calls = {}
            for k, old in base["verdicts"].items():
                margin = .0013 if parent["card"].endswith("-stories") else .0039
                kind = k.removesuffix("_strict")
                if k.endswith("_strict"):
                    margin = .0013
                new = op_factored.verdict(r, kind, m=margin if kind == "prod_about_as_well" else None)["word"]
                calls[k] = {"original": old["word"], "retained": new}
            write(file, {"proof": proof, "nFit": r["n_fit"], "nNew": r["n_new"], "control": control,
                         "controlPassed": bool(passed), "calls": calls,
                         "skills": {k: v for k, v in r.items() if k.startswith(("skill_", "diff_"))}})
        cell = lane.read(file)
        if cell.pop("proof") != proof:
            raise ValueError("Tag sensitivity cell source differs")
        result[key] = cell
        write(out / "progress.json", {"cells": len(result), "total": len(parent["tables"])})
    return {"cells": result, "checksPassed": all(v["controlPassed"] for v in result.values()),
            "limit": "The comparison changes the tag directions only. Intervals hold fitted weights fixed."}


def shuffled(panels, parent, out, proof, levels, check, *, sources=("chat", "events"), source_seed=116):
    import op_sign_match

    moved = []
    groups = [writer_blocks(d["writer"]) for d in panels]
    keys = [as_keys(p) for p in panels]
    eligible = {k: [test for test, v in r["verdicts"].items() if v["word"] == "met"]
                for k, r in parent["tables"].items()}
    totals = {k: {test: Counter() for test in variants} for k, variants in eligible.items() if variants}
    for draw in range(200):
        check()
        orders = [shuffled_order(g, len(p["writer"]), [23, 132, source_seed, draw, s])
                  for s, (g, p) in enumerate(zip(groups, panels, strict=True))]
        moved.append([int(np.sum(order != np.arange(len(order)))) for order in orders])
        file = out / "draws" / f"{draw:03}.json"
        saved = lane.read(file) if file.exists() else {"proof": proof, "draw": draw, "cells": {}}
        if saved["proof"] != proof or saved["draw"] != draw:
            raise ValueError("Sketch shuffle source or index differs")
        for k, tests in totals.items():
            check()
            source, role = k.split("/")
            s = sources.index(source)
            panel = panels[s]
            if k not in saved["cells"]:
                labels = panel["labels"]
                scores = {ch: panel["scores"][orders[s], j] for j, ch in enumerate(labels)}
                valence = {ch: (1 if ch in ("SEEKING", "PLAY", "CARE", "LUST", "PRIDE") else -1) for ch in labels}
                r = op_sign_match.run(scores, keys[s][role], levels, sketch(labels), labels, panel["writer"],
                                      valence=valence, n_shuffle=1000, B=2000, seed=23)
                reference = parent["tables"][k]["result"]
                if any(r[field] != reference[field] for field in ("n_texts", "n_writers") if field in reference):
                    raise ValueError("Sketch shuffle changed the parent sample")
                saved["cells"][k] = {test: op_sign_match.verdict(r, test)["word"] for test in tests}
                write(file, saved)
            if saved["cells"][k].keys() != tests.keys():
                raise ValueError("Sketch shuffle endpoints differ")
            for test, word in saved["cells"][k].items():
                tests[test][word] += 1
        write(out / "progress.json", {"completeShuffles": draw + 1, "totalShuffles": 200, "testedCells": len(totals)})
    if sources == ("stories",):
        return {"draws": 200, "rows": totals, "movedRowsRange": [int(np.min(moved)), int(np.max(moved))],
                "limit": "Each draw exchanges intact channel-score sequences between equal-sized writer blocks. The same 200 draws apply to both readers and their agreed marks."}
    return {"draws": 200, "rows": totals, "movedRowsRangeChatEvents": [np.min(moved, axis=0).tolist(), np.max(moved, axis=0).tolist()],
            "limit": "These shuffles exchange whole channel-score profiles among writers with equal numbers of texts within each source. Only chat B and W decide the original sketch verdict."}


def measure(week, name, check):
    tags = name.startswith("TP131-tags-")
    story = name.endswith("-stories")
    reverse = name == "TP131-tags-reverse"
    parent_name = "TP115-stories" if story else "TP115-events" if tags else "TP116"
    parent_file = week / "cards" / parent_name / "result.json" if story else week / "leg40/verified/block-01" / (parent_name + ".json")
    if reverse:
        parent_name = "TP134-reverse"
        parent_file = week / "leg40/verified/block-17/TP134-reverse.json"
    parent = lane.read(parent_file)
    import op_factored
    import op_sign_match

    op_pin = lane.pin(Path((op_factored if tags else op_sign_match).__file__))
    if parent["card"] != parent_name or parent["operatorPin"] != op_pin:
        raise ValueError("Parent or supplied operator differs")
    panels, counts = load_panels(week, story, tags, False, check)
    if counts != parent["counts"]:
        raise ValueError("Source panels differ from registered parent")
    if reverse:
        panels = panels[::-1]
        reference = {}
        for key, row in parent["tables"].items():
            calls = {k: {"word": v["reverse"]} for k, v in row["verdicts"].items()}
            calls["prod_about_as_well_strict"] = {"word": row["smallerMargin"]}
            reference[key] = {"result": row, "verdicts": calls}
        parent = {"card": parent_name, "tables": reference}
    proof = {"parentPin": lane.pin(parent_file), "operatorPin": op_pin,
             "timingPin": lane.pin(week / "copies/key-timing.json"),
             "carryPin": lane.pin(week / "copies/carry/manifest.json")}
    out = week / "cards" / name
    levels = list(range(list(NEEDS).index("none")))
    r = (retained if tags else shuffled)(panels, parent, out, proof, levels, check)
    write(out / "result.json", {"card": name, **proof, "counts": counts, **r})
    return 0
