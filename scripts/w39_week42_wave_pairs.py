"""TP163's person-wave comparisons, using each writer's original long/short pair."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import rankdata, spearmanr
from w39_source import SCALES, WAVES
from w39_waves import NAMES, frozen, per_text, structure, two_text_mean
from w39_week42_cards import qualified
from w39_week42_lead import answer_panel, claim_word, margins, sample_writers
from w39_week42_parent_pairs import signed

PARENTS = {
    "TP163-TP94a": (
        "TP94a",
        "099c8029e6721fb25f572b6e6524499fdd4c6b2a208d7af0b9d00dbcdbcc3ac6",
    ),
    "TP163-TP94b": (
        "TP94bcde",
        "9c7e88e8d790c51b4d708f5f2ab17af32e750b377f1b7dfa0874ff687a5ff48d",
    ),
}
CALIBRATION = "1669e7b4bc9f69cc850fcfa47ae90f223f1d959f085b63bb5e6f3b63389c3a6b"
PRIMARY = (
    ("FEAR", "fear"),
    ("SADNESS", "sadness"),
    ("RAGE", "anger"),
    ("worry", "worry"),
)
MISSED = (("SADNESS", "anxiety"), ("PLAY", "happiness"))


def centered_by_writer(values, eligible):
    """The original change statistic subtracts the person's mean on her paired waves."""
    paired = np.where(eligible, values, np.nan)
    means = two_text_mean(paired, 1)
    enough = np.isfinite(paired).sum(1) >= 2
    return np.where(eligible & enough[:, None], paired - means[:, None], np.nan)


def crossfit_wave_adjustment(values, waves, folds):
    """Estimate the pooled rank scale and the three wave means using other writers."""
    result = np.full(len(values), np.nan)
    good = np.isfinite(values)
    for f in np.unique(folds):
        train = (folds != f) & good
        held = (folds == f) & good
        reference = np.sort(values[train])
        if not len(reference):
            raise ValueError("No training rows for a wave adjustment")

        def ranks(observed, reference=reference):
            return (
                np.searchsorted(reference, observed, "left")
                + np.searchsorted(reference, observed, "right")
                + 1
            ) / (2 * len(reference))

        for wave in np.unique(waves[held]):
            src = train & (waves == wave)
            if not src.any():
                raise ValueError("No training writer contributed to this wave")
            dest = held & (waves == wave)
            result[dest] = ranks(values[dest]) - ranks(values[src]).mean()
    return result


def original_pair(parent, reading, score, change):
    for label, table in parent["tables"].items():
        if change and not label.endswith("reliability-0.6"):
            continue
        if reading not in table["readings"] or score not in table["ratings"]:
            continue
        j, q = table["readings"].index(reading), table["ratings"].index(score)
        pairs = table["result"]["pairs"]
        if change:
            return pairs[f"{j},{q}"]["change"]["estimate"]
        return next(p["own"] for p in pairs if (p["j"], p["q"]) == (j, q))
    raise ValueError(f"Parent pair unavailable: {reading}/{score}")


SECOND = {
    f"TP171-waves-{kind}-{role}": (original, role)
    for kind, original in (("levels", "TP163-TP94a"), ("changes", "TP163-TP94b"))
    for role in ("B", "mean")
}


def prepare(week, name, check, role=None):
    unit, parent_pin = PARENTS[name]
    parent_path = week / "cards" / unit / "result.json"
    require_pin(parent_path, parent_pin)
    parent = lane.read(parent_path)
    cal_path = week / "cards/TP163-cal-waves/result.json"
    require_pin(cal_path, CALIBRATION)
    cal = lane.read(cal_path)
    for path, key in [
        ("bundle42/ops/op_lead.py", "operatorPin"),
        ("bundle42/pf_lead.py", "simulationPin"),
    ]:
        require_pin(week / path, cal[key])
    c = cal["sources"]["waves"]
    rows, data = frozen(week, WAVES, ("ten", "worry"), check)
    # per_text also supports vector analyses. This card uses only the saved readings.
    data["x"] = np.empty((len(rows), 0))
    people, index, rating_rows, reading_rows, _ = per_text(rows, data)
    tensor, targets = structure(len(people), index, rating_rows, reading_rows)
    readings = two_text_mean(tensor, 2)
    records = [r for r in rows if r["kind"] in ("long", "short")]
    keys = [r["id"] for r in records]
    w_codes, w_pins = answer_panel(week, "G54", 6693)
    b_codes, b_pins = answer_panel(week, "Q79", 8536)
    sampled, _, sample_pin = sample_writers(week, "waves", check)
    if (
        list(w_codes) != keys
        or c["sourcePins"]["G54"] != w_pins
        or c["sourcePins"]["Q79"] != b_pins
        or c["sourcePins"]["sample"] != sample_pin
    ):
        raise ValueError("Wave rows differ from the paired calibration inputs")
    loc = {k: i for i, k in enumerate(keys)}
    pick = np.array([loc[k] for k in sampled])
    w_val = signed(np.asarray(list(w_codes.values()), float))
    b_val = signed(np.asarray([b_codes[k] for k in sampled], float))
    lengths = np.array([len(r["text"].split()) for r in records])
    if min(lengths) < 1 or (len(people), len(records), len(sampled)) != (
        1152,
        6693,
        1756,
    ):
        raise ValueError("Incomplete narrative or sampled panel")
    shape = tensor.shape[:3]

    def means(values, ix):
        cube = np.full(shape, np.nan)
        cube[ix] = values
        return two_text_mean(cube, 2)

    plain = [means(np.log(lengths), index), means(w_val, index)]
    ix = tuple(axis[pick] for axis in index)
    both = np.isfinite(b_val) & np.isfinite(w_val[pick])
    full_reader_pins = None
    if role is not None:
        combined, full_reader_pins = answer_panel(week, "Q83", 37486)
        if list(combined)[:len(keys)] != keys:
            raise ValueError("Second reader's full narrative panel differs")
        b_val = signed(np.asarray([combined[k] for k in keys], float))
        both = np.isfinite(w_val) & np.isfinite(b_val)
        pick = np.arange(len(keys))
        ix = index
        val = b_val if role == "B" else (w_val + b_val) / 2
        plain[1] = means(val, index)
    ix_pair = tuple(axis[both] for axis in ix)
    ab = [means(values[both], ix_pair) for values in (w_val[pick], b_val)]
    change = name == "TP163-TP94b"
    good = np.isfinite(ab[0]) & np.isfinite(ab[1])
    if change:
        ab = [centered_by_writer(arr, good) for arr in ab]
        good = np.isfinite(ab[0]) & np.isfinite(ab[1])
    agreement = {
        "writers": int(good.any(1).sum()),
        "personWaves": int(good.sum()),
        "pearson": float(np.corrcoef(ab[0][good], ab[1][good])[0, 1]),
    }
    pins = {
        "parent": parent_pin,
        "calibration": CALIBRATION,
        "readerW": w_pins,
        "readerB": b_pins,
        "sample": sample_pin,
        "operator": cal["operatorPin"],
        "frozen": lane.pin(week / "jobs/Q37" / WAVES / "done.json"),
        "roster": lane.pin(week / "sources" / (WAVES + ".json")),
    }
    if (
        pins["frozen"] != parent["sourcePins"]["frozen"]
        or pins["roster"] != parent["sourcePins"]["roster"]
    ):
        raise ValueError("Earlier reading or source binding differs")
    if role is not None:
        pins["fullReaderB"] = full_reader_pins
        pins["firstPassAggregate"] = lane.pin(week / "cards" / name / "result.json")
    return parent, c, readings, targets, plain, people, agreement, pins


def fit(week, name, check):
    op = qualified(week, "lead")
    original_name, role = SECOND.get(name, (name, None))
    parent, cal, readings, targets, plain, people, agreement, pins = prepare(
        week, original_name, check, role
    )
    change = original_name == "TP163-TP94b"
    groups = np.repeat(people, 3)
    waves = np.tile(np.arange(3), len(people))
    _, who = np.unique(groups, return_inverse=True)
    group_folds = np.empty(len(people), int)
    group_folds[np.random.default_rng([0, 0]).permutation(len(people))] = (
        np.arange(len(people)) % 5
    )
    folds = group_folds[who]
    eligible = agreement["writers"] >= 100 and 0 < agreement["pearson"] <= 1
    reliability_value = agreement["pearson"]
    if role == "mean" and eligible:
        reliability_value = 2 * reliability_value / (1 + reliability_value)
    first_pass = lane.read(week / "cards" / original_name / "result.json") if role else None
    rules = cal if eligible else {"state": "correction unavailable"}
    pairs = {}
    for label, field in PRIMARY + (() if change else MISSED):
        check()
        key = label + "-" + field
        y, x = targets[:, :, SCALES.index(field)], readings[:, :, NAMES.index(label)]
        mask = np.isfinite(x) & np.isfinite(y)
        if not mask.all():
            raise ValueError("Original complete writer-wave target grid differs")
        if change:
            variables = [centered_by_writer(z, mask).ravel() for z in (y, x, *plain)]
            original = float(spearmanr(variables[0], variables[1]).statistic)
        else:
            # The parent correlates ranks after removing two fixed wave indicators.
            ranked = [rankdata(z.ravel()).reshape(-1, 3) for z in (y, x)]
            residuals = [(z - z.mean(0)).ravel() for z in ranked]
            original = float(np.corrcoef(*residuals)[0, 1])
            variables = [
                crossfit_wave_adjustment(z.ravel(), waves, folds)
                for z in (y, x, *plain)
            ]
        target, reading, length, valence = variables
        expectation = original_pair(parent, label, field, change)
        replay = {
            "observed": original,
            "parent": expectation,
            "matches": bool(np.isclose(original, expectation, rtol=0, atol=1e-8)),
        }
        measured = {}
        for form, features, reliability in [
            ("length", length[:, None], [1.0]),
            (
                "signed",
                np.column_stack([length, valence]),
                [1.0, reliability_value] if eligible else None,
            ),
        ]:
            check()
            binding = {"pins": pins, "unit": name, "pair": key, "form": form}
            path = week / "cards" / name / (key + "-" + form + ".json")
            if first_pass is not None and form == "length":
                value = first_pass["pairs"][key]["forms"]["length"]
            elif path.exists():
                saved = lane.read(path)
                if saved["binding"] != binding:
                    raise ValueError("Wave form was saved against another source")
                value = saved["result"]
            else:
                value = op.run(
                    target,
                    reading,
                    features,
                    folds=folds,
                    group=groups,
                    rel_b=reliability,
                    score_names=[field],
                )
                lane.write(path, {"binding": binding, "result": value})
            measured[form] = value
        decision = claim_word(op, measured["signed"], measured["length"], rules)
        lead_margin, corr_margin, _ = margins(rules)
        primary = (label, field) in PRIMARY
        pairs[key] = {
            "replay": replay,
            "forms": measured,
            "role": "primary" if primary else "descriptive",
            "word": decision["forClaim"] if primary else "descriptive",
            "rule": decision,
            "verdicts": {
                k: op.verdict(
                    measured["signed"],
                    k,
                    {"leads": lead_margin, "leads_corrected": corr_margin}.get(k),
                )
                for k in ("leads", "leads_corrected", "adds", "trails")
            },
        }
    return {
        "unit": name,
        "pins": pins,
        "sourceTexts": 6693,
        "personWaves": len(groups),
        "writers": len(people),
        "agreement": agreement,
        **({"reader": role, "reliability": reliability_value} if role else {}),
        "pairs": pairs,
        "change": change,
        "margins": margins(rules)[:2],
        "method": "Each person-wave averages its long and available short texts. Changes subtract the same writer’s available-wave mean. For levels, the original statistic uses ranks adjusted for wave. The predictive comparison estimates marginal rank scales and wave means on other writers in each fold. Limits and fits keep all three waves of a writer together.",
    }


def measure(week, name, check):
    from w39_cpu import guarded_child

    path = week / "cards" / name / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name]
    if not path.exists() and guarded_child(cmd, check):
        raise RuntimeError("Wave comparison stopped before its final aggregate")
    result = lane.read(path)
    original_name = SECOND.get(name, (name, None))[0]
    if result["unit"] != name or result["pins"]["parent"] != PARENTS[original_name][1]:
        raise ValueError("Wave result has different input bindings")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(
        wk / "cards" / unit / "operator-result.json",
        fit(wk, unit, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))),
    )
