"""Preregistered writer-overlap sensitivity for the responsibility audit."""
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_responsibility import measure as fit


def measure(week, check):
    spec = Path(__file__).with_suffix(".json")
    registration = lane.read(spec)
    parent = week / "cards" / registration["parent"] / "result.json"
    require_pin(parent, registration["parentPin"])
    d = fit(week, check, unseen=True)
    previous = lane.read(parent)
    if d["pins"] != previous["pins"] or previous["sharedWriters"] != 607:
        raise ValueError("Parent panel changed")
    d["pins"].update(parent=registration["parentPin"], registration=lane.pin(spec))
    return d
