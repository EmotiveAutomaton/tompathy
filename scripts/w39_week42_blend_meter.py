"""Round 42 head-to-head on TP68's three original embarrassment forecasts."""

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from sklearn.metrics import roc_auc_score
from tompathy_engine.eval.readers.affect_data import ed_situations
from w39_week42_blend_plain import PARENT
from w39_week42_chat_audits import controls
from w39_week42_topup_lag import operator


def measure(week, check, *, paired=False):
    parent = week.parents[1] / "engine/validation/readers-tp68-blend-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    earlier = week / "cards/TP181-TP68-auc/result.json"
    auc = lane.read(earlier)
    if auc["parentPin"] != PARENT:
        raise ValueError("AUC companion source differs")
    rapid = week.parent / "rapid-20261127"
    design = rapid / "TP68-design-a"
    require_pin(design / "receipt.json", original["designReceiptPin"])
    meta = lane.read(design / "receipt.json")["result"]
    frame, intake = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    if intake["intakePin"] != meta["source"]["sourceIntake"]:
        raise ValueError("Chat source intake differs")
    require_pin(design / "fixed.npz", meta["filePin"])
    with np.load(design / "fixed.npz", allow_pickle=False) as d:
        folds, who, labels = d["fold"], d["writer"], d["wordNames"][d["label"]]
    y = labels == "embarrassed"
    if not np.array_equal(frame.label, labels) or not np.array_equal(np.unique(frame.writer, return_inverse=True)[1], who):
        raise ValueError("Original chat rows differ")
    plain, pins = controls(week, frame)
    if pins != auc["readerPins"]:
        raise ValueError("G55 control segments changed")
    unit = "TP181-TP68-meter"
    variants = [("registered", plain, None), ("length", plain[:, :1], None)]
    agreement = None
    if paired:
        from w39_week42_q83_pairs import paired_source
        from w39_week42_second import paired_controls
        from w39_week42_parent_pairs import signed
        from rapid_inputs import key

        unit = "TP181-TP68-paired"
        previous = week / "cards/TP181-TP68-meter/result.json"
        require_pin(previous, "ccbb222dd5fed4fbb7892e2f9a167bdd06b4021f56ab8c9afc025b3d23fd21ad")
        ids, first, second, pins = paired_source(week, "G55")
        if ids != [key("ed", item) for item in frame.id] or not np.array_equal(signed(first), plain[:, 1]):
            raise ValueError("First-reader order or signed covariate differs")
        values, agreement, reliability = paired_controls(first, second, who)
        variants = [(label, np.column_stack((plain[:, 0], rating)),
                     [1., reliability["textPearson"][label]] if reliability["textPearson"][label] else None)
                    for label, rating in values.items()]
    op = operator(week)
    forms = {}
    for kind in ("vector", "outputs", "blend"):
        check()
        pred = np.full(len(who), np.nan)
        for k, fold_pin in enumerate(original["foldReceiptPins"]):
            folder = rapid / f"TP68-fold-{k}-a"
            require_pin(folder / "receipt.json", fold_pin)
            path = folder / (kind + "-embarrassed.npz")
            require_pin(path, lane.read(folder / "receipt.json")["result"]["files"][path.name])
            with np.load(path, allow_pickle=False) as a:
                if not np.array_equal(a["index"], np.flatnonzero(folds == k)):
                    raise ValueError("Prediction row order differs")
                pred[a["index"]] = a["forecast"]
        if abs(roc_auc_score(y, pred) - auc["pairedAUC"]["embarrassed"][kind]["originalAUC"]) > 1e-10:
            raise ValueError("Discrimination differs from the verified AUC audit")
        forms[kind] = {}
        for label, x, rel in variants:
            check()
            path = week / "cards" / unit / (kind + "-" + label + ".json")
            binding = {"source": lane.pin(earlier), "kind": kind, "form": label, "controlPins": pins}
            if not path.exists():
                fit = op.run(y.astype(float), None, x, reading_pred=pred, group=who, folds=folds,
                             score_names=["assigned embarrassed"], rel_b=rel, B=2000, n_shuffle=200)
                if fit["void"]:
                    raise ValueError("The observed forecast is void")
                lane.write(path, {"binding": binding, "result": fit})
            side = lane.read(path)
            if side["binding"] != binding:
                raise ValueError("Saved operator result belongs to a different comparison")
            forms[kind][label] = side["result"]
    return {"parentPin": PARENT, "aucAuditPin": lane.pin(earlier), "reports": len(y), "assigned": int(y.sum()),
            "writers": len(np.unique(who)), "readerPins": pins, "forms": forms,
            **({"pairedAgreement": agreement, "previousPin": lane.pin(previous)} if paired else {}),
            "limit": ("The two readers can share systematic errors. No source margin qualified for this outcome." if paired else
                      "Ordinary rank-skill and added skill for one assigned word. The paired Q83/G55 reliability and a qualified source margin are unavailable at registration. No corrected or calibrated word is claimed.")}
