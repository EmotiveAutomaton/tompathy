"""Bind TP82's chat and event tag-cell panels to the saved forecasts and original heads."""

from pathlib import Path

import numpy as np
from rapid_content import PRIDE, Q21
from rapid_head_check import HEAD, bound, pin, read
from rapid_worry_repeat import WEEK
from scipy.special import expit
from tompathy_engine.eval.readers.tp30 import CHANNELS
from tompathy_engine.eval.readers.tp39 import saved
from week_pride_inputs import FROZEN, SOURCE
from word_table_lane import write

TP83 = "897803ce804808966b576fab7263f4537f9755a33e1a19e32fb970738589e0d1"


def source_panel(name, check):
    from rapid_cpu_dispatch import confirmed

    folder = Path(".local/day-20261128/TP83-a")
    if confirmed(folder) != TP83:
        raise ValueError("Original aligned author panel changed")
    source = read(folder / "receipt.json")["source"]
    fpin = source["panels"][name]["pin"]
    with np.load(bound(folder / (name + "-raw.npz"), fpin), allow_pickle=False) as f:
        x, word, writer, draws = (f[k] for k in ("x", "word", "writer", "draws"))
    original = read(bound(FROZEN / "receipt.json", SOURCE))
    stem = "go_only" if name == "envent" else "go_plus_envent"
    model = saved(FROZEN, stem + "-profile-head.npz", original)
    with np.load(model) as h:
        active = h["active"].astype(int)
        w = h["parameters"][:-1].T
        b = h["parameters"][-1]
        constants = h["constants"]
    base = WEEK / "TP58-candidate-b/payload/models"
    with np.load(bound(base / "tags.npz", HEAD)) as f:
        tags = f["weights"].astype(float)
    with np.load(bound(base / "pride.npz", PRIDE)) as f:
        pride = f["theta"].ravel()
    expected = [key for key in CHANNELS if name == "ed" or key != "SHAME"]
    if [CHANNELS[i] for i in active] != expected or x.shape != (len(writer), 384):
        raise ValueError("Channel support or vector dimensions differ")
    transfer = read(WEEK / "Q21-transfer.json")
    src = Path(transfer["mirror"])
    if not transfer["nativeExited"] or not transfer["priorFlockReleased"]:
        raise ValueError("Q21 release missing")
    r = read(bound(src / "receipt.json", Q21))
    score = name + "-ten.npz"
    with np.load(bound(src / score, r["outputs"][score])) as f:
        ten = f["ten"]
    check()
    new = np.tile(constants, (len(x), 1))
    new[:, active] = expit(x.astype(float) @ w.T + b)
    pred = np.column_stack([new, expit(x.astype(float) @ pride[:-1] + pride[-1])])
    gap = float(np.max(np.abs(pred - ten)))
    if ten.shape != (len(x), 10) or not np.isfinite(gap) or gap > 1e-5:
        raise ValueError("Saved channel probabilities did not reproduce")
    if (
        len(np.unique(writer)) != {"ed": 810, "envent": 2379}[name]
        or len(writer) != {"ed": 24850, "envent": 6600}[name]
    ):
        raise ValueError("Unexpected TP82 panel")
    channel = np.vstack((w, pride[:-1]))
    names = ["SADNESS" if v == "PANIC/GRIEF" else v for v in [*expected, "PRIDE"]]
    rec = {
        "alignedPanel": fpin,
        "trainedTagHead": HEAD,
        "prideHead": PRIDE,
        "channelHead": pin(model),
        "channelView": stem,
        "scoreFile": r["outputs"][score],
        "rows": len(x),
        "writers": int(np.unique(writer).size),
        "words": int(np.unique(word).size),
        "channels": names,
        "excluded": ["SHAME"] if name == "envent" else [],
    }
    return (
        rec,
        {
            "x": x,
            "writer": writer,
            "word": np.unique(word, return_inverse=True)[1],
            "draws": draws,
            "tagHeads": tags,
            "channelHeads": channel,
            "channelOutputs": ten[:, [*active, 9]],
        },
        gap,
    )


def prepare(out, check):
    s = {
        "rosterReceipt": TP83,
        "originalModels": SOURCE,
        "tenScoreReceipt": Q21,
        "panels": {},
    }
    a = {}
    b = {}
    for panel in ("ed", "envent"):
        check()
        src, arrays, gap = source_panel(panel, check)
        dest = out / (panel + "-keys.npz")
        with dest.open("xb") as f:
            np.savez_compressed(f, **arrays)
        s["panels"][panel] = {**src, "inputPin": pin(dest), "maxProbabilityGap": gap}
        a[panel] = {
            "writers": len(set(arrays["writer"])),
            "rows": len(arrays["writer"]),
        }
        b[panel] = {
            "writers": int(np.count_nonzero(np.bincount(arrays["writer"]))),
            "rows": int(np.bincount(arrays["word"]).sum()),
        }
    for k, table in (("a", a), ("b", b)):
        write(out / f"build-{k}.json", table)
    write(out / "input.json", s)
    return s, [a, b]
