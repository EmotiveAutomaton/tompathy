"""Use G55's complete report roster for the registered TP55 and TP51 controls."""

import numpy as np
from rapid_inputs import key
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed


def controls(week, frame):
    panel, pins = answer_panel(week, "G55", len(frame))
    if list(panel) != [key("ed", item) for item in frame.id]:
        raise ValueError("The original ED order differs from G55")
    x = np.column_stack(
        (
            np.log1p(frame.text.str.split().str.len()),
            signed(np.asarray(list(panel.values()), float)),
        )
    )
    if not np.isfinite(x).all():
        raise ValueError("Incomplete plain features")
    return x, pins
