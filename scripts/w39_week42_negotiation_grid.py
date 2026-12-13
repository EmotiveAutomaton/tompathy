"""Sensitivity of source forecasts to separate valence or all eight ratings."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES
from w39_week41_topics import writer_means
from w39_week42_cards import qualified
from w39_week42_forecasts import source_data
from w39_week42_lead import answer_panel, sample_writers
from w39_week42_rosters import all_turns, talk

PARENT_PINS = {
    "forum": "cb966dd7836ad0147e59e2ef1363653f06bc697520162e31f6550ae4a47aaf69",
    "stories": "7ca6086034c2762ff8944531b6929e94c140fbec1e2978c2acbc35367b72f83f",
    "coso": "9ebb62c232662d5e322b55155d10ab6c9cb13f99d57e1d88b8d4efc676e89344",
    "negotiation": "14fd39a976f3dd98acfbf737081a27a3379c13555407098651dec513f3866360",
    "talk": "24a2b5e9479630fa766e987d5a234127ecc6d3826ec920ff327f56fedb3a2368",
}
JOBS = {"negotiation": ("G51", 11919), "forum": ("G52", 26282), "stories": ("G49", 2779),
        "coso": ("G50", 8832), "talk": ("Q80", 58960)}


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
    source = unit.split("-")[1]
    job, total = JOBS[source]
    parent_path = week / "cards" / ("TP160-" + source) / "result.json"
    require_pin(parent_path, PARENT_PINS[source])
    parent = lane.read(parent_path)
    messages = talk(week, check) if source == "talk" else None
    y, folds, plain, names, panels, main, pins = source_data(week, source, check, talk_inputs=messages)
    if main != parent["primary"] or names != parent["scoreNames"] or len(y) != parent["writers"]:
        raise ValueError("The forecast or outcome roster differs from TP160")
    sample, who, sample_pin = sample_writers(week, source, check, talk_inputs=messages)
    first, first_pin = answer_panel(week, job, total)
    other, n_other = ("G53", 6000) if source == "talk" else ("Q79", 8536)
    second, second_pin = answer_panel(week, other, n_other)
    entry = parent["calibration"]
    if (first_pin, second_pin, sample_pin) != tuple(entry["sourcePins"][k] for k in (job, other, "sample")):
        raise ValueError("The two reader bindings or role sample changed")
    a, b = [np.asarray([role[k] for k in sample], float) for role in (first, second)]
    if source == "negotiation":
        records = all_turns(week)
        role = np.array([int(r["writer"]) for r in records])
    elif source == "talk":
        rest, rest_pin = answer_panel(week, "Q81", 131408)
        if rest_pin != parent["pins"]["Q81"] or first.keys() & rest.keys():
            raise ValueError("The talk complement differs from the full comparison")
        first.update(rest)
        records = messages[0] + messages[1]
        role = np.unique([r["writer"] for r in records], return_inverse=True)[1]
    elif source == "forum":
        from w39_week42_rosters import forum
        records = forum(week, check)
        role = np.unique([r["writer"] for r in records], return_inverse=True)[1]
    elif source == "coso":
        from w39_leg40_topics import source_panel
        from w39_source import COSO
        records, _, role, *_ = source_panel(week, COSO, check)
    else:
        from w39_week41_topics import story_panel
        _, role, _, ids = story_panel(week, check)
        records = [{"id": key} for key in ids]
    ids = [row["id"] for row in records]
    if len(set(ids)) != len(ids) or (source != "stories" and list(first) != ids):
        raise ValueError("First reader and original forecast roster differ")
    ratings = np.asarray([first[key] for key in ids], float)
    pos, neg = (FEATURES.index(k) for k in ("pleasantness", "unpleasantness"))
    signed = ratings[:, pos] - ratings[:, neg]
    prior_plain = writer_means(signed[:, None], role, np.isfinite(signed))[:, 0]
    if not np.allclose(prior_plain, plain[:, 1], atol=1e-10, rtol=0, equal_nan=True):
        raise ValueError("Original signed writer means do not reproduce")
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
    pins.update(original=lane.pin(parent_path), sample=sample_pin, operator=lane.pin(Path(op.__file__)))
    pins[other] = second_pin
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
            "method": "Keep log word count and substitute the indicated appraisal fields for signed pleasantness. Use each field's correlation across paired reader means for the same sampled writers or dialogue roles. Reuse the original five-fold forecasts, writer resamples and shuffles.",
            "limit": parent.get("limit", "These are source-specific sensitivity estimates.")}


def measure(week, unit, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / unit / "operator-result.json"
    if not dest.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), unit], check):
        raise RuntimeError("Negotiation grid stopped before its aggregate")
    result = lane.read(dest)
    if result["unit"] != unit or result["pins"]["original"] != PARENT_PINS[unit.split("-")[1]]:
        raise ValueError("Negotiation grid parent differs")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               run(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
