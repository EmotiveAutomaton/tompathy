"""TP90: dated author-half channel repeat under the registered CU linear-head controls."""

from pathlib import Path

import numpy as np
from rapid_content import CHANNEL, PRIDE
from rapid_head_check import HEAD, bound, read
from rapid_nulls import heads
from rapid_worry_repeat import (
    PREP,
    ROSTER,
    WEEK,
    distribution,
    moments,
    repeats,
    vector_return,
)
from tompathy_engine.eval.readers.tp30 import CHANNELS
from word_table_lane import write

PARITY = "46a53c5cc6b421febcb5888063e3325e2bcd662ae10fd390b4d7c9f058f57a75"


def inputs():
    old = read(
        bound(Path("engine/validation/readers-tp62-content-2026-11.json"), PARITY)
    )["design"]
    if old["headPins"] != [HEAD, CHANNEL, PRIDE] or old["maxTenProbabilityGap"] > 1e-5:
        raise ValueError("The saved ten-head identity check differs")
    root, receipt = vector_return()
    files = receipt["files"]
    with np.load(bound(root / "author-index.npz", files["author-index.npz"])) as f:
        mask = (f["date0"] > 0) & (f["date1"] > 0)
    if int(mask.sum()) != 5409:
        raise ValueError("Unexpected paired-date roster")
    data = []
    for side in ("date0", "date1"):
        name = "mean-" + side + ".npz"
        with np.load(bound(root / name, files[name]), allow_pickle=False) as f:
            data.append(f["x"][mask].astype(float))
    folder = WEEK / "TP58-candidate-b/payload/models"
    with (
        np.load(bound(folder / "channels.npz", CHANNEL)) as c,
        np.load(bound(folder / "pride.npz", PRIDE)) as p,
    ):
        if not np.array_equal(c["active"], np.arange(9)):
            raise ValueError("The original nine active channel heads differ")
        w = np.vstack((c["parameters"][:-1].T, p["theta"].reshape(-1)[:-1]))
    if (
        w.shape != (10, 384)
        or any(x.shape != (5409, 384) or not np.isfinite(x).all() for x in data)
        or not np.isfinite(w).all()
    ):
        raise ValueError("Different or nonfinite author profile matrix")
    names = ["SADNESS" if n == "PANIC/GRIEF" else n for n in [*CHANNELS, "PRIDE"]]
    src = {
        "authorVectorReceipt": PREP,
        "roster": ROSTER,
        "tenHeadCheck": PARITY,
        "channelHead": CHANNEL,
        "prideHead": PRIDE,
        "authors": len(data[0]),
        "files": {
            n: files[n]
            for n in ("author-index.npz", "mean-date0.npz", "mean-date1.npz")
        },
    }
    return src, *data, w, names


def first(out, check, left, right, w, sets, draws):
    g = moments(left, right)
    trained = repeats(g, w)
    a, b = left @ w.T, right @ w.T
    rng = np.random.default_rng(23)
    sample = []
    for i in range(draws):
        if i % 25 == 0:
            check()
        idx = rng.integers(len(a), size=len(a))
        x, y = a[idx], b[idx]
        x, y = x - x.mean(0), y - y.mean(0)
        sample.append(np.sum(x * y, 0) / np.sqrt(np.sum(x * x, 0) * np.sum(y * y, 0)))
    bank = {}
    for kind in ("rot", "iso"):
        rows = []
        for j in range(sets):
            check()
            rows.append(repeats(g, heads(w, "TP90", kind, j)))
            if (j + 1) % 25 == 0 or j + 1 == sets:
                start = (j // 25) * 25
                with (out / f"a-{kind}-{start:04d}.npz").open("xb") as f:
                    np.savez_compressed(f, rows=rows[start:])
        bank[kind] = np.asarray(rows)
    return trained, np.asarray(sample), bank


def summarize(point, boot, null, names, band):
    p = np.r_[point, np.median(point)]
    sample = np.column_stack((boot, np.median(boot, axis=1)))

    def augmented(v):
        return np.column_stack((v, np.median(v, axis=1)))

    refs = {k: augmented(v) for k, v in null.items()}
    if not all(np.isfinite(v).all() for v in (p, sample, *refs.values())):
        raise ValueError("A registered channel has undefined repeat")
    result = {}
    for j, label in enumerate([*names, "median"]):
        val = float(p[j])
        result[label] = {
            "r": val,
            "writerInterval": np.quantile(sample[:, j], [0.025, 0.975]).tolist(),
            **{k: band(v[:, j], val) for k, v in refs.items()},
        }
    return {
        "readings": result,
        "verdict": result["median"]["rot"]["position"],
        "setsPerFamily": len(refs["rot"]),
        "writerDraws": len(boot),
    }


def run(out, check):
    from day_channel_repeat_check import describe, rebuild

    src, left, right, w, names = inputs()
    write(out / "input.json", src)
    results = []
    for key, fn in (("a", first), ("b", rebuild)):
        check()
        values = fn(out, check, left, right, w, 1000, 2000)
        result = (
            summarize(*values, names, distribution)
            if key == "a"
            else describe(*values, names)
        )
        write(out / f"build-{key}.json", result)
        results.append(result)
    return src, results
