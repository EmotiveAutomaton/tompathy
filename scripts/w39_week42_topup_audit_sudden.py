"""TP181-TP35-suddenness. Keep the original slope and show the head-to-head separately."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_lead import margins
from w39_week42_parent_pairs import signed
from w39_week42_topup_audit_features import SOURCE_CAL
from w39_week42_topup_lag import operator

ORIGINAL = "6c84b70f2a76a73caffbecb3a1c4a2a5c0bebbd1ecd7f66a6db1c2a93d8339aa"
WORDS = ("anger", "sadness")


def slope_word(est, lo, hi):
    if lo > 0 and est >= .08:
        return "kept"
    return "gone" if hi < .08 else "could not say"


def measure(week, check):
    import pandas as pd
    from tompathy_engine.eval.readers.tp35 import CONTROLS, WriterMoments, slopes

    repo = week.parents[1]
    original = repo / "engine/validation/readers-suddenness-2026-11.json"
    require_pin(original, ORIGINAL)
    parent = lane.read(original)
    census = week / "cards/TP181-class/result.json"
    row = next(x for x in lane.read(census)["rows"] if x["study"] == "TP35-suddenness")
    require_pin(repo / row["originalReport"], row["originalReportPin"])
    cal = repo / "docs/exchange/r42/block-06/results/TP160-events.json"
    require_pin(cal, SOURCE_CAL)
    m, mc, _ = margins(lane.read(cal)["aggregate"]["calibration"])
    archive = week / "copies/events.npz"
    require_pin(archive, lane.read(archive.with_suffix(".json"))["pin"])
    with np.load(archive, allow_pickle=False) as p:
        people, group = np.unique(p["writer"], return_inverse=True)
        plain, text = event_plain_rows(week, p["id"])
        df = pd.DataFrame(p["Y"], columns=RATINGS)
        df["emotion"], df["writerIndex"] = p["emotion"], group
        df["words"], df["signedB"], df["signedW"] = plain[:, 0], plain[:, 1], signed(p["W"])
    if len(people) != parent["writers"] or len(df) != parent["releasedReports"]:
        raise ValueError("TP35 census mismatch")
    op = operator(week)
    cols = ["suddenness", *CONTROLS]
    terms = ["words", "signedB"]
    fits, models = {}, {}
    nw = len(people)
    for word in WORDS:
        check()
        g = df[df["emotion"] == word]
        if len(g) != 550 or g[[*cols, *terms, "signedW", "intensity"]].isna().any().any():
            raise ValueError("The two original feeling panels must be complete")
        orig = WriterMoments(g, [*cols, "intensity"])
        ref = slopes(orig.correlation(np.ones((1, nw)))[1], len(cols))[0, 0]
        target = parent["rows"]["suddenness/" + word]["estimate"]
        if not np.isclose(ref, target, rtol=0, atol=1e-10):
            raise ValueError("TP35 slope did not reproduce")
        models[word] = WriterMoments(g, [*cols, *terms, "intensity"])
        paired = g.groupby("writerIndex")[["signedB", "signedW"]].mean()
        agreement = float(paired.corr().iloc[0, 1])
        if len(paired) < 100 or not 0 < agreement <= 1:
            raise ValueError("Insufficient agreement for the descriptive head-to-head")
        result = op.run(g["intensity"].to_numpy(), g[["suddenness"]].to_numpy(), g[terms].to_numpy(),
                        group=g["writerIndex"].to_numpy(), n_folds=5, B=2000, n_shuffle=200, seed=0,
                        rel_b=[1., agreement], score_names=["intensity"])
        fits[word] = {"reports": len(g), "people": len(paired), "agreement": agreement,
                      "original": target, "replay": float(ref), "predictive": result,
                      "sourceWord": op.word(result, m, mc)}
    rng = np.random.default_rng(23)
    values = {word: [] for word in WORDS}
    for i in range(81):
        check()
        draw = np.ones((1, nw)) if i == 0 else rng.multinomial(nw, np.full(nw, 1/nw), size=25)
        for word, model in models.items():
            values[word].extend(slopes(model.correlation(draw)[1], len(cols)+2)[:, 0])
    values["angerMinusSadness"] = np.subtract(values["anger"], values["sadness"])
    effects = {}
    for key, data in values.items():
        if len(data) != 2001 or not np.isfinite(data).all():
            raise ValueError("Incomplete slope bootstrap")
        lo, hi = np.quantile(data[1:], [.025, .975])
        effects[key] = {"est": float(data[0]), "lo": float(lo), "hi": float(hi)}
    return {"adjusted": effects, "word": slope_word(**effects["anger"]), "fits": fits,
            "slopeMargin": .08, "mLeads": m, "mCorrected": mc,
            "limit": "The green quantity is the within-anger slope. The predictive comparison uses reported "
                     "suddenness, a human response. The full-source predictive margins are descriptive here. "
                     "The paired draws use the salted writer order. The original anger-minus-sadness miss stands.",
            "pins": {"parent": ORIGINAL, "classification": lane.pin(census), "data": lane.pin(archive),
                     "text": lane.pin(text), "operator": lane.pin(Path(op.__file__)), "calibration": SOURCE_CAL}}
