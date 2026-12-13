"""Simulated worry transitions and the registered gate for a prospective lead."""
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

PLANTS = (.1, .2, .3)


def conditions():
    return ["cleaner", "stable", *(f"forward-{a:.1f}" for a in PLANTS), "current-score"]


def made_panel(shape, condition, replicate):
    index = conditions().index(condition)
    rng = np.random.default_rng([178, index, replicate])
    people, waves = shape["writers"], shape["waves"]
    stable = rng.standard_normal((people, 1))
    changing = rng.standard_normal((people, waves))
    independent = rng.standard_normal((people, waves))
    repeat = shape["scoreRepeat"]
    shares = repeat + np.arange(waves) * .2 if condition == "stable" else repeat
    score = np.sqrt(shares) * stable + np.sqrt((1 - shares) / 2) * (changing + independent)
    latent = .5 * stable + np.sqrt(.75) * changing
    if condition == "current-score":
        # Here the published repeat sets the reliability of a noisy observed current score.
        score = np.sqrt(repeat / 2) * (stable + changing) + np.sqrt(1 - repeat) * independent
    availability = np.ones((people, waves, 2), dtype=bool)
    short = np.ones(people * waves, dtype=bool)
    short[rng.choice(len(short), len(short) - shape["shortTexts"], replace=False)] = False
    availability[:, :, 1] = short.reshape(people, waves)
    present = np.flatnonzero(availability)
    valid = availability.copy()
    lost = len(present) - shape["usableMeterTexts"]
    if not 0 <= lost <= len(present):
        raise ValueError("Invalid meter missingness")
    valid.flat[rng.choice(present, lost, replace=False)] = False
    n = valid.sum(axis=2)
    noise = np.sum(rng.standard_normal(valid.shape) * valid, axis=2)
    # Keep the target agreement at person-wave level for both one-text and two-text means.
    meter = latent + np.sqrt((1 - shape["agreement"]) / shape["agreement"]) * np.divide(
        noise, np.sqrt(n), where=n > 0, out=np.full_like(latent, np.nan)
    )
    lengths = np.sum(rng.standard_normal(valid.shape) * availability, axis=2) / availability.sum(axis=2)
    reading = latent[:, :-1].copy()
    if condition.startswith("forward-"):
        reading += float(condition.split("-")[1]) * changing[:, 1:]
    parent = np.arange(people)
    folds = np.empty(people, dtype=int)
    folds[rng.permutation(people)] = parent % 5
    return (score[:, :-1].ravel(), score[:, 1:].ravel(), reading.ravel()[:, None],
            np.column_stack((lengths[:, :-1].ravel(), meter[:, :-1].ravel())),
            np.repeat(parent, waves - 1), np.repeat(folds, waves - 1))


def gate(cells):
    if set(cells) != set(conditions()) or any(c["worlds"] != 20 for c in cells.values()):
        raise ValueError("Incomplete prospective-lead simulation grid")
    null_ok = all(cells[c]["positive"] < 2 for c in ("cleaner", "stable"))
    smallest = next((a for a in PLANTS if cells[f"forward-{a:.1f}"]["positive"] >= 16), None)
    return {"passed": null_ok and smallest is not None, "nullsPass": null_ok,
            "smallestDetected": smallest, "maxNullPositive": max(cells[c]["positive"] for c in ("cleaner", "stable"))}


def run(week, dest):
    from w39_week42_topup_lag import operator, paired, shape

    parent = week / "cards/TP178-build/result.json"
    build, settings = lane.read(parent), shape(week)
    if (build["shape"] != settings or build["identicalLeadSelftest"]["zeroDraws"] != 200
            or build["conditionsBuilt"] != conditions()):
        raise ValueError("The registered build and exact-zero check are required")
    source_pin = lane.pin(parent)
    op = operator(week)
    cells = {}
    for ci, condition in enumerate(conditions()):
        reps = []
        for j in range(20):
            output = dest / f"world-{ci}-{j:02d}.json"
            if not output.exists():
                now, future, reading, plain, people, folds = made_panel(settings, condition, j)
                adjusted = np.column_stack((plain, now)) if condition == "current-score" else None
                res = paired(op, now, future, reading, plain, people, folds, settings["agreement"],
                             seed=178000 + ci * 20 + j, n_draws=2000, later_plain=adjusted, repeat=settings["scoreRepeat"])
                lane.write(output, {"parentPin": source_pin, "condition": condition, "replicate": j, "result": res})
            saved = lane.read(output)
            if (saved["parentPin"], saved["condition"], saved["replicate"]) != (source_pin, condition, j):
                raise ValueError("Simulation checkpoint belongs to another run")
            reps.append(saved["result"])
            lane.write(dest / "progress.json", {"testedCells": ci, "worldsSaved": 20 * ci + j + 1, "totalWorlds": 120})
        cells[condition] = {
            "worlds": len(reps),
            "positive": sum(r["lo"] > 0 and r["difference"] >= settings["margin"] for r in reps),
            "belowZero": sum(r["hi"] < 0 for r in reps),
            "medianDifference": float(np.median([r["difference"] for r in reps])),
        }
    lane.write(dest / "calibration.json", {"cells": cells, "gate": gate(cells), "shape": settings,
                                          "drawsPerWorld": 2000, "parentPin": source_pin})


def measure(week, dest, check):
    from w39_cpu import guarded_child

    result = dest / "calibration.json"
    if not result.exists():
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
        if guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), str(dest)], check, env=env):
            raise RuntimeError("The prospective-lead calibration stopped before its final receipt")
    check()
    out = lane.read(result)
    require_pin(week / "cards/TP178-build/result.json", out["parentPin"])
    if out["gate"] != gate(out["cells"]):
        raise ValueError("Calibration verdict differs from the six saved cells")
    return out


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
