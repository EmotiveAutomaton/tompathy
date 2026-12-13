"""TP178's paired, whole-writer difference of two corrected leads."""
import importlib.util
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

OPERATOR_PIN = "d574c4abd120179586408e9fdc08faad92ee2beba0f38c707eb1079537bce538"


def operator(week):
    path = week / "bundle43/ops/op_lead.py"
    require_pin(path, OPERATOR_PIN)
    spec = importlib.util.spec_from_file_location("tp178_registered_op_lead", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def writer_draws(groups, seed, n_draws):
    _, indices = np.unique(groups, return_inverse=True)
    members = [np.flatnonzero(indices == j) for j in range(int(indices.max()) + 1)]
    chosen = np.random.default_rng([seed, 2]).integers(len(members), size=(n_draws, len(members)))
    if len({len(rows) for rows in members}) == 1:
        return np.asarray(members)[chosen].reshape(n_draws, -1)
    return [np.concatenate([members[j] for j in draw]) for draw in chosen]


def corrected(op, score, reading, plain, reliability, groups, folds, draws):
    y = np.asarray(score, dtype=float).reshape(-1, 1)
    reference = op.run(y, reading, plain, folds=folds, group=groups, n_folds=5, ridge=1.,
                       B=0, n_shuffle=0, rel_b=reliability)
    if reference["void"]:
        raise ValueError(reference["reason"])
    # Reuse the same pinned operator routines to retain the individual, paired replicates.
    a, _ = op._blocks(reading, len(y), 5, "reading", False)
    b, _ = op._blocks(plain, len(y), 5, "plain", True)
    pa, pb, pab = (op._oof(y, block, folds, 5, 1.) for block in (a, b, a + b))
    _, points, resamples, _, _ = op._stats(y, pa, pb, pab, draws, np.hstack(b), np.asarray(reliability))
    estimate = float(points[0, 2])
    if not np.isclose(estimate, reference["mean"]["lead_corrected"]["est"], atol=1e-12, rtol=0):
        raise ValueError("Corrected lead differs from the original fitted operator")
    return estimate, resamples[:, 0, 2]


def paired(op, current, later, reading, plain, groups, folds, agreement, *, seed, n_draws=2000, later_plain=None, repeat=None):
    groups, folds = np.asarray(groups), np.asarray(folds)
    if len(groups) != len(folds) or set(folds) != set(range(5)) or any(len(x) != len(groups) for x in (current, later, reading, plain)):
        raise ValueError("Both leads must cover the same rows, writers and folds")
    if not np.isfinite(current).all() or not np.isfinite(later).all():
        raise ValueError("Choose the jointly observed transitions before constructing common draws")
    draws = writer_draws(groups, seed, n_draws)
    early, e = corrected(op, current, reading, plain, [1., agreement], groups, folds, draws)
    extra = later_plain is not None
    if extra and not (repeat is not None and 0 < repeat <= 1):
        raise ValueError("The current-score covariate needs its registered repeatability")
    late, l = corrected(op, later, reading, later_plain if extra else plain,
                        [1., agreement, repeat] if extra else [1., agreement], groups, folds, draws)
    diff = l - e
    if not np.isfinite(diff).all():
        raise ValueError("Nonfinite paired writer draws")
    return {"current": early, "later": late, "difference": late - early,
            "lo": float(np.quantile(diff, .025)), "hi": float(np.quantile(diff, .975)),
            "draws": n_draws, "zeroDraws": int(np.count_nonzero(diff == 0.))}


def shape(week):
    # Only previously released aggregates enter calibration.
    path = week / "cards/TP163-TP94a/result.json"
    repeat_path = week / "cards/TP94bcde/result.json"
    require_pin(path, "983d1276cb3704822d499b57c5b6384c1a098ed427557c00b079342ce45bc3bb")
    require_pin(repeat_path, "9c7e88e8d790c51b4d708f5f2ab17af32e750b377f1b7dfa0874ff687a5ff48d")
    source, repeated = lane.read(path), lane.read(repeat_path)
    counts = repeated["counts"]
    per = repeated["tables"]["scalar/reliability-0.6"]
    q = per["ratings"].index("worry")
    j = per["readings"].index("worry")
    repeat = per["result"]["pairs"][f"{j},{q}"]["rating_icc"]["estimate"]
    if (source["writers"], source["personWaves"], counts["long"], counts["short"], counts["missingRatings"]["worry"]) != (1152, 3456, 3456, 3237, 0):
        raise ValueError("Worry wave shape differs from the source estimates")
    return {"writers": 1152, "waves": 3, "longTexts": 3456, "shortTexts": 3237,
            "usableMeterTexts": 6692, "agreement": source["agreement"]["pearson"],
            "scoreRepeat": repeat, "margin": source["margins"][1],
            "levelReceipt": lane.pin(path), "repeatReceipt": lane.pin(repeat_path), "operator": OPERATOR_PIN}


def build(week, check):
    from w39_week42_topup_lag_worlds import conditions, made_panel

    info = shape(week)
    op = operator(week)
    trials = []
    for condition in conditions():
        check()
        data = made_panel(info, condition, 0)
        current, _, reading, plain, groups, folds = data
        if len(groups) != 2304 or len(np.unique(groups)) != 1152:
            raise ValueError("The made panel must preserve the two adjacent transitions per writer")
        trials.append(condition)
    current, _, reading, plain, groups, folds = made_panel(info, "cleaner", 0)
    selected = groups < 75
    result = paired(op, current[selected], current[selected], reading[selected], plain[selected],
                    groups[selected], folds[selected], info["agreement"], seed=178, n_draws=200)
    if result["difference"] != 0. or result["zeroDraws"] != result["draws"]:
        raise ValueError("A lead compared with itself must be exactly zero in every draw")
    return {"shape": info, "conditionsBuilt": trials, "identicalLeadSelftest": result,
            "conditions": "Two null worlds, three future-change sizes and a current-score-adjusted description.",
            "simulationChoices": "The 1,152 writers contribute two adjacent transitions each. All three worry ratings "
            "are present. Each world omits 219 short narratives and one remaining meter answer at random. "
            "The stable null raises the stable variance share by .20 each wave. Planted sizes multiply the next wave's "
            "innovation. The review cell has zero planted signal and supplies the noisy current score only to the future fit.",
            "marginChoice": "Use the pre-existing .097484 corrected-lead margin as a candidate threshold for the difference, "
            "then validate that threshold separately in the new null and planted worlds.",
            "limit": "The single worry reading predicts reported worry. The observed across-wave repeat is a proxy for score noise in the conditional simulation."}


def transition_panel(week, check):
    from w39_week42_topup_lag_worlds import gate

    cal_path = week / "cards/TP178-cal/result.json"
    cal = lane.read(cal_path)
    if cal["gate"] != gate(cal["cells"]) or not cal["gate"]["passed"]:
        raise ValueError("Real worry transitions require a passing TP178 calibration")
    settings = shape(week)
    if settings != cal["shape"]:
        raise ValueError("Worry shape or reliability changed after calibration")
    from w39_source import SCALES
    from w39_waves import NAMES
    from w39_week42_wave_pairs import prepare

    _, _, x, y, plain, people, agreement, pins = prepare(week, "TP163-TP94a", check)
    if not np.isclose(agreement["pearson"], settings["agreement"], rtol=0, atol=1e-12):
        raise ValueError("Reader agreement changed")
    scores, signal = y[:, :, SCALES.index("worry")], x[:, :, NAMES.index("worry")]
    current, later = scores[:, :-1].ravel(), scores[:, 1:].ravel()
    reading = signal[:, :-1].reshape(-1, 1)
    features = np.column_stack([z[:, :-1].ravel() for z in plain])
    groups = np.repeat(people, 2)
    folds = np.empty(len(people), dtype=int)
    folds[np.random.default_rng([0, 0]).permutation(len(people))] = np.arange(len(people)) % 5
    folds = np.repeat(folds, 2)
    if (
        len(people) != len(set(people))
        or len(people) != settings["writers"]
        or scores.shape != (len(people), 3)
        or not all(np.isfinite(a).all() for a in (current, later, reading))
    ):
        raise ValueError("The original transition population has changed")
    input_pins = {"calibration": lane.pin(cal_path), "source": pins, "seed": 0}
    return (current, later, reading, features, groups, folds), settings, input_pins


def measure_arms(op, panel, agreement, arms, pins, dest, check):
    result = {}
    for arm, (positions, reliability) in arms.items():
        check()
        file = dest / (arm + ".json")
        if not file.exists():
            current, later, reading, features, groups, folds = (values[positions] for values in panel)
            extra = None if reliability is None else np.column_stack((features, current))
            value = paired(op, current, later, reading, features, groups, folds, agreement,
                           seed=0, later_plain=extra, repeat=reliability)
            lane.write(file, {"pins": pins, "arm": arm, "result": value})
        saved = lane.read(file)
        if saved["pins"] != pins or saved["arm"] != arm:
            raise ValueError("Worry forecasts belong to another source or calibration")
        result[arm] = saved["result"]
    return result


def measured_waves(week, dest, check):
    panel, settings, input_pins = transition_panel(week, check)
    arms = {"primary": (slice(None), None), "current-score": (slice(None), settings["scoreRepeat"])}
    result = measure_arms(operator(week), panel, settings["agreement"], arms, input_pins, dest, check)
    primary = result["primary"]
    verdict = "could not say"
    if primary["hi"] < 0:
        verdict = "loses"
    elif primary["lo"] > 0 and primary["difference"] >= settings["margin"]:
        verdict = "met"
    return {"fits": result, "verdict": verdict, "writers": settings["writers"], "transitions": len(panel[0]),
            "margin": settings["margin"], "pins": input_pins,
            "limit": "Two adjacent transitions per writer share a bootstrap draw and a fold. A shared wave trend "
            "or unmeasured stable trait can affect a lagged association."}


def sensitivity(week, dest, check):
    spec = Path(__file__).with_name("w39_week42_worry_sensitivity_registration.json")
    require_pin(spec, "aa9c2307590b4cdd94dbd0b00c102c6d892f4e0e35a00b0d943255320c7ae40c")
    registration = lane.read(spec)
    parent_path = week / "cards/TP178-waves/result.json"
    require_pin(parent_path, registration["parentPin"])
    parent = lane.read(parent_path)
    panel, settings, pins = transition_panel(week, check)
    if pins != parent["pins"] or len(panel[0]) != parent["transitions"]:
        raise ValueError("Transition sample differs from the original comparison")
    pins.update(parent=registration["parentPin"], registration=lane.pin(spec))
    arms = {
        "wave-1-to-2": (slice(0, None, 2), None),
        "wave-2-to-3": (slice(1, None, 2), None),
        "current-score-exact": (slice(None), 1.0),
    }
    fits = measure_arms(operator(week), panel, settings["agreement"], arms, pins, dest, check)
    return {
        "status": "exploratory",
        "writers": settings["writers"],
        "transitions": len(panel[0]),
        "originalScoreReliability": settings["scoreRepeat"],
        "oppositeSigns": fits["wave-1-to-2"]["difference"] * fits["wave-2-to-3"]["difference"] < 0,
        "fits": fits,
        "pins": pins,
        "limit": "Individual transitions use pointwise intervals. The two pooled analyses assume "
                 "different reliabilities for the current self-report. An independent measure of that reliability is needed.",
    }
