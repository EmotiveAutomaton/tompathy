"""Exploratory plain-feature comparisons prompted by the Q81 response-coverage bounds."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_cards import qualified
from w39_week42_forecasts import source_data
from w39_week42_lead import answer_panel
from w39_week42_rosters import talk

REGISTRATION = "d7479e1830890471301b91e1ded8d16b03392e6d03b5318167707afa47a9f45c"


def scenarios(plain, counts, valid):
    """Build alternative controls without consulting the administrator flag."""
    if (
        plain.shape != (len(counts), 2)
        or valid.shape != counts.shape
        or np.any((counts < 1) | (valid < 0) | (valid > counts))
        or not np.array_equal(np.isfinite(plain[:, 1]), valid > 0)
    ):
        raise ValueError("Inconsistent appraisal coverage")
    present = valid > 0
    yield "scored-speakers", present, plain[present]
    everyone = np.ones(len(counts), dtype=bool)
    absent = counts - valid
    yield "coverage-feature", everyone, np.column_stack((plain, absent / counts))
    signed_sum = np.where(present, plain[:, 1], 0.0) * valid
    for name, fill in (("low", -4), ("neutral", 0), ("high", 4)):
        means = (signed_sum + fill * absent) / counts
        yield name, everyone, np.column_stack((plain[:, 0], means))


def fit(week, check):
    path = Path(__file__).with_name("w39_week42_talk_sensitivity_registration.json")
    require_pin(path, REGISTRATION)
    spec = lane.read(path)
    for field in ("parent", "forecast"):
        require_pin(week / "cards" / spec[field] / "result.json", spec[field + "Pin"])
    parent = lane.read(week / "cards" / spec["forecast"] / "result.json")
    op = qualified(week, "lead")
    messages = talk(week, check)
    y, folds, plain, names, panels, key, pins = source_data(
        week, "talk", check, talk_inputs=messages
    )
    pins["operator"] = lane.pin(Path(op.__file__))
    if any(parent["pins"][k] != v for k, v in pins.items()):
        raise ValueError("Forecast inputs differ from the original full panel")
    forecast, _ = panels[key]
    original = parent["panels"][key]["results"]["registered"]["scores"]["Admin flag"]
    if (
        key != "both-32"
        or names != ["Admin flag"]
        or not np.isclose(
            original["skill_a"], op._spear(forecast[:, 0], y[:, 0]), rtol=0, atol=1e-10
        )
    ):
        raise ValueError("Original held-out administrator forecast did not reproduce")
    observed = []
    writers = []
    for job, rows in zip(("Q80", "Q81"), messages, strict=True):
        ratings, source_pins = answer_panel(week, job, len(rows))
        if source_pins != pins[job] or list(ratings) != [row["id"] for row in rows]:
            raise ValueError("Message order or source differs from the full forecast")
        writers.extend(row["writer"] for row in rows)
        observed.extend(v[0] is not None for v in ratings.values())
    _, groups = np.unique(writers, return_inverse=True)
    counts = np.bincount(groups)
    valid = np.bincount(groups[observed], minlength=len(counts))
    if (len(counts), counts.sum(), valid.sum(), np.count_nonzero(valid)) != (
        2948,
        190368,
        188192,
        2945,
    ):
        raise ValueError("Missing answers do not match the registered coverage")
    pins.update(
        registration=REGISTRATION,
        coverage=spec["parentPin"],
        forecast=spec["forecastPin"],
    )
    out = {}
    folds = np.asarray(folds)
    for scenario, keep, controls in scenarios(plain, counts, valid):
        check()
        checkpoint = week / "cards" / spec["unit"] / (scenario + ".json")
        if not checkpoint.exists():
            result = op.run(
                y[keep],
                None,
                controls,
                folds=folds[keep],
                score_names=names,
                reading_pred=forecast[keep],
                seed=0,
                B=2000,
                n_shuffle=200,
            )
            lane.write(
                checkpoint, {"pins": pins, "scenario": scenario, "result": result}
            )
        saved = lane.read(checkpoint)
        if saved["pins"] != pins or saved["scenario"] != scenario:
            raise ValueError(
                "Stored sensitivity comparison belongs to another source or scenario"
            )
        result = saved["result"]
        out[scenario] = {"result": result, "ordinaryLead": op.verdict(result, "leads")}
    return {
        "unit": spec["unit"],
        "status": "exploratory",
        "pins": pins,
        "original": original,
        "scenarios": out,
        "allPositive": all(r["ordinaryLead"]["verdict"] == "met" for r in out.values()),
        "limit": "These scenarios do not bound all missing answers. The imputed ratings have unknown reliability.",
    }
