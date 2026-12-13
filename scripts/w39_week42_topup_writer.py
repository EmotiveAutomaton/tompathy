"""TP176 compares two targets on the same held-out events, topics and plain controls."""

import csv
import json
import os
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_inputs import key
from w39_event import RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_lead import margins
from w39_week42_topup import BUNDLE_PIN, PACKET_PIN

TOPIC_BASE_PIN = "bb1aa5269205973eef00f5c33d6ecc78458c8ea338103348273dba4fb5ca0313"


def positions(keys, selected):
    index = {item: i for i, item in enumerate(keys)}
    if (
        len(index) != len(keys)
        or len(set(selected)) != len(selected)
        or not set(selected) <= index.keys()
    ):
        raise ValueError("Duplicate or missing event in a source roster")
    return [index[item] for item in selected]


def panel(week, check):
    import pandas as pd
    from tompathy_engine.eval.readers.tp36 import verify_order
    from tompathy_engine.eval.readers.tp39 import TP28, saved
    from week_pride_inputs import SOURCE

    cards = week / "cards"
    binding = lane.read(cards / "TP176-bind/result.json")
    cal = lane.read(cards / "TP176-cal/result.json")
    require_pin(cards / "TP176-bind/result.json", cal["pins"]["binding"])
    if (
        cal["writers"] != 1200
        or cal["state"] != "complete"
        or cal["bundlePin"] != BUNDLE_PIN
        or cal["packetPin"] != PACKET_PIN
        or binding["eventsPerWriter"] != {"1": 1200}
    ):
        raise ValueError("TP176 calibration or event census differs")
    source = week / "copies/events.npz"
    raw = (
        week.parent / "readers/data/crowd-enVent2023/corpus/crowd-enVent_validation.tsv"
    )
    for path in (raw, source):
        require_pin(path, binding["sourcePins"][path.name])
    frame = pd.read_csv(
        raw, sep="\t", quoting=csv.QUOTE_NONE, dtype=str, usecols=["text_id", *RATINGS]
    )
    ids = frame["text_id"].map(lambda v: key("envent", v))
    if (
        len(frame) != 6000
        or len(ids.unique()) != 1200
        or not ids.value_counts().eq(5).all()
    ):
        raise ValueError(
            "Expected five independent ratings on each of 1,200 bound events"
        )
    numeric = frame[RATINGS].apply(pd.to_numeric, errors="coerce").groupby(ids)
    # A partial set of human ratings cannot stand in for the registered five-reader mean.
    means = numeric.mean().where(numeric.count() == 5)
    with np.load(source, allow_pickle=False) as reported:
        all_ids = reported["id"].tolist()
        chosen = np.array(positions(all_ids, means.index.tolist()))
        writers = reported["writer"][chosen]
        order = np.argsort(writers, kind="stable")
        chosen, writers = chosen[order], writers[order]
        selected = [all_ids[i] for i in chosen]
        writer_y = reported["Y"][chosen]
        feelings = np.unique(reported["emotion"][chosen], return_inverse=True)[1]
    if len(set(writers)) != 1200 or writer_y.shape != (1200, len(RATINGS)):
        raise ValueError("The bound writer and event roster differs")
    check()
    carry = week / "copies/carry"
    carry_pins = lane.read(carry / "manifest.json")["files"]
    for path in (carry / "envent-ids.npy", carry / "envent-mark.npz"):
        require_pin(path, carry_pins[path.name])
    indices = positions(
        np.load(carry / "envent-ids.npy", allow_pickle=False).tolist(), selected
    )
    with np.load(carry / "envent-mark.npz", allow_pickle=False) as trained:
        vectors = trained["x"][indices]
    tag_root = week.parent / "nine-channel/tp28-a"
    require_pin(tag_root / "receipt.json", TP28)
    forecasts = saved(
        tag_root, "envent/scores.npz", lane.read(tag_root / "receipt.json")
    )
    frozen = week.parent / "nine-channel/tp30-frozen-a"
    require_pin(frozen / "receipt.json", SOURCE)
    profile = saved(
        frozen, "envent-profile-forecasts.npz", lane.read(frozen / "receipt.json")
    )
    with np.load(profile, allow_pickle=False) as original:
        tag_ids = original["ids"].astype(str)
    verify_order(forecasts, tag_ids)
    indices = positions([key("envent", i) for i in tag_ids], selected)
    with np.load(forecasts, allow_pickle=False) as original:
        tags = original["scores"][indices]
    plain, texts = event_plain_rows(week, all_ids)
    plain = plain[chosen]
    if (
        vectors.ndim != 2
        or vectors.shape[0] != 1200
        or tags.shape != (1200, 19)
        or plain.shape != (1200, 2)
        or not all(np.isfinite(a).all() for a in (vectors, tags, plain))
    ):
        raise ValueError("Incomplete event reading or plain control")
    source_pins = {
        "binding": cal["pins"]["binding"],
        "calibration": lane.pin(cards / "TP176-cal/result.json"),
        "eventArchive": lane.pin(source),
        "validation": lane.pin(raw),
        "texts": lane.pin(texts),
        "tags": lane.pin(forecasts),
        "tagOrder": lane.pin(profile),
        "vectors": carry_pins["envent-mark.npz"],
        "vectorOrder": carry_pins["envent-ids.npy"],
        "eventOrder": lane.string_pin("\n".join(selected)),
    }
    return (
        writers,
        vectors,
        tags,
        feelings,
        plain,
        writer_y,
        means.loc[selected].to_numpy(),
        source_pins,
        cal,
    )


def topic_reading(week, writers, vectors, feelings, pins, check):
    import op_topics_extra as topics

    folder = week / "cards/TP176-writer"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "event-folds.npz"
    binding = lane.string_pin(json.dumps(pins, sort_keys=True))
    if not path.exists():
        check()
        fit = topics.prepare(vectors, writers, feelings, k=16, n_folds=5, seed=41)
        if not (fit["keep"].all() and np.array_equal(fit["uid"], writers)):
            raise ValueError("Topic folds lost events or changed their order")
        if len(fit["folds"]) != 5:
            raise ValueError("Missing topic fold")
        blocks = np.stack([item["Mall"] for item in fit["folds"]])
        folds = fit["fold_w"]
        for f, item in enumerate(fit["folds"]):
            if not np.array_equal(
                item["wtr"], np.flatnonzero(folds != f)
            ) or not np.array_equal(item["wte"], np.flatnonzero(folds == f)):
                raise ValueError("Writer appeared in the wrong topic fold")
        check()
        partial = path.with_suffix(".partial")
        with partial.open("wb") as dest:
            np.savez(
                dest,
                binding=binding,
                blocks=blocks,
                folds=folds,
                reason=fit["reason"] if fit["void"] else "",
                minimum=fit["topics"]["size_min"],
            )
            dest.flush()
            os.fsync(dest.fileno())
        partial.replace(path)
    with np.load(path, allow_pickle=False) as cached:
        if str(cached["binding"]) != binding:
            raise ValueError("Cached topic features have a different source")
        blocks, folds = cached["blocks"], cached["folds"]
        if (
            blocks.shape != (5, len(writers), 16)
            or not np.isfinite(blocks).all()
            or folds.shape != (len(writers),)
            or set(folds) != set(range(5))
            or not np.allclose(blocks.sum(axis=2), 1)
        ):
            raise ValueError("Incomplete event topic cache")
        return (
            list(blocks),
            folds,
            str(cached["reason"]),
            float(cached["minimum"]),
            lane.pin(path),
        )


def fit(week, name, dest, check):
    from w39_week41 import use_operators as install

    install(week, ("bundle43", "bundle42", "bundle41", "bundle40", "bundle"))
    import op_lead
    import op_topics_extra as topics

    writers, vectors, tags, feelings, plain, own, human, pins, cal = panel(week, check)
    cards = week / "cards"
    parent = lane.read(cards / "TP160-events/result.json")
    require_pin(cards / "TP141-events/result.json", parent["pins"]["parent"])
    previous = lane.read(cards / "TP141-events/result.json")
    proof = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(topics.__file__), previous["operatorPin"])
    require_pin(Path(topics._ot.__file__), TOPIC_BASE_PIN)
    require_pin(Path(op_lead.__file__), cal["pins"]["ops/op_lead.py"])
    require_pin(
        cards / "TP182-qualify-workstation/result.json", cal["pins"]["qualification"]
    )
    for method in ("lead", "adds"):
        require_pin(cards / f"TP176-cal/pf_{method}.tsv", cal[method]["tablePin"])
    if (
        parent["primary"] != "both-16"
        or not proof["passed"]
        or proof["sha256"] != previous["operatorPin"]
    ):
        raise ValueError("The parent panel or its topic qualification differs")
    pins.update(
        parent=lane.pin(cards / "TP160-events/result.json"),
        topics=previous["operatorPin"],
        leadOperator=cal["pins"]["ops/op_lead.py"],
    )
    m, mc, _ = margins({"state": "complete", "cells": cal["lead"]["rows"]})
    (adds,) = [
        float(row.split("\t")[1])
        for row in cal["adds"]["notes"]
        if row.startswith("# m_adds\t")
    ]
    if not all(v is not None and np.isfinite(v) for v in (m, mc, adds)):
        raise ValueError("Missing calibrated margin")
    blocks, folds, void, minimum, cache_pin = topic_reading(
        week, writers, vectors, feelings, pins, check
    )
    pins["sharedFolds"] = cache_pin
    role = name.removeprefix("TP176-")
    prev = None
    if role == "readers":
        prev = lane.read(cards / "TP176-writer/result.json")
        if prev["unit"] != "TP176-writer" or prev["pins"] != pins:
            raise ValueError(
                "The two target arms do not share an identical reading and controls"
            )
    y = {"writer": own, "readers": human}[role]
    out = {
        "state": "void" if void else "complete",
        "reason": void,
        "pins": pins,
        "events": len(writers),
        "humanRatingsPerEvent": 5,
        "agreement": cal["readerAgreement"],
        "minimumTrainingTopicSize": minimum,
        "margins": {"lead": m, "corrected": mc, "adds": adds},
        "scores": {},
    }
    if void:
        return out
    for i, rating in enumerate(RATINGS):
        check()
        saved = dest / (rating + ".json")
        if saved.exists():
            row = lane.read(saved)
            if row["pins"] != pins or row["rating"] != rating or row["role"] != role:
                raise ValueError("Completed rating has a different binding")
        else:
            observed = op_lead.run(
                y[:, i],
                {"topics": blocks, "tags": tags},
                plain,
                folds=folds,
                group=writers,
                score_names=[rating],
                rel_b=[1.0, cal["readerAgreement"]],
                seed=0,
            )
            cell = {
                "estimates": observed.get("scores", {}).get(rating),
                "word": op_lead.word(observed, m, mc, rating),
                "correctedAtMargin": op_lead.verdict(
                    observed, "leads_corrected", mc, rating
                ),
                "addAtMargin": op_lead.verdict(observed, "adds", adds, rating),
                "shuffles": observed.get("shuffles_by_score", {}).get(rating),
                "counts": observed["counts"],
            }
            row = {"rating": rating, "role": role, "pins": pins, "cell": cell}
            lane.write(saved, row)
        out["scores"][rating] = row["cell"]
    if prev is not None:
        if set(prev["scores"]) != set(RATINGS):
            raise ValueError("Writer comparison is incomplete")
        out["paired"] = {
            k: {"writer": prev["scores"][k], "readers": out["scores"][k]}
            for k in RATINGS
        }
        out["kept"] = {
            target: sum(
                row[target]["word"]["word"] == "kept" for row in out["paired"].values()
            )
            for target in ("writer", "readers")
        }
        out["readersKeptWriterGone"] = [
            k
            for k, row in out["paired"].items()
            if row["readers"]["word"]["word"] == "kept"
            and row["writer"]["word"]["word"] == "gone"
        ]
        out["writerReceiptPin"] = lane.pin(cards / "TP176-writer/result.json")
    return out
