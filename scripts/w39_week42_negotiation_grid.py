"""Sensitivity of the negotiation forecasts to separate valence or all eight ratings."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES
from w39_week41_topics import writer_means
from w39_week42_cards import qualified
from w39_week42_event_forecast_halves import PARENTS
from w39_week42_forecasts import source_data
from w39_week42_lead import answer_panel, sample_writers
from w39_week42_rosters import all_turns


def field_agreement(first, second, who):
    good = np.isfinite(first) & np.isfinite(second)
    groups, idx = np.unique(who[good], return_inverse=True)
    n = len(groups)
    if n < 2:
        return {"writers": n, "texts": int(good.sum()), "pearson": None}
    cols = [np.bincount(idx, weights=z[good]) / np.bincount(idx) for z in (first, second)]
    r = float(np.corrcoef(*cols)[0, 1]) if all(np.std(z) > 0 for z in cols) else None
    return {"writers": n, "texts": int(good.sum()), "pearson": r}


def run(week, unit, check):
    op = qualified(week, "lead")
    parent_path = week / "cards/TP160-negotiation/result.json"
    require_pin(parent_path, PARENTS["TP168-TP160-negotiation"])
    parent = lane.read(parent_path)
    y, folds, plain, names, panels, main, pins = source_data(week, "negotiation", check)
    if main != parent["primary"] or names != parent["scoreNames"] or len(y) != parent["writers"]:
        raise ValueError("The forecast or outcome roster differs from TP160")
    sample, who, sample_pin = sample_writers(week, "negotiation", check)
    first, first_pin = answer_panel(week, "G51", 11919)
    second, second_pin = answer_panel(week, "Q79", 8536)
    entry = parent["calibration"]
    if (first_pin, second_pin, sample_pin) != tuple(entry["sourcePins"][k] for k in ("G51", "Q79", "sample")):
        raise ValueError("The two reader bindings or role sample changed")
    a, b = [np.asarray([role[k] for k in sample], float) for role in (first, second)]
    records = all_turns(week)
    if list(first) != [row["id"] for row in records]:
        raise ValueError("Reader W and turn order differ")
    role = np.array([int(row["writer"]) for row in records])
    ratings = np.asarray(list(first.values()), float)
    pos, neg = (FEATURES.index(k) for k in ("pleasantness", "unpleasantness"))
    replay = field_agreement(a[:, pos] - a[:, neg], b[:, pos] - b[:, neg], who)
    if not np.isclose(replay["pearson"], entry["agreement"]["writerPearson"], atol=1e-12, rtol=0):
        raise ValueError("Original writer-level signed agreement did not reproduce")
    fields = ("pleasantness", "unpleasantness") if unit.endswith("two-valences") else FEATURES
    agreement = {}
    features = [plain[:, 0]]
    for field in fields:
        j = FEATURES.index(field)
        agreement[field] = field_agreement(a[:, j], b[:, j], who)
        col = ratings[:, j]
        features.append(writer_means(col[:, None], role, np.isfinite(col))[:, 0])
    rel = [1.] + [agreement[k]["pearson"] for k in fields]
    corrected = all(v["writers"] >= 100 and v["pearson"] is not None and v["pearson"] > 0 for v in agreement.values())
    pins.update(original=lane.pin(parent_path), sample=sample_pin, Q79=second_pin, operator=lane.pin(Path(op.__file__)))
    results = {}
    for label, (forecast, expected) in panels.items():
        prior = parent["panels"][label]
        for j, score in enumerate(names):
            ok = np.isfinite(y[:, j])
            if not np.isclose(op._spear(forecast[ok, j], y[ok, j]), expected[score]["original"], rtol=0, atol=1e-10):
                raise ValueError("The original forecast skill differs")
        check()
        p = week / "cards" / unit / (label + ".json")
        binding = {"unit": unit, "pins": pins, "panel": label, "fields": list(fields)}
        if p.exists():
            d = lane.read(p)
            if d["binding"] != binding:
                raise ValueError("Negotiation grid checkpoint has a different source")
            fit = d["result"]
        else:
            fit = op.run(y, None, np.column_stack(features), folds=folds, score_names=names,
                         reading_pred=forecast, rel_b=rel if corrected else None)
            lane.write(p, {"binding": binding, "result": fit})
        results[label] = {"result": fit, "parentSigned": prior["results"]["registered"]["mean"]}
    return {"unit": unit, "pins": pins, "writers": len(y), "texts": len(records), "scores": names,
            "fields": list(fields), "primary": main, "panels": results, "agreement": agreement,
            "signedAgreementReproduced": replay, "correctionEligible": corrected,
            "method": "Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.",
            "limit": "These are sensitivity estimates. Two roles can belong to the same dialogue, and global participant identity is unavailable."}


def measure(week, unit, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / unit / "operator-result.json"
    if not dest.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), unit], check):
        raise RuntimeError("Negotiation grid stopped before its aggregate")
    result = lane.read(dest)
    if result["unit"] != unit or result["pins"]["original"] != PARENTS["TP168-TP160-negotiation"]:
        raise ValueError("Negotiation grid parent differs")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               run(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
