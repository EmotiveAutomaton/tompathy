"""TP187. Real and split samples, only after the registered sensitivity test."""
from pathlib import Path
import time

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import RATINGS
from w39_week42_event_plain import half_mask
from w39_week42_r44_bind import EVENTS
import w39_week42_r44_builds as design
import w39_week42_r44_gradient as calibration

CAL = "a9d6dcc5e0e15f372344a3f8f8552c9a3d303287497c4134d4cea21205db0936"
DESIGN = "d45ca276ccfdf3b3d3481d872ba95a8e3b8ed292fefbb5dce825347548129cd5"


def decision(result, margin, smallest):
    own, other = result["own"], result["other"]
    if own["lo"] > 0 and own["est"] > margin and other["est"] < margin:
        return "met"
    if own["est"] < smallest and own["lo"] <= 0 <= own["hi"]:
        return "missed"
    return "could not say"


def measure(week, name, check):
    start = time.monotonic()
    path = week/"cards/TP187-cal/result.json"
    require_pin(path, CAL)
    proof = lane.read(path)
    summary = calibration.summarize(proof["table"])
    if (not summary["passed"] or proof["source"] != EVENTS or
            any(proof[k] != entry for k, entry in summary.items())):
        raise ValueError("Gradient sensitivity not established")
    require_pin(Path(calibration.__file__), proof["table"][0]["code"])
    require_pin(Path(design.__file__), DESIGN)
    source = week/"copies/events.npz"
    require_pin(source, EVENTS)
    with np.load(source, allow_pickle=False) as data:
        people = data["writer"]
        _, labels = np.unique(data["emotion"], return_inverse=True)
        answers = data["Y"].astype(float)
    if answers.shape != (6600, 22) or not np.isfinite(answers).all():
        raise ValueError("Incomplete appraisal instrument")
    a, b = RATINGS.index("intensity"), RATINGS.index("goal_relevance")
    features = np.delete(answers, [a, b], axis=1)
    groups = [None] if name == "TP187-gradient" else [0, 1]
    panels = []
    for group in groups:
        check()
        mask = half_mask(people, group)
        f, writers = labels[mask], people[mask]
        if len(np.unique(f)) != 13:
            raise ValueError("Incomplete feeling roster")
        near = design.corners(features[mask], f, writers)
        x = np.column_stack((answers[mask, a], near, answers[mask, b]))
        result = calibration.intervals(x, f, writers, check)
        panels.append(dict(half=group, events=int(mask.sum()), writers=len(np.unique(writers)),
                           links=result, reading=decision(result, proof["margin"], proof["smallest"])
                           if group is None else "description"))
    return dict(panels=panels, source=EVENTS, calibration=CAL, margin=proof["margin"],
                smallest=proof["smallest"], draws=2000, seconds=time.monotonic()-start,
                limit="After-event ratings. Full-sample calibration does not assign words to halves.")

