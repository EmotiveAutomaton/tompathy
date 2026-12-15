"""TP117 topic-only forecasts on the historical event-pleasantness coverage."""

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_topics import source_panel
from w39_source import WAVES
from w39_week41_topics import writer_means
from w39_week42_cards import agreement_stats, old_panels
from w39_week42_forecasts import plain_from_rows
from w39_week42_topup_lag import operator
from w39_worry_followup import load_answers

PARENT = "5e996077c59217b3aedaf2fdb5e52b0cf14e1b90edb9fdf6309441d5fccddda1"


def measure(week, check):
    parent = week / "cards/TP117-waves"
    require_pin(parent / "result.json", PARENT)
    original = lane.read(parent / "result.json")
    rows, _, who, _, scores, names, _ = source_panel(week, WAVES, check)
    events = [r for r in rows if r["kind"] == "event"]
    people, ids, first, second, readers = old_panels(week, "waves-events")
    if ids.tolist() != [r["id"] for r in events] or people.tolist() != [r["writer"] for r in events]:
        raise ValueError("Event roster differs from historical controls")
    answers = load_answers(week / "jobs/Q41" / WAVES, events, "B-features")
    ratings = dict.fromkeys(r["id"] for r in rows)
    ratings.update(zip(ids, answers, strict=True))
    plain = plain_from_rows(who, rows, ratings)
    y = np.column_stack([writer_means(col[:, None], who, np.isfinite(col))[:, 0] for col in scores.T])
    agreement = agreement_stats(people, first, second)
    keep = np.isfinite(plain).all(axis=1)
    if len(y) != 1152 or len(rows) != 7299 or sum(keep) != 511 or agreement["writers"] != 511:
        raise ValueError("TP117 original or TP160 eligible writer count differs")
    op = operator(week)
    panels, pins = {}, {}
    for key, earlier in original["tables"].items():
        check()
        if earlier["result"]["void"]:
            raise ValueError("An originally observable topic fit is void")
        path = parent / "writer-rows" / (key + ".json")
        d = lane.read(path)
        if d["ids"] != list(range(len(y))) or d["n_texts"] != np.bincount(who).tolist():
            raise ValueError("Original writer rows differ")
        pred = np.asarray(d["pred"], float).T
        for i, name in enumerate(names):
            ok = np.isfinite(y[:, i])
            if not np.isclose(op._spear(pred[ok, i], y[ok, i]), earlier["result"]["stage1"][name]["skill"],
                              atol=1e-10, rtol=0):
                raise ValueError("Original TP117 held-out correlation differs for " + name)
        pins[key] = lane.pin(path)
        panels[key] = {}
        for form, x, rel in [("registered", plain, [1., agreement["writerPearson"]]), ("length", plain[:, :1], [1.])]:
            check()
            side = week / "cards/TP181-R40-TP117-waves" / (key + "-" + form + ".json")
            binding = {"parent": PARENT, "panel": pins[key], "form": form, "readers": readers}
            if not side.exists():
                fit = op.run(y[keep], None, x[keep], folds=np.asarray(d["fold"])[keep],
                             score_names=names, reading_pred=pred[keep], rel_b=rel, B=2000, n_shuffle=200)
                if fit["void"]:
                    raise ValueError("Void topic control comparison")
                lane.write(side, {"binding": binding, "result": fit})
            saved = lane.read(side)
            if saved["binding"] != binding:
                raise ValueError("Saved comparison binding differs")
            panels[key][form] = saved["result"]
    return {"parentPin": PARENT, "readerPins": readers, "writerPanelPins": pins, "forecasts": panels,
            "agreement": agreement, "originalWriters": len(y), "eligibleWriters": int(sum(keep)),
            "scoreNames": names, "primary": "both-k16-adjusted",
            "limit": "All 126 original correlations are checked on their original rows. The control comparison covers the 511 writers with historical event pleasantness."}
