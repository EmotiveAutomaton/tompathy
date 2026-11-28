"""Bind the TP80 author summaries to their verified return and original TP61 roster."""

import hashlib
from pathlib import Path

import numpy as np
from rapid_head_check import HEAD, bound, read
from rapid_worry_repeat import PREP, ROSTER, WEEK, vector_return
from word_table_lane import pin

DAY = Path(".local/day-20261128")
RETURN = "088fe4bf748bc79c1ba1ca3572a56d5056636431196047716f7b9ebcbbfa606d"
RAW = "811054569667897fe0a9d662b871e35680a4d99c32e53922051f9e4b0ac92612"


def load(check):
    t = read(DAY / "TP80-spark-transfer.json")
    folder = Path(t["mirror"])
    r = read(bound(folder / "receipt.json", RETURN))
    meta = r["result"]
    if not (
        t["nativeExited"] and t["leaseReacquired"] and t["sourceReceiptPin"] == RETURN
    ):
        raise ValueError("Verified TP80 transfer required")
    if (meta["source"], meta["roster"], meta["tagHead"]) != (PREP, ROSTER, HEAD):
        raise ValueError("Original source, roster or head differs")
    orig, original = vector_return()
    with np.load(
        bound(orig / "author-index.npz", original["files"]["author-index.npz"])
    ) as f:
        who = f["authors"].astype(str)
        counts = {
            name: f[name] for name in ("all", "date0", "date1", "worry0", "worry1")
        }

    def array(name):
        check()
        h = meta["files"][name]
        if t["files"]["export/" + name] != h:
            raise ValueError("Export manifest differs")
        return np.load(bound(folder / "export" / name, h), allow_pickle=False)

    with array("plant.npz") as f:
        constants = f["constants"]
        folds = f["authorFold"]
    expected = [
        hashlib.sha256(("TP80:fold:" + a).encode()).digest()[0] % 2 for a in who
    ]
    if not np.array_equal(folds, expected) or not np.isfinite(constants).all():
        raise ValueError("Planted author roster mismatch")
    halves = (counts["worry0"] > 0) & (counts["worry1"] > 0)
    both = (counts["date0"] > 0) & (counts["date1"] > 0)
    eligible = counts["all"] > 0
    if (sum(halves), sum(both), sum(eligible), sum(counts["all"])) != (
        2527,
        5409,
        5426,
        372842,
    ):
        raise ValueError("Registered cohort mismatch")
    raw = read(bound(Path("engine/validation/readers-tp61-repeat-2026-11.json"), RAW))
    lead = (
        raw["trained"]["medianLinearTag"]["value"]
        - raw["nulls"]["rot"]["medianHeadRepeat"]["median"]
    )
    if lead <= 0:
        raise ValueError("Expected positive original lead")
    with np.load(bound(WEEK / "TP58-candidate-b/payload/models/tags.npz", HEAD)) as f:
        w = f["weights"].astype(float)
    ks = {}
    clusters = {}
    for k in (100, 30, 300):
        summary = {}
        sizes = {}
        for side in (0, 1):
            mask = folds == side
            with (
                array(f"k{k}-held-{side}.npz") as f,
                array(f"k{k}-plant-{side}.npz") as p,
            ):
                for key, original_count in counts.items():
                    if not np.array_equal(
                        f[key + "Count"], np.where(mask, original_count, 0)
                    ):
                        raise ValueError("Held-out half count mismatch")
                if not np.array_equal(p["count"], f["allCount"]):
                    raise ValueError("Planted cohort differs")
                for field in (
                    "worry0",
                    "worry1",
                    "tagSum",
                    "tagSumSquares",
                    "datedGram",
                    "datedCount",
                    "datedSum",
                    *(("date0", "date1") if k == 100 else ()),
                ):
                    value = f[field]
                    if not np.isfinite(value).all():
                        raise ValueError("Nonfinite returned quantity")
                    if field in ("worry0", "worry1"):
                        value = value[halves]
                    elif field in ("date0", "date1"):
                        value = value[both]
                    summary[field] = summary.get(field, 0) + value
                summary["projection"] = (
                    summary.get("projection", 0) + p["projectionSum"][eligible]
                )
                sizes[str(side)] = {
                    f"{arm}{n}": table[n].tolist()
                    for arm, table in (("held", f), ("plant", p))
                    for n in ("trainSizes", "heldSizes", "passes")
                }
        summary["projection"] /= counts["all"][eligible]
        ks[str(k)] = summary
        clusters[str(k)] = sizes
    source = {
        "sparkReceipt": RETURN,
        "originalReceipt": PREP,
        "rawTable": RAW,
        "tagHead": HEAD,
        "roster": ROSTER,
        "pairedAuthors": int(halves.sum()),
        "datedAuthors": int(both.sum()),
        "allAuthors": int(eligible.sum()),
        "openingOccurrences": int(counts["all"].sum()),
        "transferPin": pin(DAY / "TP80-spark-transfer.json"),
    }
    return source, ks, clusters, constants[eligible], w, lead
