"""TP181-TP62. Preserve the original identification metrics with plain features on every arm."""

import contextlib
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

PARENT = "46a53c5cc6b421febcb5888063e3325e2bcd662ae10fd390b4d7c9f058f57a75"


def decision(word, writer, word_high, writer_median):
    return {
        "wordAboveBandBy": word - word_high,
        "writerBelowMedianBy": writer_median - writer,
        "kept": word > word_high and writer < writer_median,
    }


def run(week, folder, check):
    from rapid_content import design, measure
    from rapid_content_return import comparison
    from rapid_nulls import heads
    from tompathy_engine.eval.readers.affect_data import ed_situations
    from w39_week42_chat_audits import controls

    repo = week.parents[1]
    parent = repo / "engine/validation/readers-tp62-content-2026-11.json"
    require_pin(parent, PARENT)
    old = lane.read(parent)
    # The original design loader resolves its retained sources from the repository root.
    with contextlib.chdir(repo):
        v, w, labels, people, folds, profile, eligible, keep, meta = design()
    if meta != old["design"]:
        raise ValueError("Original TP62 assignment or features changed")
    frame, intake = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    if intake["intakePin"] != meta["sourceIntake"]:
        raise ValueError("Chat intake changed")
    plain, readers = controls(week, frame)
    pins = {"parent": PARENT, "G55": readers, "source": meta["sourceIntake"]}
    populations = {"all": np.ones(len(keep), bool), "withoutAssignedStem": keep}
    arms = [("plain", 0), ("trained", 0)] + [
        (k, i) for i in range(200) for k in ("rot", "iso")
    ]
    saved = {}
    for index, (kind, i) in enumerate(arms):
        check()
        name = f"{kind}-{i:03d}"
        dest = folder / (name + ".json")
        if not dest.exists():
            x = plain
            if kind != "plain":
                matrix = w if kind == "trained" else heads(w, "TP62", kind, i)
                x = np.column_stack((v @ matrix.T, plain))
            cells = {
                pop: measure(x, labels, people, folds, profile, eligible, mask, check)
                for pop, mask in populations.items()
            }
            lane.write(dest, {"pins": pins, "arm": name, "cells": cells})
        bound = lane.read(dest)
        if bound["pins"] != pins or bound["arm"] != name:
            raise ValueError("A saved orientation changed binding")
        for pop, cell in bound["cells"].items():
            if any(
                cell[k] != old["trained"][pop][k]
                for k in ("writerTexts", "writerCandidates", "wordFoldRows")
            ):
                raise ValueError("The identification population changed")
        saved[kind, i] = bound["cells"]
        lane.write(
            folder / "progress.json",
            {"completed": index + 1, "total": len(arms), "at": lane.now()},
        )
    tables = {}
    for pop in populations:
        trained = saved["trained", 0][pop]
        table = tables[pop] = {
            "trained": trained,
            "plain": saved["plain", 0][pop],
            "original": old["trained"][pop],
        }
        for metric, direction in (
            ("wordAccuracy", "greater"),
            ("writerAccuracy", "less"),
        ):
            table[metric] = {
                k: comparison(
                    [saved[k, i][pop][metric] for i in range(200)],
                    trained[metric],
                    direction,
                )
                for k in ("iso", "rot")
            }
        table.update(
            decision(
                trained["wordAccuracy"],
                trained["writerAccuracy"],
                table["wordAccuracy"]["rot"]["high"],
                table["writerAccuracy"]["rot"]["median"],
            )
        )
    return {
        "unit": "TP181-TP62",
        "pins": pins,
        "tables": tables,
        "sets": len(arms),
        "kept": all(t["kept"] for t in tables.values()),
        "writers": meta["writers"],
        "limit": "Direction bands condition on the fixed texts. They do not estimate writer sampling uncertainty.",
    }


def measure(week, dest, check):
    from w39_cpu import guarded_child

    file = dest / "operator-result.json"
    if not file.exists() and guarded_child(
        [sys.executable, "-B", str(Path(__file__).resolve()), str(week), str(dest)],
        check,
    ):
        raise RuntimeError("The identification audit stopped before its receipt")
    result = lane.read(file)
    if result["pins"]["parent"] != PARENT or result["sets"] != 402:
        raise ValueError("Unbound TP62 comparison")
    return result


if __name__ == "__main__":
    from w39_lock import check

    week, folder = map(Path, sys.argv[1:])
    lane.write(
        folder / "operator-result.json",
        run(week, folder, lambda: check(week, Path(os.environ["W39_BLOCK_DIR"]))),
    )
