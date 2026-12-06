"""Run the registered award worlds at the observed author and thread sizes."""

import importlib.util
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin


def measure(week, unit, check):
    import op_awards as op

    intake = week / "cards/TP137-intake"
    source = lane.read(intake / "result.json")
    require_pin(intake / "rows.npz", source["privateTablePin"])
    test = lane.read(week / "week41/selftests/awards.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Award operator selftest failed")
    with np.load(intake / "rows.npz", allow_pickle=False) as a:
        author_sizes = np.bincount(a["author"])
        thread_sizes = np.bincount(a["thread"])
    if (
        len(author_sizes) != source["authors"]
        or len(thread_sizes) != source["threads"]
        or sum(author_sizes) != sum(thread_sizes)
    ):
        raise ValueError("Source shape differs from the registered intake")
    script = week / "bundle41/pf_awards.py"
    spec = importlib.util.spec_from_file_location("round41_award_world", script)
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    if sim.oa is not op or sim.N_REP != 10:
        raise ValueError("Unexpected simulation configuration")
    is_relative = unit == "TP158-TP138-forum"
    shape = dict(sim.REAL, n_auth=len(author_sizes))
    pins = {
        "source": lane.pin(intake / "result.json"),
        "shape": source["privateTablePin"],
        "operator": test["sha256"],
        "world": lane.pin(script),
    }
    out = week / "cards" / unit
    rows = []
    cells = (
        [(i, w, p) for i, (w, p) in enumerate(sim.CELLS) if w.startswith("R_")]
        if is_relative
        else [(100 + i, w, p) for i, (w, p) in enumerate(sim.REAL_CELLS)]
    )

    # Keep the supplied random assignment of authors to thread slots. Only the
    # two count vectors change. No observed outcome enters a constructed world.
    def layout(rng, _shape):
        check()
        sim.N_AUTH = len(author_sizes)
        authors = rng.permutation(np.repeat(np.arange(len(author_sizes)), author_sizes))
        sizes = thread_sizes
        threads = np.repeat(np.arange(len(sizes)), sizes)
        n = len(authors)
        starts = np.r_[0, np.cumsum(sizes)[:-1]]
        return {
            "author": authors,
            "thread": threads,
            "rank": np.arange(n) - starts[threads] + 1,
            "size": sizes[threads],
            "words": np.exp(rng.normal(5, 0.7, n)),
            "order": np.arange(n, dtype=float),
            "sizes": sizes,
            "starts": starts,
            "N": n,
        }

    sim.layout = layout
    for pos, (i, world, par) in enumerate(cells):
        check()
        dest = out / f"cell-{i:03}.json"
        key = {"pins": pins, "cell": i, "world": world, "size": par}
        if not dest.exists():
            row = sim.run_cell(i, world, par, shape)
            lane.write(
                dest, {"binding": key, "row": dict(zip(sim.header(), row, strict=True))}
            )
        saved = lane.read(dest)
        if saved["binding"] != key:
            raise ValueError("Constructed cell binding differs")
        rows.append(saved["row"])
        lane.write(
            out / "progress.json",
            {
                "cells": pos + 1,
                "totalCells": len(cells),
                "repetitionsPerCell": sim.N_REP,
            },
        )
    return {
        "pins": pins,
        "rows": rows,
        "worlds": len(rows) * sim.N_REP,
        "authors": source["authors"],
        "threads": source["threads"],
        "replies": source["eligible"],
        "shapeEdit": "The supplied award generator uses the observed counts of eligible replies per author and per thread. It randomly assigns the synthetic authors to thread slots. All outcome generators, seeds, thresholds and repetitions are the original ones.",
    }
