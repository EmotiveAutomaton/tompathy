"""TP181. Compare the eight saved TP10 forecasts with the registered plain controls."""

import hashlib
import hmac
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_lead import margins
from w39_week42_topup import BUNDLE_PIN

UNIT = "TP181-E-TP10-features"
ORIGINAL = "ac5aa48a1e9a83d681969eadf9c7a8268831be97f8fbbc42b259ff72c226b759"
SPLIT = "91db5a4bc70af4275ecd21562f44196351053c0d3d59ea0e6d9cad6c9f29e756"
SOURCE_CAL = "3737fa329f5a21faa5c32d9b463d49257541e6053fac7b734cc315a5a075c4c2"


def align(ordered_ids, original_people, corpus_ids, corpus_people, secret):
    index = {key: i for i, key in enumerate(corpus_ids)}
    ordered_ids = [str(value) for value in ordered_ids]  # TP10 stored numeric text IDs; the later roster hashed their TSV spelling.
    if len(index) != len(corpus_ids) or len(set(ordered_ids)) != len(ordered_ids):
        raise ValueError("Duplicate event in the saved forecast alignment")
    positions = [index[lane.string_pin("R37:23:envent:" + i)] for i in ordered_ids]
    wanted = [hmac.new(secret, p.encode(), hashlib.sha256).hexdigest() for p in original_people]
    if not np.array_equal(wanted, corpus_people[positions]) or len(set(wanted)) != len(wanted):
        raise ValueError("The original held-out writers or their forecast order differ")
    return positions


def panel(week):
    from tompathy_engine.eval.readers.envent import RATINGS as ORIGINAL_COLUMNS

    root = week.parent / "readers"
    parent = root / "tp10-l3-a/receipt.json"
    require_pin(parent, ORIGINAL)
    original = lane.read(parent)
    ladder = root / "tp10-l0-l2-b"
    require_pin(ladder / "receipt.json", original["ladderReceiptPin"])
    split = ladder / "split.json"
    require_pin(split, SPLIT)
    ids = lane.read(split)["test"]
    row = original["rows"][str(original["selected_seed"])]
    forecast = parent.parent / f"seed-{original['selected_seed']}/predictions.npz"
    require_pin(forecast, row["files"]["predictions.npz"])
    source = week / "copies/events.npz"
    require_pin(source, lane.read(source.with_suffix(".json"))["pin"])
    names = row["features"]["readable"]
    with np.load(forecast, allow_pickle=False) as f, np.load(source, allow_pickle=False) as data:
        corpus = data["id"].tolist()
        idx = align(ids, f["writers"], corpus, data["writer"], (source.parent/"event.salt").read_bytes())
        prediction = f["ratings"][:, [ORIGINAL_COLUMNS.index(k) for k in names]]
        y = data["Y"][idx][:, [RATINGS.index(k) for k in names]]
        group = data["writer"][idx]
    if len(idx) != 1200 or y.shape != (1200, 8) or prediction.shape != y.shape:
        raise ValueError("TP10 feature panel differs from its original size")
    plain, texts = event_plain_rows(week, corpus)
    manifest = {"original": ORIGINAL, "forecast": lane.pin(forecast), "split": SPLIT,
                "eventSource": lane.pin(source), "wordCounts": lane.pin(texts)}
    return y, prediction, plain[idx], group, names, row["features"], original["scope"], manifest


def fit(week):
    root = week / "cards"
    classification = lane.read(root / "TP181-class/result.json")
    record, = (r for r in classification["rows"] if r["study"] == "E-TP10-features")
    if record["form"] != "A" or record["disposition"] != "check original row-level control coverage":
        raise ValueError("Audit classification or original quantity differs")
    cal_path = week.parents[1] / "docs/exchange/r42/block-06/results/TP160-events.json"
    require_pin(cal_path, SOURCE_CAL)
    cal = lane.read(cal_path)["aggregate"]["calibration"]
    lead, corrected, _ = margins(cal)
    qual = lane.read(root/"TP182-qualify-workstation/result.json")
    proof = qual["selftests"]["operators"]["lead"]
    path = week/"bundle43/ops/op_lead.py"
    require_pin(path, proof["sha256"])
    if qual["bundlePin"] != BUNDLE_PIN or not proof["passed"]:
        raise ValueError("Missing lead operator qualification")
    spec = importlib.util.spec_from_file_location("audit_op_lead", path)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    y, pred, plain, group, names, previous, scope, pins = panel(week)
    replay = float(np.sqrt(np.mean((pred - y.astype(np.float32)) ** 2)))
    if not np.isclose(replay, previous["readable8_rmse"], atol=1e-6, rtol=0):
        raise ValueError("Original eight-feature RMSE does not reproduce")
    agreement = lane.read(root/"TP176-bind/result.json")["modelAgreement"]
    result = op.run(y, None, plain, reading_pred=pred, group=group, score_names=names,
                    rel_b=[1., agreement["pearson"]], ridge=1., n_folds=5, B=2000, n_shuffle=200, seed=0)
    return {"unit": UNIT, "work": "audit of eight saved held-out forecasts", "registeredWord": op.word(result, lead, corrected),
            "perFeature": {key: op.word(result, lead, corrected, score=key) for key in names},
            "result": result, "mLeads": lead, "mCorrected": corrected, "calibrationWriters": cal["shape"],
            "agreement": agreement, "people": len(set(group)), "pairedLengthAndValence": int(np.isfinite(plain).all(1).sum()),
            "originalEightRMSE": previous["readable8_rmse"], "reproducedRMSE": replay, "originalFloors": previous["floor"],
            "originalTestReportsWithTrainingWriter": scope["testReportsWithTrainingWriter"],
            "pins": {**pins, "classification": lane.pin(root/"TP181-class/result.json"), "sourceCalibration": SOURCE_CAL,
                     "agreement": lane.pin(root/"TP176-bind/result.json"), "operator": lane.pin(path)}}


def measure(week, check):
    from w39_cpu import guarded_child
    target = week / "cards" / UNIT / "operator-result.json"
    if not target.exists():
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        if guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week)], check, env=env):
            raise RuntimeError("TP10 feature audit exited before saving its result")
    result = lane.read(target)
    if result["unit"] != UNIT or result["pins"]["original"] != ORIGINAL or result["pins"]["sourceCalibration"] != SOURCE_CAL:
        raise ValueError("Stale TP10 feature audit result")
    return result


if __name__ == "__main__":
    week = Path(sys.argv[1])
    lane.write(week / "cards" / UNIT / "operator-result.json", fit(week))
