"""TP181 review of the two registered TP48 chat contrasts with workstation text controls."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_inputs import key
from sklearn.metrics import roc_auc_score
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.person_halves import resamples, summary
from tompathy_engine.eval.readers.tp39 import saved
from w39_week42_lead import answer_panel
from w39_week42_need_auc import clear
from w39_week42_parent_pairs import signed
from w39_week42_topup_lag import operator
from week_pride_inputs import SOURCE

PARENT = "4b1bfe051c7a51e29bcc8f95c6ac9201035416f0922b11ba095c10998b1b9a74"


def auc_interval(labels, scores, owners, weights, check):
    draws = []
    for i, draw in enumerate(weights):
        if i % 100 == 0:
            check()
        row_weights = draw[owners]
        if min(row_weights[labels].sum(), row_weights[~labels].sum()) <= 0:
            draws.append(np.nan)
        else:
            draws.append(roc_auc_score(labels, scores, sample_weight=row_weights))
    return summary(draws[0], np.array(draws[1:]))


def measure(week, check, *, paired=False):
    repo = week.parents[1]
    parent = repo / "engine/validation/readers-tp48-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    frozen = week.parent / "nine-channel/tp30-frozen-a"
    require_pin(frozen / "receipt.json", SOURCE)
    receipt = lane.read(frozen / "receipt.json")
    frame, identity = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    audit = lane.read(week.parent / "week-20261122/Q21-transfer.json")
    mirror = repo / audit["mirror"]
    require_pin(mirror / "receipt.json", original["source"])
    require_pin(mirror / "ed-ten.npz", audit["files"]["ed-ten.npz"])
    with (np.load(mirror / "ed-ten.npz", allow_pickle=False) as panel,
          np.load(saved(frozen, "ed-profile-forecasts.npz", receipt), allow_pickle=False) as ref):
        ten = panel["ten"]
        if (identity != receipt["sources"]["ed"] or not np.array_equal(frame.id, ref["ids"])
                or not np.array_equal(ten[:, :9], ref["probabilities"])):
            raise ValueError("Original chat report order or channel forecasts differ")
        pride = ten[:, -1].copy()
    answers, pins = answer_panel(week, "G55", 24850)
    if list(answers) != [key("ed", value) for value in frame.id]:
        raise ValueError("G55 IDs differ from the original chat order")
    people = frame.writer.to_numpy(dtype=str)
    unique, ix = np.unique(people, return_inverse=True)
    weights = np.vstack([np.ones(len(unique)), resamples(len(unique))])
    controls = np.column_stack((np.log1p(frame.text.str.split().str.len()),
                                signed(np.array(list(answers.values()), dtype=float))))
    if not np.isfinite(controls).all():
        raise ValueError("Incomplete text controls in G55")
    op = operator(week)
    if paired:
        from w39_week42_repeat_audit import panels

        previous = week / "cards/TP181-TP48-W/result.json"
        require_pin(previous, "538f5835f7eb6d8b6ec041109560527f9bc2548b231e131822c8e50c0028e46b")
        old = lane.read(previous)
        if (old["answerPins"] != pins or old["operatorPin"] != lane.pin(Path(op.__file__))
                or old["scorePin"] != audit["files"]["ed-ten.npz"]):
            raise ValueError("TP48 input mismatch")
        arms, agreement, precision, refs = panels(week, frame, controls)
        out = {}
        for reader in ("B", "mean"):
            out[reader] = {}
            for other in ("joyful", "excited"):
                check()
                use = frame.label.isin(["proud", other]).to_numpy()
                y = frame.label.to_numpy()[use] == "proud"
                previous_panel = old["panels"][other]
                if use.sum() != previous_panel["rows"] or len(set(people[use])) != previous_panel["writers"]:
                    raise ValueError("Different contrast population")
                cols = arms[reader][use]
                residual = clear(pride[use, None], cols, people[use]).ravel()
                auc = auc_interval(y, residual, ix[use], weights, check)
                fit = op.run(y.astype(float), pride[use, None], cols, group=people[use], n_folds=5,
                             B=2000, n_shuffle=200, seed=0, score_names=["proud"],
                             rel_b=[1., precision["textPearson"][reader]])
                out[reader][other] = {"adjusted": auc, "predictive": fit, "rows": int(use.sum()),
                                     "writers": len(set(people[use]))}
        return {"panels": out, "answerPins": refs, "agreement": agreement,
                "firstPin": lane.pin(previous), "parentPin": PARENT, "operatorPin": old["operatorPin"]}
    result = {}
    for other in ("joyful", "excited"):
        use = frame.label.isin(["proud", other]).to_numpy()
        y = frame.label.to_numpy()[use] == "proud"
        raw = auc_interval(y, pride[use], ix[use], weights, check)
        before = original["checks"]["proudVs" + other.capitalize()]
        if raw["validDraws"] != before["validDraws"] or not np.allclose(
                [raw["value"], *raw["interval"]], [before["value"], *before["interval"]], atol=1e-10, rtol=0):
            raise ValueError("The original TP48 AUC and writer interval must reproduce")
        adjusted = clear(pride[use, None], controls[use], people[use]).ravel()
        auc = auc_interval(y, adjusted, ix[use], weights, check)
        fit = op.run(y.astype(float), pride[use, None], controls[use], group=people[use],
                     n_folds=5, B=2000, n_shuffle=200, seed=0, score_names=["proud"])
        result[other] = {"rows": int(use.sum()), "writers": len(set(people[use])), "raw": raw,
                         "adjusted": auc, "predictive": fit}
    return {"panels": result, "parentPin": PARENT, "answerPins": pins,
            "scorePin": audit["files"]["ed-ten.npz"], "operatorPin": lane.pin(Path(op.__file__)),
            "limit": "Assigned chat labels. Corrected prediction and the paired reader arm await source agreement."}
