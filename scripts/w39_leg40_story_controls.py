"""Sensitivity and criterion controls for the TP134 writer-disjoint story matrix."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from w39_leg40 import write
from w39_leg40_matrix_shuffles import shuffled_fits
from w39_leg40_matrix_variants import retained, shuffled
from w39_leg40_reverse import story_halves
from w39_story_keys import held_panel


def subset(panel, mask):
    return {
        "writer": panel["writer"][mask],
        "labels": panel["labels"],
        "y": panel["y"][mask],
        "keys": {role: {k: v[mask] for k, v in marks.items()} for role, marks in panel["keys"].items()},
    }


def measure(week, name, check):
    import op_factored

    path = week / "cards/TP134-stories/result.json"
    parent = lane.read(path)
    if name == "TP132-story-sketch":
        import op_sign_match

        proof = {"parentPin": lane.pin(path), "operatorPin": lane.pin(Path(op_sign_match.__file__))}
        if parent["card"] != "TP134-stories" or parent["operators"][1] != proof["operatorPin"]:
            raise ValueError("Story sketch source or operator differs")
        data, counts = held_panel(week, check, include_scores=True)
        if counts != parent["counts"]:
            raise ValueError("Changed story sketch roster")
        reference = {"tables": {"stories/" + role: {"result": {"n_writers": v["writers"]},
                       "verdicts": {test: {"word": word} for test, word in v["calls"].items()}}
                       for role, v in parent["sketch"].items()}}
        out = week / "cards" / name
        result = shuffled([data], reference, out, proof, list(range(list(NEEDS).index("none"))),
                          check, sources=("stories",), source_seed=134)
        write(out / "result.json", {"card": name, **proof, "counts": counts, **result})
        return 0
    proof = {"parentPin": lane.pin(path), "operatorPin": lane.pin(Path(op_factored.__file__))}
    if parent["card"] != "TP134-stories" or parent["operators"][0] != proof["operatorPin"]:
        raise ValueError("Original story matrix or operator differs")
    tag_shuffle = name in ("TP132-tag-halves-atob", "TP132-tag-halves-btoa")
    tags = name == "TP131-story-halves" or tag_shuffle
    panel, counts = held_panel(week, check, keep_tags=tags)
    half = story_halves(panel["writer"])
    halves = [subset(panel, part) for part in (half, ~half)]
    sizes = [len(np.unique(p["writer"])) for p in halves]
    if counts != parent["counts"] or sizes != [parent["writersA"], parent["writersB"]]:
        raise ValueError("Changed story panel or writer halves")
    if tag_shuffle:
        path = week / "cards/TP131-story-halves/result.json"
        retained_parent = lane.read(path)
        if (retained_parent["card"] != "TP131-story-halves" or not retained_parent["checksPassed"]
                or retained_parent["counts"] != counts or retained_parent["parentPin"] != proof["parentPin"]
                or retained_parent["operatorPin"] != proof["operatorPin"]):
            raise ValueError("Tag-retained story parent differs")
        direction, order = ("AtoB", (0, 1)) if name.endswith("-atob") else ("BtoA", (1, 0))
        cells = {k.removeprefix(direction + "/"): v for k, v in retained_parent["cells"].items()
                 if k.startswith(direction + "/")}
        if cells.keys() != parent["matrix"].keys():
            raise ValueError("Tag-retained story cells differ from the original matrix")
        eligible = {}
        for key, cell in cells.items():
            base = parent["matrix"][key][direction]
            if (not cell["controlPassed"] or (cell["nFit"], cell["nNew"]) != (base["n_fit"], base["n_new"])
                    or {k: v["original"] for k, v in cell["calls"].items()} != base["calls"]):
                raise ValueError("Story tag comparison differs from the registered fit")
            kinds = [k for k, v in cell["calls"].items() if v["retained"] == "met"]
            if kinds:
                eligible[key] = kinds
        return shuffled_fits(week, check, name, tuple(halves[i] for i in order), counts, eligible,
                             lane.pin(path), proof["operatorPin"], .0013, 134, order, "movedRowsRangeFitTest")
    out = week / "cards" / name
    cells = {}
    for direction, order in (("AtoB", (0, 1)), ("BtoA", (1, 0))):
        panels = tuple(halves[i] for i in order)
        base = {k: pair[direction] for k, pair in parent["matrix"].items()}
        if tags:
            reference = {"card": parent["card"], "tables": {
                k: {"result": row, "verdicts": {test: {"word": word} for test, word in row["calls"].items()}}
                for k, row in base.items()
            }}
            r = retained(panels, reference, out / direction, dict(proof, direction=direction),
                         list(range(list(NEEDS).index("none"))), check)
            cells.update({f"{direction}/{k}": v for k, v in r["cells"].items()})
            write(out / "progress.json", {"cells": len(cells), "total": 2 * len(base)})
        elif name == "TP132-story-" + direction.lower():
            eligible = {k: [test for test, word in row["calls"].items() if word == "met"] for k, row in base.items()}
            return shuffled_fits(week, check, name, panels, counts, {k: v for k, v in eligible.items() if v},
                                 proof["parentPin"], proof["operatorPin"], .0013, 134, order,
                                 "movedRowsRangeFitTest")
    if not tags:
        raise ValueError("Unrecognized story control")
    write(out / "result.json", {"card": name, **proof, "counts": counts, "cells": cells,
                               "checksPassed": all(v["controlPassed"] for v in cells.values()),
                               "limit": "Both directions reuse the same writer halves. Tag retention changes the channel direction. Intervals hold fitted weights fixed."})
    return 0
