"""Stage the exact TP86 whole-report and sentence panels without fitting or inference."""

import csv
from pathlib import Path

import numpy as np
import pandas as pd
from day_transfer_rows import row_reader
from rapid_channel_words import DATA, OUTPUTS
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_event_features import Q28
from rapid_head_check import bound, pin, read
from rapid_inputs import key
from rapid_outside import GENERATION
from rapid_responsibility import ratings
from rapid_standing_return import REG
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.person_halves import hashed
from tompathy_engine.eval.readers.tp39 import q6_features
from tompathy_engine.packs.trigger import FEATURES
from week_pride_inputs import FROZEN, SOURCE
from week_word_profiles import INPUT, RECEIPT
from word_table_lane import write


def census(word, text_lengths, writer, reader, human, target):
    return {
        "reports": len(word),
        "targetReports": int((word == target).sum()),
        "writers": len(np.unique(writer)),
        "readerRatings": int(np.isfinite(reader).sum()),
        "writerRatings": int(np.isfinite(human).sum()),
        "sentencePanel": int((text_lengths > 0).sum()),
        "twoPlus": int((text_lengths >= 2).sum()),
        "targetTwoPlus": int(((word == target) & (text_lengths >= 2)).sum()),
    }


def source_ratings(name, original, check):
    if name == "ed":
        frame, info = ed_situations(DATA / "empathetic-dialogues")
        if info != original["sources"]["ed"]:
            raise ValueError("Chat intake differs")
        base = Path(".local/word-table")
        audit = read(base / "Q6-transfer-a.json")
        archive = base / ("transfer-Q6-" + audit["archivePin"] + ".tgz")
        with row_reader(archive, audit["archivePin"], "B/row-") as take:
            values, source_pin = q6_features(frame, base, check, read_row=take)
        return (
            frame.id.to_numpy(str),
            frame.writer.to_numpy(str),
            frame.label.to_numpy(str),
            values[:, FEATURES.index("suddenness")],
            np.full(len(frame), np.nan),
            source_pin,
        )
    generation = original["sources"]["envent"]["files"]["generation"]
    f = pd.read_csv(
        bound(GENERATION, generation),
        sep="\t",
        quoting=csv.QUOTE_NONE,
        dtype=str,
        keep_default_na=False,
        usecols=["text_id", "emotion", "prolific_id", "suddenness"],
    )
    ids = f.text_id.to_numpy(str)
    hu = pd.to_numeric(
        f.suddenness.replace({"": np.nan, "NA": np.nan}), errors="raise"
    ).to_numpy(float)
    transfer = read(ROOT / "Q28-transfer.json")
    if (
        not transfer["nativeExited"]
        or not transfer["ownedFlockReleased"]
        or transfer["sourceReceiptPin"] != Q28
    ):
        raise ValueError("Missing original Q28 release")
    folder = Path(transfer["mirror"])
    rec = read(bound(folder / "receipt.json", Q28))
    bound(folder / "B/protocol.json", rec["result"]["protocolPin"])
    with row_reader(ROOT / transfer["file"], transfer["sha256"], "B/from-") as take:
        values, _ = ratings(
            folder,
            "B",
            [key(name, k) for k in ids],
            len(ids),
            read(bound(ROOT / "registration.json", REG)),
            check,
            rec["artifacts"],
            field="suddenness",
            read_row=take,
        )
    if np.isfinite(values).sum() != rec["result"]["valid"]:
        raise ValueError("Reader B count differs from its original receipt")
    return ids, f.prolific_id.to_numpy(str), f.emotion.to_numpy(str), values, hu, Q28


def stage(out, check):
    original = read(bound(FROZEN / "receipt.json", SOURCE))
    saved = read(bound(INPUT / "receipt.json", RECEIPT))
    if saved["columns"][:10] != list(OUTPUTS):
        raise ValueError("Ten channel columns changed")
    folder = ROOT / "TP65-inputs-a"
    sentence_pin = confirmed(folder)
    file_pin = read(folder / "receipt.json")["result"]["files"]["aligned.npz"]
    panels = {}
    first, second = {}, {}
    with np.load(
        bound(folder / "aligned.npz", file_pin), allow_pickle=False
    ) as sentences:
        source, native, labels, who, counts, parent, order = (
            sentences[k]
            for k in (
                "source",
                "original",
                "word",
                "writer",
                "counts",
                "parents",
                "ordinal",
            )
        )
        seeking = sentences["forecasts"][:, OUTPUTS.index("SEEKING")]
        for name, expected, target, positive in (
            ("ed", 24850, "surprised", 1279),
            ("envent", 6600, "surprise", 550),
        ):
            check()
            ids, writers, words, reader, human, rating_pin = source_ratings(
                name, original, check
            )
            frame = pd.Index(ids)
            meta = saved["sources"][name]
            with np.load(
                bound(INPUT / (name + ".npz"), meta["filePin"]), allow_pickle=False
            ) as f:
                keys = f["ids"].astype(str)
                y = f["truth"].astype(bool)
                word = f["words"].astype(str)[y.argmax(1)]
                scores = f["scores"][:, :10].astype(float)
            ix = frame.get_indexer(keys)
            if (
                not frame.is_unique
                or len(keys) != expected
                or len(set(ix)) != expected
                or min(ix) < 0
                or not (y.sum(1) == 1).all()
                or not np.array_equal(word, words[ix])
                or not np.isfinite(scores).all()
                or (word == target).sum() != positive
            ):
                raise ValueError("Saved report order, labels or forecasts differ")
            writer, reader, human = writers[ix], reader[ix], human[ix]
            for values in (reader, human):
                if not (np.isnan(values) | np.isin(values, np.arange(1, 6))).all():
                    raise ValueError("Suddenness outside the original scale")
            take = np.flatnonzero(source == name)
            ix = pd.Index(keys).get_indexer(native[take])
            if (
                min(ix) < 0
                or len(set(ix)) != len(ix)
                or not np.array_equal(word[ix], labels[take])
                or not np.array_equal(writer[ix], who[take])
            ):
                raise ValueError(
                    "Sentence reports do not join to the original writer and feeling"
                )
            text_lengths = np.zeros(expected, dtype=int)
            text_lengths[ix] = counts[take]
            lookup = np.full(len(source), -1, dtype=int)
            lookup[take] = ix
            keep = np.flatnonzero(source[parent] == name)
            sort = keep[np.lexsort((order[keep], lookup[parent[keep]]))]
            report = lookup[parent[sort]]
            if not np.array_equal(report, np.repeat(np.arange(expected), text_lengths)):
                raise ValueError("Misaligned sentence scores")
            offsets = np.r_[0, text_lengths.cumsum()[:-1]]
            if not np.array_equal(
                order[sort], np.arange(len(report)) - offsets[report]
            ):
                raise ValueError("Misaligned sentence ordinals")
            people, person = np.unique(writer, return_inverse=True)
            rank = sorted(
                range(len(people)),
                key=lambda i: hashed("TP86:fold:23:" + name + ":", people[i]),
            )
            folds = np.empty(len(people), dtype=int)
            folds[rank] = np.arange(len(people)) % 5
            p = out / (name + "-raw.npz")
            with p.open("xb") as dest:
                np.savez_compressed(
                    dest,
                    word=word,
                    score=scores,
                    writer=person,
                    fold=folds[person],
                    reader=reader,
                    human=human,
                    length=text_lengths,
                    seeking=seeking[sort],
                    channel=np.asarray(OUTPUTS),
                )
            panels[name] = {
                "pin": pin(p),
                "rating": rating_pin,
                "forecastPin": meta["filePin"],
            }
            first[name] = census(word, text_lengths, person, reader, human, target)
            with np.load(p, allow_pickle=False) as f:
                second[name] = census(
                    f["word"], f["length"], f["writer"], f["reader"], f["human"], target
                )
                if not all(
                    np.unique(f["fold"][f["writer"] == k]).size == 1
                    for k in range(len(people))
                ):
                    raise ValueError("Writer overlap between folds")
            if not np.isfinite(seeking[sort]).all():
                raise ValueError("Nonfinite source sentence score")
    source = {
        "forecastReceipt": RECEIPT,
        "sentenceReceipt": sentence_pin,
        "panels": panels,
        "panelType": "source intake only",
    }
    write(out / "input.json", source)
    write(out / "build-a.json", first)
    write(out / "build-b.json", second)
    return source, [first, second]
