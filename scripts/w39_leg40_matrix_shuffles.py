"""TP132 within-source shuffles of the successful signed TP115 comparisons."""

from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from w39_key_events import load_panels
from w39_leg40 import write
from w39_leg40_matrix import as_keys


def writer_blocks(writers):
    positions = defaultdict(list)
    for i, writer in enumerate(writers):
        positions[writer].append(i)
    sizes = defaultdict(list)
    for positions_for_writer in positions.values():
        sizes[len(positions_for_writer)].append(positions_for_writer)
    return [np.asarray(group, dtype=int) for _, group in sorted(sizes.items())]


def shuffled_order(blocks, size, seed):
    rng = np.random.default_rng(seed)
    order = np.arange(size)
    for group in blocks:
        order[group] = group[rng.permutation(len(group))]
    return order


def measure(week, check, name):
    import op_factored as op

    if name in ("TP132-tags-events", "TP132-tags-stories", "TP132-tags-reverse"):
        reversed_sources = name.endswith("-reverse")
        stories = name.endswith("-stories")
        parent_file = week / "cards" / name.replace("TP132", "TP131") / "result.json"
        parent = lane.read(parent_file)
        op_pin = lane.pin(Path(op.__file__))
        panels, counts = load_panels(week, stories, True, False, check)
        if (parent["card"] != parent_file.parent.name or counts != parent["counts"]
                or parent["operatorPin"] != op_pin or not parent["checksPassed"]):
            raise ValueError("Tag-retained control requires its verified parent")
        order = (1, 0) if reversed_sources else (0, 1)
        eligible = {k: [kind for kind, call in cell["calls"].items() if call["retained"] == "met"]
                    for k, cell in parent["cells"].items()}
        return shuffled_fits(week, check, name, tuple(panels[i] for i in order), counts,
                             {k: v for k, v in eligible.items() if v}, lane.pin(parent_file),
                             op_pin, .0013 if stories else .0039, 115, order, "movedRowsRangeFitTest")
    reverse = name == "TP132-matrix-reverse"
    source = {"TP132-matrix-events": "events", "TP132-matrix-stories": "stories", "TP132-matrix-reverse":"events"}[name]
    story = source == "stories"
    margin = 0.0013 if story else 0.0039
    parent_file = week / "leg40/verified/block-17/TP134-reverse.json" if reverse else week / "cards" / ("TP115-" + source) / "result.json"
    parent = lane.read(parent_file)
    operator_pin = lane.pin(Path(op.__file__))
    if parent["operatorPin"] != operator_pin:
        raise ValueError("TP132 requires the original TP115 operator")
    parent_pin = lane.pin(parent_file)
    (train, test), counts = load_panels(week, story, False, False, check)
    if reverse:
        train, test = test, train
    if counts != parent["counts"]:
        raise ValueError("Source counts differ from the signed parent comparison")
    eligible = {
        key: sorted(k for k, v in row["verdicts"].items() if v["reverse" if reverse else "word"] == "met")
        for key, row in parent["tables"].items()
    }
    if reverse:
        for key, row in parent["tables"].items():
            if row["smallerMargin"] == "met":
                eligible[key].append("prod_about_as_well_strict")
    eligible = {k: calls for k, calls in eligible.items() if calls}
    order_label = "movedRowsRangeEventsChat" if reverse else "movedRowsRangeChatStories" if story else "movedRowsRangeChatEvents"
    return shuffled_fits(week, check, name, (train, test), counts, eligible, parent_pin, operator_pin,
                         margin, 115, (1, 0) if reverse else (0, 1), order_label)


def shuffled_fits(week, check, name, panels, counts, eligible, parent_pin, operator_pin,
                  margin, source_seed, source_order, order_label):
    import op_factored as op

    train, test = panels
    tkeys, vkeys = as_keys(train), as_keys(test)
    blocks = [writer_blocks(p["writer"]) for p in panels]
    levels = list(range(list(NEEDS).index("none")))
    out = week / "cards" / name
    totals = {key: {k: Counter() for k in calls} for key, calls in eligible.items()}
    moved = []
    for draw in range(200):
        check()
        orders = [
            shuffled_order(group, len(p["writer"]), [23, 132, source_seed, draw, source_order[src]])
            for src, (group, p) in enumerate(zip(blocks, panels, strict=True))
        ]
        moved.append([int(np.sum(order != np.arange(len(order)))) for order in orders])
        path = out / "draws" / f"{draw:03}.json"
        held = lane.read(path) if path.exists() else {
            "draw": draw, "parentPin": parent_pin, "operatorPin": operator_pin, "cells": {}
        }
        if (held["draw"], held["parentPin"], held["operatorPin"]) != (draw, parent_pin, operator_pin):
            raise ValueError("Saved matrix shuffle belongs to another fit")
        if set(held["cells"]) - eligible.keys():
            raise ValueError("Saved shuffle contains an unregistered cell")
        for key, kinds in eligible.items():
            check()
            if key not in held["cells"]:
                role, channel = key.split("/")
                result = op.run(
                    train["y"][orders[0], train["labels"].index(channel)], tkeys[role],
                    test["y"][orders[1], test["labels"].index(channel)], vkeys[role],
                    test["writer"], levels, B=2000, seed=23,
                )
                held["cells"][key] = {
                    k: op.verdict(result, k.removesuffix("_strict"), m=.0013 if k.endswith("_strict") else margin if k == "prod_about_as_well" else None)["word"]
                    for k in kinds
                }
                write(path, held)
            if set(held["cells"][key]) != set(kinds):
                raise ValueError("Saved calls differ from the parent's eligible comparisons")
            for k, word in held["cells"][key].items():
                totals[key][k][word] += 1
        write(out / "progress.json", {"completeShuffles": draw + 1, "totalShuffles": 200,
                                     "testedCells": len(eligible), "parentPin": parent_pin})
    write(out / "result.json", {
        "card": name, "parentPin": parent_pin, "operatorPin": operator_pin,
        "sourceCounts": counts, "draws": 200, "rows": totals,
        order_label: np.array([np.min(moved, axis=0), np.max(moved, axis=0)]).tolist(),
        "scope": "The same 200 source-specific shuffles apply to all readers and channels. Exchange whole writer outcome blocks between writers with the same number of rows, preserve row order within each writer, and refit every model. The comparison limits, 2,000 writer resamples and original margin stay fixed.",
        "limit": "A shuffle breaks the tie to the criterion and keeps everything else, so it says how often the form says met by itself and nothing about why a real met arose. Writers without another block of their size retain their outcomes.",
    })
    return 0
