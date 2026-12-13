"""The four registered TP174 comparisons on the writers' own event ratings."""

import importlib.util

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import RATINGS
from w39_week42_topup import BUNDLE_PIN


def columns(ratings):
    if ratings.shape[1] != len(RATINGS):
        raise ValueError("Unexpected event-rating basis")
    scales = np.nanstd(ratings, axis=0)
    if np.any(~np.isfinite(scales) | (scales <= 0)):
        raise ValueError("An event rating cannot be standardized")
    standardized = (ratings - np.nanmean(ratings, axis=0)) / scales
    col = dict(zip(RATINGS, standardized.T, strict=True))
    undo = (np.maximum(col["self_control"], col["other_control"]) - col["chance_control"]
            - col["accept_conseq"] + col["effort"])
    who = col["other_responsblt"] - col["self_responsblt"]
    return np.column_stack((ratings, undo, who))


def event_pairs(week, check):
    root = week / "cards"
    cal_path = root / "TP174-cal/result.json"
    cal = lane.read(cal_path)
    binding = root / "TP174-bind/result.json"
    qual = root / "TP182-qualify-workstation/result.json"
    require_pin(binding, cal["pins"]["binding"])
    require_pin(qual, cal["pins"]["qualification"])
    if cal["state"] != "complete" or cal["bundlePin"] != BUNDLE_PIN:
        raise ValueError("The bound contrast calibration has not finished")
    require_pin(cal_path.parent / "pf_diff.tsv", cal["tablePin"])
    entries = {parts[0]: parts[1:] for note in cal["notes"]
               if len(parts := note.removeprefix("# ").split("\t")) >= 2}
    m_d, m_pair = (float(entries[k][0]) for k in ("m_d", "m_pair"))
    opfile = week / "bundle43/ops/op_diff.py"
    selftest = lane.read(qual)["selftests"]["operators"]["diff"]
    if not selftest["passed"]:
        raise ValueError("TP174 difference operator failed its selftest")
    require_pin(opfile, selftest["sha256"])
    spec = importlib.util.spec_from_file_location("topup_op_diff", opfile)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    source = week / "copies/events.npz"
    require_pin(source, lane.read(binding)["sourcePin"])
    with np.load(source, allow_pickle=False) as data:
        z, labels, writers = columns(data["Y"]), data["emotion"], data["writer"]
    results, words = {}, {}
    pairs = [("other_responsblt", "self_control"), ("who", "undo")]
    for a, b in (("anger", "sadness"), ("fear", "anger"), ("fear", "sadness")):
        check()
        r = op.run(z, labels, a, b, writers, pairs=pairs, B=2000, n_shuffle=200,
                   seed=0, names=RATINGS + ["undo", "who"])
        key = a + "-" + b
        results[key] = r
        if a == "anger":
            words["anger-self-control"] = op.verdict(r, "higher", col="self_control", m=m_d)
            words["anger-responsibility-separation"] = op.verdict(r, "separates_better", pair=pairs[0], m=m_pair)
        else:
            words[key + "-predicted-consequences"] = op.verdict(r, "lower", col="predict_conseq", m=m_d)
    return {"panels": results, "registered": words, "m_d": m_d, "m_pair": m_pair,
            "smallestDetected": entries["smallest planted difference found"][0],
            "calibrationPin": lane.pin(cal_path), "sourcePin": lane.pin(source), "operatorPin": lane.pin(opfile),
            "limit": "Writers recalled events for an assigned feeling and rated them after the fact."}
