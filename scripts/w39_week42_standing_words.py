"""Repeat the three original TP50 comparisons with text controls."""

from contextlib import chdir

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_inputs import key
from w39_week42_lead import answer_panel
from w39_week42_need_auc import clear
from w39_week42_parent_pairs import signed
from week_display import measure_word_levels, word_level_inputs

PARENT = "b2d82026e42d063dea2669bda29edcde4e33767ec218551d650910ae0a673823"


def measure(week, check):
    repo = week.parents[1]
    parent = repo / "engine/validation/readers-tp50-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    with chdir(repo):
        frame, tags, channels, source = word_level_inputs()
    replay = measure_word_levels(frame, tags, channels, source, check)
    for field in ("source", "writers", "words", "chosen", "checks", "proposed", "byWord"):
        if replay[field] != original[field]:
            raise ValueError(f"Original TP50 comparison differs in {field}")
    ratings, pins = answer_panel(week, "G55", len(frame))
    if list(ratings) != [key("ed", item) for item in frame.id]:
        raise ValueError("G55 and TP50 report order differs")
    plain = np.column_stack((np.log1p(frame.text.str.split().str.len()), signed(np.asarray(list(ratings.values()), float))))
    writers = frame.writer.to_numpy(dtype=str)
    matrices = []
    for x in (tags, channels):
        residuals = clear(x, plain, writers)
        residuals[:, np.ptp(x, axis=0) == 0] = 0
        matrices.append(residuals)
    adjusted = measure_word_levels(frame, *matrices, source, check)
    return {
        "parentPin": PARENT, "readerPins": pins, "texts": len(frame), "writers": replay["writers"],
        "original": replay["checks"], "adjusted": adjusted["checks"], "byWord": adjusted["byWord"],
        "heldAllThree": adjusted["proposed"],
        "limit": "Writer intervals repeat the original leader selection conditional on the fitted text controls. The contrast is channel minus tag on the original scale convention.",
    }
