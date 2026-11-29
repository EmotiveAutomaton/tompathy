"""Bind reader B's ordinal need marks to the original TP83 vectors by report identity."""

import gzip
import hashlib
import json

import numpy as np
from day_cpu import DAY, differences
from day_g16_coverage import INPUT, Q35
from day_gpu import MANIFEST
from day_keys_inputs import TP83
from day_land_ceilings import verified
from day_need import NEEDS
from day_need_bw import PRIOR
from rapid_head_check import HEAD, bound
from rapid_inputs import key
from tompathy_engine.eval.readers.tp39 import saved
from week_pride_inputs import FROZEN, SOURCE
from word_table_lane import read, write


def positions(original, registered):
    by_key = {k: i for i, k in enumerate(registered)}
    if (
        len(by_key) != len(registered)
        or len(set(original)) != len(original)
        or set(original) != set(by_key)
    ):
        raise ValueError("TP88 vector and need roster membership differs")
    return np.asarray([by_key[k] for k in original], dtype=np.intp)


def inputs(check, *, both_fields=False):
    bw_pin, bw, agreement = verified("TP88-bw")
    scope = agreement["combined"]["need"]["tier"]
    if scope not in ("usable", "descriptive", "unused", "unavailable"):
        raise ValueError("Unrecognized full B/W need verdict")
    source = {
        "agreementReceipt": bw_pin,
        "DX": scope,
        "BReceipt": Q35,
        "inputPin": INPUT,
    }
    if both_fields:
        source["changeDX"] = agreement["combined"]["change"]["tier"]
    if scope in ("unused", "unavailable"):
        return source, {}
    previous, marks, _ = verified("TP88-agreement-confirm")
    vector_pin, record, _ = verified("TP83")
    prior = marks["source"]
    if (
        previous != PRIOR
        or vector_pin != TP83
        or bw["source"]["originalBCReceipt"] != previous
        or bw["source"]["BReceipt"] != Q35
        or bw["source"]["orderedInputPin"] != INPUT
        or prior["jobs"]["Q35"] != Q35
        or prior["arms"]["B"]["inputPin"] != INPUT
        or prior["needLabels"] != list(NEEDS)
        or record["source"]["sourcePins"]["original"] != SOURCE
        or record["source"]["sourcePins"]["tagWeights"] != HEAD
    ):
        raise ValueError("Different TP88 roster, original vector source or reader")
    root = DAY.parent / "rapid-20261127/inputs"
    manifest = read(bound(root / "inputs.json", MANIFEST))
    original = read(bound(FROZEN / "receipt.json", SOURCE))
    order = []
    panels = {}
    meta = {}
    with np.load(
        bound(DAY / "TP88-agreement-confirm-a/need-marks.npz", prior["panelPin"]),
        allow_pickle=False,
    ) as marks_file:
        offset = 0
        for panel, total in (("ed", 24850), ("envent", 6600)):
            check()
            name = panel + ".jsonl.gz"
            with gzip.open(
                bound(root / name, manifest["files"][name]), "rt", encoding="utf8"
            ) as stream:
                keys = [json.loads(line)["id"] for line in stream]
            order.extend(keys)
            forecast = saved(FROZEN, panel + "-profile-forecasts.npz", original)
            with np.load(forecast, allow_pickle=False) as f:
                ix = positions([key(panel, k) for k in f["ids"].astype(str)], keys)
            panel_pin = record["source"]["panels"][panel]["pin"]
            with np.load(
                bound(DAY / "TP83-a" / (panel + "-raw.npz"), panel_pin),
                allow_pickle=False,
            ) as f:
                x, tag, words, who = (
                    f[k] for k in ("x", "tagWeights", "word", "writer")
                )
            marks = marks_file[panel + "B"][ix]
            values = marks[:, 0]
            if (
                x.shape != (total, 384)
                or tag.shape != (19, 384)
                or not (np.isfinite(x).all() and np.isfinite(tag).all())
                or not marks_file[panel + "BSelected"].all()
                or not np.array_equal(words, marks_file[panel + "Word"][ix])
                or not np.array_equal(who + offset, marks_file[panel + "Writer"][ix])
                or not np.isin(values, range(-1, len(NEEDS))).all()
            ):
                raise ValueError(
                    "TP88 words, authors, dimensions or original mark codes differ"
                )
            offset += int(who.max()) + 1
            panels[panel] = (
                x.astype(float),
                tag,
                np.unique(words, return_inverse=True)[1],
                marks if both_fields else values,
            )
            meta[panel] = {
                "rows": total,
                "valid": int((values >= 0).sum()),
                "alignedVectorPin": panel_pin,
            }
    if hashlib.sha256("\n".join(order).encode()).hexdigest() != INPUT:
        raise ValueError("Different ordered Q35 roster")
    source.update(
        panels=meta,
        markPanel=prior["panelPin"],
        vectorReceipt=vector_pin,
        tagHead=HEAD,
        rotatedSets=1000,
        eligibilityPerSource=200,
    )
    return source, panels


def run(out, check, recovery=None):
    from day_need_discrimination import measure
    from day_need_discrimination_check import measure as independent

    source, panels = inputs(check)
    restored = {}
    if recovery is not None:
        from day_need_rotation_resume import load_prefix

        restored = load_prefix(DAY, recovery, source, check)
        source["carriedRows"] = {panel: len(rows) for panel, rows in restored.items()}
        source["originalRegistration"] = recovery["originalPlan"]
    write(out / "input.json", source)
    results = []
    for version, compute in (("a", measure), ("b", independent)):
        result = {"DX": source["DX"], "panels": {}}
        for panel, args in panels.items():

            def save(index, rows, panel=panel, version=version):
                name = f"{panel}-{index + 1:04d}.json"
                values = {k: v.tolist() for k, v in rows.items()}
                write(out / (version + "-" + name), values)
                if version == "b":
                    disputed = differences(read(out / ("a-" + name)), values)
                    if disputed:
                        write(
                            out / "orientation-disagreement.json",
                            {"orientation": name, "fields": disputed},
                        )
                        raise ValueError(f"TP88 orientation disagreement: {name}")
                if index == -1 or index % 20 == 0:
                    write(
                        out / "progress.json",
                        {
                            "build": version,
                            "source": panel,
                            "rotation": index,
                            "total": 1000,
                        },
                    )

            options = (
                {"restored": restored[panel].get} if restored and version == "a" else {}
            )
            result["panels"][panel] = compute(*args, check, save, **options)
        write(out / f"build-{version}.json", result)
        results.append(result)
    return source, results
