"""The December 12 addendum uses the existing counted Round 42 lanes."""

import hashlib
import subprocess

import word_table_lane as lane
from rapid_gpu import require_pin

PACKET = "TOMPATHY_0.3_ENGINE_TOPUP_2026-12-12.md"
PACKET_PIN = "61c437f71fe3a912afe55c5d58f0d67ce2402b3a1ea6ff528f9569d59b8a32ec"
BUNDLE = "PREFLIGHT_2026-12-12.zip"
BUNDLE_PIN = "dcdda0013092c2e82196469e8f7ad953c36d99dbcbe10f8082a3d66f7944d3e1"
READER_JOBS = {"G61", "G62", "G63", "Q89", "Q90"}


def is_unit(name):
    prefix = name.partition("-")[0]
    return name in READER_JOBS or (prefix.startswith("TP") and prefix[2:].isdigit()
                                   and 173 <= int(prefix[2:]) <= 182)


def registration(root):
    commit = subprocess.check_output(
        ["git", "log", "--diff-filter=A", "-1", "--format=%H", "--", PACKET],
        cwd=root, text=True,
    ).strip()
    for path, pin in [(PACKET, PACKET_PIN), ("docs/exchange/" + BUNDLE, BUNDLE_PIN)]:
        require_pin(root / path, pin)
        data = subprocess.check_output(["git", "show", commit + ":" + path], cwd=root)
        if hashlib.sha256(data).hexdigest() != pin:
            raise ValueError("Top-up registration differs: " + path)
    return commit


def qualify(week, dest, check):
    from zipfile import ZipFile

    from w39_leg40_bundle import unpack
    from w39_week42 import suite

    archive = week / "week42/intake" / BUNDLE
    require_pin(archive, BUNDLE_PIN)
    with ZipFile(archive) as bundle:
        readme = bundle.read("PREFLIGHT_2026-12-12/README.txt")
    unpack(week, archive, pin=BUNDLE_PIN, folder="bundle43", prefix="PREFLIGHT_2026-12-12",
           handoff="README.txt", handoff_pin=hashlib.sha256(readme).hexdigest())
    result = {}
    for label, mode in [("selftests", "--selftests"), ("replay", "--all")]:
        folder = dest / label
        folder.mkdir(exist_ok=True)
        receipt = folder / "receipt.json"
        if receipt.exists():
            row = lane.read(receipt)
            if row["mode"] != mode or row["bundlePin"] != BUNDLE_PIN:
                raise ValueError("Unbound previous qualification receipt")
        else:
            row = suite(week, folder, mode, check, topup=True)
            lane.write(receipt, row)
        result[label] = row
    return result


def event_bind(week):
    import numpy as np
    from w39_event import RATINGS

    path = week / "copies/events.npz"
    require_pin(path, lane.read(path.with_suffix(".json"))["pin"])
    with np.load(path, allow_pickle=False) as data:
        writers, feelings, ratings = data["writer"], data["emotion"], data["Y"]
    counts = {}
    for emotion in ("anger", "sadness", "fear"):
        mask = feelings == emotion
        counts[emotion] = {"events": int(mask.sum()), "writers": len(set(writers[mask]))}
    _, n = np.unique(writers, return_counts=True)
    if ratings.shape != (6600, len(RATINGS)) or len(n) != 2379 or min(x["events"] for x in counts.values()) < 2:
        raise ValueError("Original event intake differs")
    return {"feelings": counts, "writers": len(n), "repeatedWriters": int(sum(n >= 2)),
            "ratingLevels": {k: np.unique(col[np.isfinite(col)]).tolist() for k, col in zip(RATINGS, ratings.T, strict=True)},
            "sourcePin": lane.pin(path)}


def measure(week, name, dest, check):
    if name.startswith("TP182-qualify"):
        data = qualify(week, dest, check)
    elif name == "TP174-bind":
        data = event_bind(week)
    elif name == "TP174-pairs":
        from w39_week42_topup_pairs import event_pairs

        data = event_pairs(week, check)
    elif name in ("TP173-bind-stories-census", "TP173-bind-talk-census"):
        from w39_week42_topup_shapes import correct_census

        check()
        data = correct_census(week, name.removeprefix("TP173-bind-").removesuffix("-census"))
    elif name.startswith("TP173-bind-"):
        from w39_week42_topup_shapes import bind

        data = bind(week, name.removeprefix("TP173-bind-"), check)
    elif name in ("TP175-bind", "TP176-bind", "TP180-bind"):
        from w39_week42_topup_bindings import measure as bind_other

        data = bind_other(week, name, check)
    elif name == "TP176-paired-leads":
        from w39_week42_writer_pair import measure as paired_leads

        data = paired_leads(week, check)
    elif name == "TP176-cal":
        from w39_week42_topup_writer_cal import calibrate_writer

        data = calibrate_writer(week, dest, check)
    elif name in ("TP176-writer", "TP176-readers"):
        from w39_week42_topup_writer import fit as writer_comparison

        data = writer_comparison(week, name, dest, check)
    elif name in ("TP175-event", "TP175-halves", "TP175-respondent", "TP175-three-ratings"):
        from w39_week42_topup_isear import measure as isear

        data = isear(week, name, check)
    elif name == "TP177-agree":
        from w39_week42_r44_inventory import agree
        data = agree(week, check)
    elif name == "TP177-sort":
        from w39_week42_outcome_sort import measure as outcome_sort

        data = outcome_sort(week, check)
    elif name == "TP177-list":
        from w39_week42_topup_labels import measure as outcome_list

        data = outcome_list(week, check)
    elif name == "TP178-build":
        from w39_week42_topup_lag import build

        data = build(week, check)
    elif name == "TP178-cal":
        from w39_week42_topup_lag_worlds import measure as lag_calibration

        data = lag_calibration(week, dest, check)
    elif name == "TP178-waves":
        from w39_week42_topup_lag import measured_waves

        data = measured_waves(week, dest, check)
    elif name == "TP178-factor-validity":
        from w39_week42_worry_factors import measure as factor_check

        data = factor_check(week, check)
    elif name == "TP178-waves-sensitivity":
        from w39_week42_topup_lag import sensitivity

        data = sensitivity(week, dest, check)
    elif name == "TP179-draw":
        from w39_week42_topup_battles import second_draw

        data = second_draw(week, check)
    elif name in ("TP179-fit", "TP179-back"):
        from w39_week42_second_votes import measure as second_votes

        data = second_votes(week, name, check)
    elif name == "TP179-cal":
        from w39_week42_topup_vote_cal import measure as vote_calibration

        data = vote_calibration(week, dest, check)
    elif name == "TP181-Q90-missing":
        from w39_week42_second_votes import missing_bounds

        data = missing_bounds(week, check)
    elif name == "TP181-TP62":
        from w39_week42_content_audit import measure as content_audit

        data = content_audit(week, dest, check)
    elif name in ("TP181-G61-coverage", "TP181-G63-coverage"):
        from w39_week42_reader_coverage import audit

        data = audit(week, name, check)
    elif name == "TP181-Q83-coverage":
        from w39_week42_panel_overlap import q83

        data = q83(week, check)
    elif name == "TP181-class":
        from w39_week42_topup_audit import classify

        check()
        data = classify(week)
    elif name in ("TP181-TP62-writer-weight", "TP181-TP39", "TP181-TP48-paired", "TP181-TP68-meter", "TP181-TP68-auc", "TP181-R40-TP117-waves", "TP181-R40-TP118-support", "TP181-TP51-chat-control-parts", "TP181-TP55", "TP181-TP51-chat", "TP181-TP50", "TP181-TP34-word-lifts", "TP181-TP48-W", "TP173-display-ceiling", "TP181-Q82-coverage",
                  "TP181-TP39-disjoint", "TP181-TP68-paired", "TP176-count-halves", "TP181-TP10-unseen", "TP181-TP35-suddenness",
                  "TP181-TP54", "TP181-TP54-paired", "TP181-TP83", "TP181-TP83-unseen",
                  "TP181-TP44", "TP181-TP44-within", "TP181-TP88-events", "TP181-TP129-partner"):
        from w39_week42_audit_worker import measure as audit_worker

        data = audit_worker(week, name, dest, check)
    elif name == "TP181-E-TP16":
        from w39_week42_topup_audit_worry import measure as audit_worry

        data = audit_worry(week, check)
    elif name == "TP181-E-TP10-features":
        from w39_week42_topup_audit_features import measure as audit_features

        data = audit_features(week, check)
    elif name == "TP173-reread":
        from w39_week42_topup_reread import reread

        data = reread(week, check)
    elif name.startswith("TP173-cal-") or name in ("TP174-cal", "TP175-cal"):
        from w39_week42_topup_cal import calibrate

        data = calibrate(week, name, dest, check)
    else:
        raise ValueError("Unimplemented top-up unit: " + name)
    return dict(data, unit=name, bundlePin=BUNDLE_PIN, packetPin=PACKET_PIN)
