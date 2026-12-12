"""Describe the saved TP119 acceptance residual against length and pleasantness."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import spearmanr
from w39_leg40_topics import source_panel
from w39_source import WAVES
from w39_week41_topics import writer_means
from w39_week42_cards import old_panels, qualified
from w39_week42_lead import answer_panel, margins, sample_writers
from w39_week42_parent_pairs import signed
from w39_week42_wave_pairs import CALIBRATION

UNIT = "TP163-TP119-waves"
PARENT = "b021208426a8a3b2aa2d409040f43e6910c61dae8c232d8711aba3800fca77c1"
FIELD = "separatedfamily"


def source(week, check):
    folder = week / "cards/TP119-waves"
    require_pin(folder / "result.json", PARENT)
    parent = lane.read(folder / "result.json")
    original = parent["tables"]["both-k32-adjusted"]["result"]
    saved_path = folder / "writer-rows/both-k32-adjusted.json"
    scores = lane.read(saved_path)
    rows, _, who, _, outcome, names, _ = source_panel(week, WAVES, check)
    n = len(scores["ids"])
    if (
        n != 1152
        or len(rows) != 7299
        or scores["ids"] != list(range(n))
        or (
            scores["n_texts"] != np.bincount(who).tolist()
            or original["score_names"] != names
        )
    ):
        raise ValueError("Writer order, count or outside outcomes differ from TP119")
    j, i = names.index(FIELD), original["reading_names"].index("acceptance")
    targets = outcome[:, j]
    y = writer_means(targets[:, None], who, np.isfinite(targets))[:, 0]
    folds = np.asarray(scores["fold"])
    if set(folds) != set(range(5)):
        raise ValueError("The original five folds are required")
    # TP119 reversed the sign of the acceptance tie to family separation.
    residual = -np.asarray(scores["resid"][i], float)
    views = {
        "resid": residual,
        "raw": -np.asarray(scores["raw"][i], float),
        "topic": np.asarray(scores["pred"][j], float),
    }
    expected = original["stage2"]["acceptance"][FIELD]
    replay = {}
    for key, z in views.items():
        r = float(spearmanr(z, y, nan_policy="omit").statistic)
        replay[key] = {
            "parent": expected[key],
            "observed": r,
            "matches": bool(np.isclose(r, expected[key], rtol=0, atol=1e-8)),
        }
    path = week / "cards/TP163-cal-waves/result.json"
    require_pin(path, CALIBRATION)
    c = lane.read(path)["sources"]["waves"]
    primary, wp = answer_panel(week, "G54", 6693)
    sample, bp = answer_panel(week, "Q79", 8536)
    sampled, _, sp = sample_writers(week, "waves", check)
    orig_who, events, first, second, ep = old_panels(week, "waves-events")
    if (
        list(primary) != [r["id"] for r in rows if r["kind"] != "event"]
        or events.tolist() != [r["id"] for r in rows if r["kind"] == "event"]
        or orig_who.tolist() != [r["writer"] for r in rows if r["kind"] == "event"]
    ):
        raise ValueError("The original long, short and event appraisal orders differ")
    if (wp, bp, sp) != (
        c["sourcePins"]["G54"],
        c["sourcePins"]["Q79"],
        c["sourcePins"]["sample"],
    ):
        raise ValueError("The saved sampled reader panels changed")
    keys = {r["id"]: k for k, r in enumerate(rows)}
    ia = np.array([keys[k] for k in primary])
    ie = np.array([keys[k] for k in events])
    ib = np.array([keys[k] for k in sampled])
    first_all = np.full(len(rows), np.nan)
    paired = np.full(len(rows), np.nan)
    first_all[ia] = signed(np.asarray(list(primary.values()), float))
    first_all[ie] = signed(first)
    paired[ie] = signed(second)
    paired[ib] = signed(np.asarray([sample[k] for k in sampled], float))
    selected = np.unique(who[ib])
    ok = np.isfinite(first_all) & np.isfinite(paired) & np.isin(who, selected)
    a = writer_means(first_all[:, None], who, ok)[:, 0]
    b = writer_means(paired[:, None], who, ok)[:, 0]
    good = np.isfinite(a) & np.isfinite(b)
    agreement = {
        "writers": int(good.sum()),
        "pairedTexts": int(ok.sum()),
        "pearson": float(np.corrcoef(a[good], b[good])[0, 1]),
    }
    sizes = np.array([len(r["text"].split()) for r in rows])
    if sizes.min() < 1:
        raise ValueError("Empty source text")
    plain = np.column_stack(
        [
            writer_means(np.log(sizes)[:, None], who, np.ones(len(who), bool))[:, 0],
            writer_means(first_all[:, None], who, np.isfinite(first_all))[:, 0],
        ]
    )
    pins = {
        "parent": PARENT,
        "writerRows": lane.pin(saved_path),
        "source": lane.pin(week / "sources" / (WAVES + ".json")),
        "readerW": wp,
        "readerB": bp,
        "eventReaders": ep,
        "calibration": CALIBRATION,
        "sample": sp,
        "operator": lane.pin(week / "bundle42/ops/op_lead.py"),
    }
    return y, residual, folds, plain, replay, agreement, pins, c


def fit(week, check):
    op = qualified(week, "lead")
    y, x, folds, plain, replay, agreement, pins, c = source(week, check)
    supported = agreement["writers"] >= 100 and 0 < agreement["pearson"] <= 1
    output = {}
    for form, features, rel in (
        ("length", plain[:, :1], [1.0]),
        ("signed", plain, [1.0, agreement["pearson"]] if supported else None),
    ):
        check()
        path = week / "cards" / UNIT / (form + ".json")
        binding = {"pins": pins, "form": form}
        if path.exists():
            z = lane.read(path)
            if z["binding"] != binding:
                raise ValueError("The saved wave residual form differs")
            result = z["result"]
        else:
            result = op.run(y, x, features, folds=folds, rel_b=rel, score_names=[FIELD])
            lane.write(path, {"result": result, "binding": binding})
        output[form] = result
    return {
        "unit": UNIT,
        "pins": pins,
        "writers": len(y),
        "texts": 7299,
        "folds": 5,
        "replay": replay,
        "forms": output,
        "agreement": agreement,
        "margins": margins(c)[:2],
        "word": "descriptive",
        "method": "Use the saved 32-topic, text-type-adjusted residual and the five original folds. Average log length over all texts and signed pleasantness over available readings for each writer. The packet assigns W to long and short narratives and B to event texts. Agreement exchanges those readers on the same available texts of the sampled writers.",
    }


def measure(week, check):
    from w39_cpu import guarded_child

    path = week / "cards" / UNIT / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week)]
    if not path.exists() and guarded_child(cmd, check):
        raise RuntimeError("The wave residual comparison stopped before saving")
    d = lane.read(path)
    if d["unit"] != UNIT or d["pins"]["parent"] != PARENT:
        raise ValueError("Wrong saved parent")
    return d


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk = Path(sys.argv[1])
    use_operators(wk)
    lane.write(
        wk / "cards" / UNIT / "operator-result.json",
        fit(wk, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))),
    )
