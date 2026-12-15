"""Repeat TP51's within- and between-writer comparisons on its original chat arm."""

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.tp36 import verify_order
from tompathy_engine.eval.readers.tp39 import TP28, q6_features, saved
from tompathy_engine.packs.trigger import FEATURES, TAGS
from w39_week42_chat_audits import controls
from w39_week42_need_auc import clear
from week_competence import PARTS, source_table

PARENT = "3e35ddae08b57d7b2f9720ecf0182b7d12e31bb84030134e64618ff31e3cc69b"


def inputs(week, check):
    local = week.parent
    parent = local.parent / "engine/validation/readers-tp51-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    folder = local / "nine-channel/tp28-a"
    require_pin(folder / "receipt.json", TP28)
    receipt = lane.read(folder / "receipt.json")
    frame, identity = ed_situations(local / "readers/data/empathetic-dialogues")
    if receipt["sources"]["ed"]["identity"] != identity or receipt["protocol"][
        "tags"
    ] != list(TAGS):
        raise ValueError("TP51 tag or input identities differ")
    path = saved(folder, "ed/scores.npz", receipt)
    verify_order(path, frame.id)
    with np.load(path, allow_pickle=False) as f:
        tags = f["scores"].astype(float)
    features, pin = q6_features(frame, local / "word-table", check)
    plain, pins = controls(week, frame)
    eligible = frame.groupby("writer").id.transform("count").to_numpy() >= 8
    ids, owners = frame.id.to_numpy()[eligible], frame.writer.to_numpy()[eligible]
    tags, features = tags[eligible], features[eligible].copy()
    if pin != original["q6"]:
        raise ValueError("Original chat reader differs")
    return tags, features, owners, ids, plain[eligible], pins, original


def adjusted_table(tags, features, owners, ids, plain, check):
    cols = [FEATURES.index(k) for k in PARTS]
    valid = np.isfinite(features[:, cols]).all(1) & np.isfinite(tags).all(1)
    tags, features = tags.copy(), features.copy()
    x, people = plain[valid], owners[valid].astype(str)
    features[np.ix_(valid, cols)] = clear(features[np.ix_(valid, cols)], x, people)
    tags[valid] = clear(tags[valid], x, people)
    return source_table(tags, features, owners, ids, None, check)


def measure(week, check):
    tags, features, owners, ids, plain, pins, original = inputs(week, check)
    raw = source_table(tags, features, owners, ids, None, check)
    if raw != original["chat"]:
        raise ValueError("Original chat-arm estimates differ")
    adjusted = adjusted_table(tags, features, owners, ids, plain, check)
    if raw["support"] != adjusted["support"]:
        raise ValueError("The paired chat population changed")
    return {
        "parentPin": PARENT,
        "q6": original["q6"],
        "readerPins": pins,
        "adjusted": adjusted,
        "original": raw,
        "limit": "Fixed held-out residuals; the cross-half comparison uses the original writer roster. The blog arm had zero complete authors.",
    }
