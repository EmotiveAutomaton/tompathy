"""TP181-E-TP16. Audit only the exact-text overlap with existing Worry Waves ratings."""

from collections import Counter

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_rosters import copied
from w39_source import WAVES
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed
from w39_week42_topup_lag import operator

SOURCE = "../readers/data/worry/data_phase_1/files/meta/rwwd_full.csv"
RECEIPT = "../readers/tp16-c/receipt.json"
FORECASTS = "../readers/tp16-c/forecasts.npz"
PINS = {
    SOURCE: "ff47e3e7860f4c63be356fa7eec6be6587422fef1ec1e94f28b1be8d33c4d7dd",
    RECEIPT: "99da1d6376ce2cdd480afb2d9f62f7330f4399b4f614eddcda8dbe5aacf7d457",
    FORECASTS: "f2eca55a799d37c0eb5bf5a664b53315f506919c971b5f0a1eea1d7f06007b84",
}


def match(texts, rows):
    """No normalization, proximity matching or inference about writer identity."""
    count = Counter(texts)
    longs = [row for row in rows if row["kind"] == "long"]
    other = Counter(row["text"] for row in longs)
    index = {row["text"]: row["id"] for row in longs}
    return [(i, index[t]) for i, t in enumerate(texts) if t and count[t] == other[t] == 1]


def measure(week, check):
    import pandas as pd
    from sklearn.model_selection import GroupKFold

    op = operator(week)
    classification = week / "cards/TP181-class/result.json"
    row = next(x for x in lane.read(classification)["rows"] if x["study"] == "E-TP16")
    parent = week.parents[1] / row["originalReport"]
    require_pin(parent, row["originalReportPin"])
    if lane.read(parent)["sourceReceiptPin"] != PINS[RECEIPT]:
        raise ValueError("Wrong TP16 parent")
    for filename, pin in PINS.items():
        require_pin(week / filename, pin)
    frame = pd.read_csv(week / SOURCE, usecols=["text_long", "worry"])
    texts = list(frame.text_long)
    with np.load(week / FORECASTS, allow_pickle=False) as archive:
        y, pred, who = archive["truth"].ravel(), archive["fine_tuned"].ravel(), archive["writers"]
    if (not np.array_equal(y, frame.worry) or not np.isfinite(pred).all()
            or not np.array_equal(who, np.arange(2500).astype(str))):
        raise ValueError("Changed original TP16 panel")
    replay = float(1 - np.sum((pred - y)**2) / np.sum((y - y.mean())**2))
    prior = lane.read(week / RECEIPT)["rows"]["fine_tuned"]["targets"]["worry"]["r2"]
    if abs(replay - prior) > 1e-10:
        raise ValueError("Original held-out R squared differs")
    pairs = match(texts, copied(week, WAVES))
    if len(pairs) != 677:
        raise ValueError("Exact-text coverage changed")
    codes, code_pins = answer_panel(week, "G54", 6693)
    ix = np.array([i for i, _ in pairs])
    val = signed(np.array([codes[key] for _, key in pairs], dtype=float))
    keep = np.isfinite(val)
    ix, val = ix[keep], val[keep]
    folds = np.empty(len(y), dtype=int)
    for f, (_, test) in enumerate(GroupKFold(5).split(texts, groups=who)):
        folds[test] = f
    plain = np.column_stack((np.log([len(texts[i].split()) for i in ix]), val))
    check()
    # No transferred reliability or calibration from a different-sized cohort.
    result = op.run(y[ix], None, plain, reading_pred=pred[ix, None], folds=folds[ix],
                    group=who[ix], score_names=["worry"], n_folds=5, ridge=1.,
                    B=2000, n_shuffle=200, seed=0)
    return {"status": "partial coverage", "word": "could not say", "original": len(y),
            "originalR2": prior, "reproducedR2": replay, "uniqueMatches": len(pairs),
            "ratedMatches": len(ix), "result": result, "margin": None,
            "limit": "Only unique exact text matches with a signed reader W score enter the descriptive comparison. "
                     "Matching text does not establish a cross-study identity. No full-cohort margin or verdict follows.",
            "pins": {"source": PINS, "parent": lane.pin(parent), "classification": lane.pin(classification),
                     "operator": lane.pin(op.__file__), "G54": code_pins,
                     "roster": lane.pin(week / "copies" / (WAVES + ".json"))}}
