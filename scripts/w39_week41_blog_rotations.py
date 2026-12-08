"""Carried TP105(b) control using the five original channel heads and original slope fit."""

from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_leg40 import write
from w39_leg40_blog_slopes import CHANNELS, frozen_inputs, project


def measure(week, name, check):
    parent = week / "cards/TP128-blog-plain/result.json"
    require_pin(
        parent, "abbb2b78c632749986999e9d3c58826f8f083571550953bda239784b0c5d6711"
    )
    observed = lane.read(parent)
    operator = week / "bundle40/ops/op_person_slopes.py"
    require_pin(operator, observed["operatorPin"])
    spec = spec_from_file_location("original_tp105b_slopes", operator)
    op = module_from_spec(spec)
    spec.loader.exec_module(op)
    matrix, indices, directions, event, people, halves, proof = frozen_inputs(
        week, check
    )
    if any(observed[k] != value for k, value in proof.items()):
        raise ValueError("The original blog inputs differ")
    folder = week / "cards" / name
    binding = {
        "parentPin": lane.pin(parent),
        "operatorPin": observed["operatorPin"],
        "rotationSeed": "TP105b:rot:index",
        "draws": 200,
        "bootstrap": 2000,
    }
    cells = {channel: [] for channel in CHANNELS}
    for draw in range(200):
        scores = None
        for j, channel in enumerate(CHANNELS):
            check()
            path = folder / "cells" / f"{draw:03}-{channel}.json"
            if not path.exists():
                if scores is None:
                    scores = project(
                        matrix, indices, heads(directions, "TP105b", "rot", draw), check
                    )
                result = op.run(
                    scores[:, j], event[:, None], people, halves, B=2000, seed=23
                )
                if (
                    result["counts"]["n_obs"] != observed["rows"]
                    or result["counts"]["n_people"] != observed["authors"]
                ):
                    raise ValueError("The rotated fit changed the registered cohort")
                write(
                    path,
                    {
                        "binding": binding,
                        "draw": draw,
                        "channel": channel,
                        "pooled": result["heldout"]["pooled_minus_group_slopes"]["d"],
                        "dial": result["repeat"]["dial"]["repeat_sb"],
                        "pooledVerdict": op.verdict(
                            result, None, "pooled_slopes_beat_group"
                        )["verdict"],
                        "dialVerdict": op.verdict(result, "dial", "repeats", bar=0.5)[
                            "verdict"
                        ],
                    },
                )
            cell = lane.read(path)
            if (
                cell["binding"] != binding
                or cell["draw"] != draw
                or cell["channel"] != channel
            ):
                raise ValueError("Rotation checkpoint mismatch")
            cells[channel].append(cell)
        write(
            folder / "progress.json",
            {"completedRotations": draw + 1, "total": 200, "channels": len(CHANNELS)},
        )
    tables = {}
    for channel, results in cells.items():
        original = observed["tables"][channel]
        tables[channel] = {}
        for key, actual in (
            ("pooled", original["heldout"]["pooled_minus_group_slopes"]["d"]),
            ("dial", original["dial"]["repeat_sb"]),
        ):
            values = np.array([r[key] for r in results], dtype=float)
            if not np.isfinite(values).all():
                raise ValueError("Undefined rotation estimate")
            tables[channel][key] = {
                "observed": actual,
                "band": np.quantile(values, [0.025, 0.975]).tolist(),
                "below": int(np.sum(values < actual)),
                "met": sum(r[key + "Verdict"] == "met" for r in results),
            }
    return dict(
        **binding,
        rows=observed["rows"],
        authors=observed["authors"],
        tables=tables,
        limit="Rotated readings of the same words with the original author halves. Topic adjustment is a separate comparison.",
    )
