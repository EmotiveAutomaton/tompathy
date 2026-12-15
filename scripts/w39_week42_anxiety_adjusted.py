"""Repeat the original TP55 profile and time contrasts with plain features."""

from contextlib import chdir

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from tompathy_engine.eval.readers.week_anxiety import estimate, load_inputs
from w39_week42_chat_audits import controls
from w39_week42_need_auc import clear

PARENT = "65c880310fd2aaf1e604166f0aa342cd23b0ffdd941f3b2d4b628620f63ee48c"


def measure(week, check):
    repo = week.parents[1]
    parent = repo / "engine/validation/readers-tp55-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    with chdir(repo):
        frame, tags, ahead, counts, sources = load_inputs(check)
    raw = estimate(tags, frame.label, frame.writer, ahead, counts, check)
    if raw != original["estimates"] or sources != original["sources"]:
        raise ValueError("Original anxiety results or their sources differ")
    plain, pins = controls(week, frame)
    residual = clear(
        np.column_stack((tags, ahead / counts)), plain, frame.writer.to_numpy(dtype=str)
    )
    adjusted = estimate(
        residual[:, :-1],
        frame.label,
        frame.writer,
        residual[:, -1] * counts,
        counts,
        check,
    )
    return {
        "parentPin": PARENT,
        "original": raw,
        "adjusted": adjusted,
        "readerPins": pins,
        "reports": len(frame),
        "writers": frame.writer.nunique(),
        "wordCounts": original["wordCounts"],
        "limit": "The adjusted time comparison uses residual rates, weighted by sentence count as in the original contrast. Intervals condition on the control fits.",
    }
