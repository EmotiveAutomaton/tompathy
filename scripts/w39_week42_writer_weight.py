"""Exploratory TP62 writer-weighted identification on the original two populations."""

import contextlib

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

PARENT = "b6c174293adc17b770de5cfb4b740f5577fbd93de2597a29d32eee23afc14650"
UNIT = "TP181-TP62-writer-weight"


def writer_mean(hits, targets, owners, expected):
    if not np.array_equal(np.unique(targets), owners):
        raise ValueError("Expected test examples from every candidate")
    if (len(owners), len(hits), int(hits.sum())) != (
        expected["writerCandidates"],
        expected["writerTexts"],
        expected["writerHits"],
    ):
        raise ValueError("Original writer counts differ")
    pos = np.searchsorted(owners, targets)
    return float(np.mean(np.bincount(pos, weights=hits) / np.bincount(pos)))


def compare(scores, people, profile, eligible, mask, expected):
    from rapid_content import scale

    left = mask & eligible[people] & profile
    right = mask & eligible[people] & ~profile
    ids = np.intersect1d(people[left], people[right])
    left &= np.isin(people, ids)
    right &= np.isin(people, ids)
    x = scale(scores[left], scores)
    centers = np.stack([x[left & (people == p)].mean(0) for p in ids])
    y = x[right]
    c, t = np.linalg.norm(centers, axis=1), np.linalg.norm(y, axis=1)
    if not (len(y) and np.all(t > 0) and np.all(c > 0)):
        raise ValueError("Undefined cosine")
    centers /= c[:, None]
    found = np.concatenate(
        [
            ids[np.argmax((a / b[:, None]) @ centers.T, axis=1)]
            for a, b in zip(np.array_split(y, 16), np.array_split(t, 16), strict=True)
        ]
    )
    return writer_mean(found == people[right], people[right], ids, expected)


def measure(week, check):
    from rapid_content import design
    from rapid_nulls import heads
    from tompathy_engine.eval.readers.affect_data import ed_situations
    from w39_week42_chat_audits import controls
    from w39_week42_content_audit import PARENT as first_pin

    base = week / "cards/TP181-TP62"
    require_pin(base / "result.json", PARENT)
    previous = lane.read(base / "result.json")
    original = week.parents[1] / "engine/validation/readers-tp62-content-2026-11.json"
    require_pin(original, first_pin)
    with contextlib.chdir(week.parents[1]):
        v, weights, _, people, _, profile, eligible, keep, meta = design()
    if meta != lane.read(original)["design"]:
        raise ValueError("Original design differs")
    frame, intake = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    plain, reader = controls(week, frame)
    pins = {"parent": first_pin, "G55": reader, "source": intake["intakePin"]}
    if pins != previous["pins"]:
        raise ValueError("Audit controls differ")
    sets = {"all": np.ones(len(keep), bool), "withoutAssignedStem": keep}
    values = {}
    arms = [("plain", 0), ("trained", 0)] + [("rot", i) for i in range(200)]
    dest = week / "cards" / UNIT
    for num, (kind, i) in enumerate(arms):
        check()
        label = f"{kind}-{i:03d}"
        old = base / (label + ".json")
        rec = lane.read(old)
        if rec["pins"] != pins or rec["arm"] != label:
            raise ValueError("Original orientation differs")
        key = {"arm": label, "pin": lane.pin(old), "source": PARENT}
        side = dest / (label + ".json")
        if not side.exists():
            x = plain
            if kind != "plain":
                matrix = (
                    weights if kind == "trained" else heads(weights, "TP62", kind, i)
                )
                x = np.column_stack((v @ matrix.T, plain))
            data = {
                pop: compare(x, people, profile, eligible, mask, rec["cells"][pop])
                for pop, mask in sets.items()
            }
            lane.write(side, {"binding": key, "data": data})
        item = lane.read(side)
        if item["binding"] != key:
            raise ValueError("Writer-weight checkpoint differs")
        values[kind, i] = item["data"]
        lane.write(
            dest / "progress.json",
            {"completed": num + 1, "total": len(arms), "at": lane.now()},
        )
    tables = {}
    for pop in sets:
        reference = previous["tables"][pop]
        rot = [values["rot", i][pop] for i in range(200)]
        low, med, high = np.quantile(rot, [0.025, 0.5, 0.975]).tolist()
        trained = values["trained", 0][pop]
        tables[pop] = {
            "writers": reference["trained"]["writerCandidates"],
            "texts": reference["trained"]["writerTexts"],
            "textWeighted": reference["trained"]["writerAccuracy"],
            "plain": values["plain", 0][pop],
            "trained": trained,
            "low": low,
            "median": med,
            "high": high,
            "gap": trained - med,
        }
    return {"parentPin": PARENT, "sets": len(arms), "tables": tables}
