"""Check the precise correction inputs of the pooled and wave-specific contrasts."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup_lag import operator, transition_panel, writer_draws


def check_panel(op, y, x, reliability, draws, check):
    # op_lead._stats replaces missing covariates before resampling.
    x = np.where(np.isfinite(x), x, np.nanmean(x, axis=0))
    r = np.asarray(reliability)
    point = float(op._factor(x, y, r))
    valid = []
    for i, idx in enumerate(draws):
        if i % 200 == 0:
            check()
        value = float(op._factor(x[idx], y[idx], r))
        if np.isfinite(value):
            valid.append(value)
    return {
        "point": point if np.isfinite(point) else None, "draws": len(draws),
        "undefined": len(draws) - len(valid), "minFinite": min(valid, default=None),
        "maxFinite": max(valid, default=None),
    }


def measure(week, check):
    spec = Path(__file__).with_name("w39_week42_worry_factor_registration.json")
    parents = lane.read(spec)["parents"]
    for name, pin in parents.items():
        require_pin(week / "cards" / name / "result.json", pin)
    op = operator(week)
    panel, settings, pins = transition_panel(week, check)
    prior = lane.read(week / "cards/TP178-waves/result.json")
    if prior["pins"] != pins or prior["writers"] != settings["writers"]:
        raise ValueError("Changed worry transition inputs")
    r = [1.0, settings["agreement"]]
    arms = {}
    for label, ix in [("primary", slice(None)), ("wave-1-to-2", slice(None, None, 2)),
                      ("wave-2-to-3", slice(1, None, 2))]:
        current, later, _, features, groups, _ = (v[ix] for v in panel)
        draws = writer_draws(groups, 0, 2000)
        for when, y in (("current", current), ("later", later)):
            arms[label + "-" + when] = check_panel(op, y, features, r, draws, check)
        if label == "primary":
            x = np.column_stack((features, current))
            for arm, rel in (("current-score", settings["scoreRepeat"]), ("current-score-exact", 1.0)):
                arms[arm] = check_panel(op, later, x, [*r, rel], draws, check)
    return {"unit": "TP178-factor-validity", "status": "numerical check", "checks": arms,
            "allDefined": all(v["point"] is not None and v["undefined"] == 0 for v in arms.values()),
            "pins": {"parents": parents, "registration": lane.pin(spec), "inputs": pins},
            "writers": settings["writers"], "transitions": len(panel[0])}
