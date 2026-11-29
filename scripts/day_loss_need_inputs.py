"""Prepare TP84 assigned-loss panels from verified original rows and frozen heads."""

import csv
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from day_land_ceilings import verified
from rapid_head_check import bound
from rapid_outside import GENERATION
from rapid_short_order import WORDS
from tompathy_engine.eval.readers import tp35
from tompathy_engine.eval.readers.tp39 import saved
from week_pride_inputs import FROZEN, SOURCE
from word_table_lane import read


def panels(check, *, full_roster=False):
    root = Path(".local/day-20261128")
    prep, keys, _ = verified("TP82-tag-inputs-resume")
    align, old, _ = verified("TP83")
    if keys["source"]["rosterReceipt"] != align:
        raise ValueError("Different TP83 roster")
    original = read(bound(FROZEN / "receipt.json", SOURCE))
    source = {"keysReceipt": prep, "alignedReceipt": align, "panels": {}}
    data = {}
    for panel, total in (("ed", 3153), ("envent", 550)):
        check()
        info = keys["source"]["panels"][panel]
        with np.load(
            bound(
                root / "TP82-tag-inputs-resume-a" / (panel + "-keys.npz"),
                info["inputPin"],
            ),
            allow_pickle=False,
        ) as f:
            features = {
                k: f[k]
                for k in (
                    "word",
                    "writer",
                    "x",
                    "tagHeads",
                    "channelHeads",
                    "channelOutputs",
                )
            }
        with np.load(
            bound(
                root / "TP83-a" / (panel + "-raw.npz"),
                old["source"]["panels"][panel]["pin"],
            ),
            allow_pickle=False,
        ) as f:
            labels = f["word"]
            if not np.array_equal(
                f["writer"], features["writer"]
            ) or not np.array_equal(
                np.unique(labels, return_inverse=True)[1], features["word"]
            ):
                raise ValueError("Word or author alignment changed")
        take = np.isin(labels, WORDS[panel])
        if take.sum() != total:
            raise ValueError("Assigned loss roster differs from registration")
        if full_roster:
            take = np.ones(len(labels), dtype=bool)
        _, who = np.unique(features["writer"][take], return_inverse=True)
        wordnames, word = np.unique(labels[take], return_inverse=True)
        dim = info["channels"].index("SADNESS")
        seed = int.from_bytes(
            hashlib.sha256(("TP84:resamples:" + panel).encode()).digest()[:8], "big"
        )
        n = int(who.max()) + 1
        d = {
            "x": features["x"][take],
            "who": who,
            "word": word,
            "tags": features["tagHeads"],
            "sad": features["channelHeads"][dim],
            "plain": features["channelOutputs"][take, dim],
            "draws": None
            if full_roster
            else np.random.default_rng(seed).integers(0, n, (2000, n)),
        }
        meta = {
            "keys": info["inputPin"],
            "words": wordnames.tolist(),
            "counts": np.bincount(word).tolist(),
            "reports": int(take.sum()),
            "writers": n,
        }
        if panel == "envent":
            with np.load(
                saved(FROZEN, "envent-profile-forecasts.npz", original),
                allow_pickle=False,
            ) as f:
                ids = f["ids"].astype(str)
            path = bound(GENERATION, tp35.SOURCE)
            with path.open(encoding="utf8", newline="") as stream:
                header = next(csv.reader(stream, delimiter="\t"))
            meta["generationPin"] = tp35.SOURCE
            meta["intensityPresent"] = "intensity" in header
            if meta["intensityPresent"]:
                frame = (
                    pd.read_csv(
                        path,
                        sep="\t",
                        quoting=csv.QUOTE_NONE,
                        dtype=str,
                        keep_default_na=False,
                        usecols=["text_id", "emotion", "prolific_id", "intensity"],
                    )
                    .set_index("text_id", verify_integrity=True)
                    .loc[ids]
                )
                if not np.array_equal(
                    frame.emotion.to_numpy(), labels
                ) or not np.array_equal(
                    np.unique(frame.prolific_id, return_inverse=True)[1],
                    features["writer"],
                ):
                    raise ValueError("Event self-ratings differ in roster order")
                intensity = pd.to_numeric(
                    frame.intensity.replace({"": np.nan, "NA": np.nan}), errors="raise"
                ).to_numpy(float)[take]
                if (
                    not np.isin(
                        intensity[np.isfinite(intensity)], [1, 2, 3, 4, 5]
                    ).all()
                    or np.isinf(intensity).any()
                ):
                    raise ValueError("Unexpected event intensity scale")
                d["intensity"] = intensity
                meta["intensityValid"] = int(np.isfinite(intensity).sum())
        data[panel] = d
        source["panels"][panel] = meta
    return source, data
