"""Reconstruct the original writer-level plain fit before an add calibration."""

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin


def coefficients(scores, plain, names, reliability):
    if not 0 < reliability <= 1 or plain.shape != (len(scores), 2):
        raise ValueError("Unusable plain design or measured agreement")
    rows = {}
    for score, name in zip(scores.T, names, strict=True):
        observed = np.isfinite(score)
        mask = observed & np.isfinite(plain).all(axis=1)
        values = np.column_stack((plain[mask], score[mask]))
        scales = values.std(axis=0)
        if len(values) < 3 or min(scales) <= 0:
            raise ValueError("Insufficient complete or varying rows for " + name)
        z = (values - values.mean(axis=0)) / scales
        weights, _, rank, _ = np.linalg.lstsq(z[:, :2], z[:, 2], rcond=None)
        if rank != 2:
            raise ValueError("Singular plain design for " + name)
        rows[name] = {"writers": int(observed.sum()), "plainFitWriters": int(mask.sum()), "length": float(weights[0]),
                      "pleasantness": float(weights[1])}
    def median(key):
        return float(np.median([v[key] for v in rows.values()]))

    bv = median("pleasantness") / np.sqrt(reliability)
    bl = median("length")
    factor = min(1., np.sqrt(.5 / (bv * bv + bl * bl))) if bv or bl else 1.
    return rows, {"PF_N": int(median("writers")), "PF_REL": reliability,
                  "PF_BV": float(bv * factor), "PF_BL": bl * factor}


def bind(week, source, check):
    from w39_week42_forecasts import source_data

    if source == "waves":
        from w39_source import SCALES
        from w39_week42_wave_pairs import prepare

        parent = "TP163-TP94a"
        _, cal, _, targets, design, _, _, _ = prepare(week, parent, check)
        # This shape is over writers, with equal weight for each of her three waves.
        scores = np.nanmean(targets, axis=1)
        plain = np.column_stack([np.nanmean(x, axis=1) for x in design])
        names = SCALES
        reliability = cal["agreement"]["writerPearson"]
    else:
        original = {"talk": "talk-early", "waves-events": "waves"}.get(source, source)
        parent = "TP160-" + original
        receipt = lane.read(week / "cards" / parent / "result.json")
        entry = receipt.get("calibration") or receipt["readerAgreement"]
        reliability = entry["agreement"]["writerPearson"]
        scores, _, plain, names, forecasts, primary, _ = source_data(week, original, check)
        if names != receipt["scoreNames"] or primary != receipt["primary"] or primary not in forecasts:
            raise ValueError("Reconstructed primary panel differs from " + parent)
        if source == "waves-events":
            selected = np.isfinite(plain[:, 1])
            scores, plain = scores[selected], plain[selected]
    rows, settings = coefficients(scores, plain, names, reliability)
    shape = (cal if source == "waves" else entry)["shape"]
    # The original calibrations use the middle score count on multi-outcome sources.
    if abs(settings["PF_N"] - shape) > .5:
        settings["originalShape"] = shape
    path = week / "cards" / parent / "result.json"
    return {"source": source, "parent": parent, "sourceReceiptPin": lane.pin(path),
            "coefficients": rows, "settings": settings,
            "scriptAcceptsWeights": min(settings["PF_BL"], settings["PF_BV"]) >= 0}


def correct_census(week, source):
    """Keep the measured fit and recover the score census from its original receipt."""
    if source not in ("stories", "talk"):
        raise ValueError("No census correction is registered for " + source)
    path = week / "cards" / ("TP173-bind-" + source) / "result.json"
    mirrored = not path.is_file()
    if mirrored:
        name = "TP173-bind-" + source
        envelope = week.parents[1] / "docs/exchange/r42/block-33/results" / (name + ".json")
        path = week / "week42/verified/33" / (name + ".json")
        require_pin(path, lane.read(envelope)["sourceReceiptPin"])
    attempt = lane.read(path)
    if attempt["source"] != source or attempt["unit"] != "TP173-bind-" + source:
        raise ValueError("Wrong original binding")
    parent = week / "cards" / attempt["parent"] / "result.json"
    if mirrored:
        block = "06" if source == "stories" else "16"
        parent = week / "week42/verified" / block / (attempt["parent"] + ".json")
    require_pin(parent, attempt["sourceReceiptPin"])
    receipt = lane.read(parent)
    names, counts = receipt["scoreNames"], receipt["counts"]
    if len(names) != 1 or names != list(attempt["coefficients"]) or len(counts) != 1:
        raise ValueError("The two corrected source panels each have one outcome")
    name, count = names[0], counts[0]
    fit = attempt["coefficients"][name]
    original_n = fit["writers"]
    primary = receipt["panels"][receipt["primary"]]["results"]["registered"]
    if (original_n != attempt["settings"]["PF_N"] or primary["scores"][name]["n"] != count
            or receipt["plainObserved"][1] != original_n or not 0 < original_n < count):
        raise ValueError("The score census and complete control census do not reproduce")
    settings = {k: v for k, v in attempt["settings"].items() if k.startswith("PF_")}
    return {"source": source, "parent": attempt["parent"], "sourceReceiptPin": lane.pin(parent),
            "firstBindingPin": lane.pin(path), "firstSize": original_n, "settings": {**settings, "PF_N": count},
            "coefficients": {name: {**fit, "plainFitWriters": original_n, "writers": count}},
            "scriptAcceptsWeights": attempt["scriptAcceptsWeights"]}
