"""Source bindings for the December 12 cards. Only allowlisted fields enter a fit."""

import hashlib
import sqlite3
from collections import Counter

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES, RATINGS


def isear_rows(meta):
    """Project the opaque keys, assigned feeling and four registered answers."""
    columns = ", ".join(f"json_extract(value,'$[{i}]')" for i in (0, 1, 4, 5, 6, 7, 8))
    with sqlite3.connect(":memory:") as db:
        return db.execute(f"SELECT {columns} FROM json_each(?) ORDER BY key", (meta.read_text("utf8"),)).fetchall()


def isear(week, check):
    root = week.parent / "person-teacher/cb"
    info = lane.read(root / "inputs.json")["isear"]
    meta = root / "isear-meta.json"
    require_pin(meta, info["metadata"])
    rows = isear_rows(meta)
    ids, people, feeling, pleasant, expected, intensity, cause = zip(*rows, strict=True)
    if len(set(ids)) != 7666 or len(set(zip(people, feeling))) != 7666:
        raise ValueError("ISEAR person-event census differs")
    counts = Counter(people)
    code_counts = {k: dict(Counter(values)) for k, values in
                   (("PLEA", pleasant), ("EXPC", expected), ("INTS", intensity), ("CAUS", cause))}
    numeric = [int(x) for x in cause if str(x) in {"1", "2", "3", "4"}]
    shares = {"self": numeric.count(1) / len(numeric),
              "another": sum(i in (2, 3) for i in numeric) / len(numeric)}
    frozen = root / "frozen-b"
    pins = {}
    for idx in range(0, len(ids), 128):
        check()
        path = frozen / "isear" / f"{idx:07d}.npz"
        with np.load(path, allow_pickle=False) as vals:
            scores = vals["values"]
            if (list(ids[idx:idx + 128]) != vals["ids"].tolist() or scores.shape != (len(vals["ids"]), 28)
                    or not np.isfinite(scores).all()):
                raise ValueError("Original ISEAR frozen rows differ")
        pins[path.name] = lane.pin(path)
    fields = lane.read(week / "week42/intake/isear-columns.json")
    n = len(set(people))
    nf = len(set(feeling))
    return {"writers": n, "reports": len(rows), "feelings": dict(Counter(feeling)),
            "reportsPerWriter": dict(Counter(counts.values())), "missingReports": n * nf - len(rows),
            "codes": code_counts, "causeShares": shares, "causeDenominator": len(numeric),
            "causeCoding": "Codes 2 and 3 name a close person or another person; code 1 is the respondent.",
            "originalAdditionalAnswerFields": fields["additionalAnswers"], "sourceSchemaPin": lane.pin(week / "week42/intake/isear-columns.json"),
            "sourcePin": info["metadata"], "frozenBatchPins": pins,
            "saved": "19 tags (17 need tags) and nine historical channels on every row. The ten-channel and rotation inputs require an independent binding.",
            "calibration": {"PF_NW": n, "PF_NF": nf, "PF_DROP": 1 - len(rows) / (n * nf), "PF_M": 5,
                            "PF_STEPS": "3,3,4,2,2", "PF_IND": float(np.mean(list(shares.values())))}}


def event_readers(week, check):
    import csv

    import pandas as pd

    corpus = week.parent / "readers/data/crowd-enVent2023/corpus"
    raw = corpus / "crowd-enVent_validation.tsv"
    generation = corpus / "crowd-enVent_generation.tsv"
    cols = ["text_id", "prolific_id"]
    opt = {"sep": "\t", "quoting": csv.QUOTE_NONE, "dtype": str, "keep_default_na": False}
    readers = pd.read_csv(raw, usecols=cols + RATINGS, **opt)
    writers = pd.read_csv(generation, usecols=cols, **opt).set_index("text_id")["prolific_id"]
    if (not writers.index.is_unique or len(readers) != 6000 or readers.duplicated(cols).any()
            or not readers.groupby("text_id").size().eq(5).all() or len(readers.prolific_id.unique()) != 1217
            or readers.prolific_id.eq(readers.text_id.map(writers)).any()):
        raise ValueError("The five independent readers per event could not be bound")
    def split_rank(row):
        return hashlib.sha256(("TP176:split:" + row.text_id + ":" + row.prolific_id).encode()).hexdigest()
    readers["rank"] = [split_rank(row) for row in readers[cols].itertuples()]
    readers = readers.sort_values(["text_id", "rank"])
    halves = readers.groupby("text_id").cumcount() < 2
    ratings = readers[RATINGS].apply(pd.to_numeric, errors="coerce")
    left, right = [ratings.loc[mask].groupby(readers.text_id).mean() for mask in (halves, ~halves)]
    people = writers.loc[left.index].value_counts()
    src = week / "copies/events.npz"
    require_pin(src, lane.read(src.with_suffix(".json"))["pin"])
    with np.load(src, allow_pickle=False) as saved:
        wanted = {lane.string_pin("R37:23:envent:" + key) for key in left.index}
        ix = np.isin(saved["id"], list(wanted))
        if ix.sum() != 1200:
            raise ValueError("Validation events differ from the paired reader-model panels")
        pleasant = FEATURES.index("pleasantness")
        unpleasant = FEATURES.index("unpleasantness")
        values = [saved[role][ix, pleasant] - saved[role][ix, unpleasant] for role in ("B", "W")]
    good = np.isfinite(values).all(axis=0)
    check()
    return {"ratings": len(readers), "events": len(left), "writers": len(people),
            "eventsPerWriter": dict(Counter(map(int, people))), "humanReaders": readers.prolific_id.nunique(),
            "humanSplit": "First two versus remaining three by event-specific hash of the reader key.",
            "humanAgreement": {k: {"pearson": float(left[k].corr(right[k])),
                                   "pairedEvents": int((left[k].notna() & right[k].notna()).sum())} for k in RATINGS},
            "modelAgreement": {"pairedEvents": int(good.sum()), "pearson": float(np.corrcoef(np.asarray(values)[:, good])[0, 1])},
            "sourcePins": {p.name: lane.pin(p) for p in (raw, generation, src)}}


def tag_names(week):
    from tompathy_engine.packs.trigger import TAGS
    from w39_source import WAVES

    done = week / "jobs/Q37" / WAVES / "done.json"
    source = lane.read(done)
    if len(TAGS) != 19 or "belonging" not in TAGS:
        raise ValueError("Unknown original tag basis")
    missing = [key for key in ("belonging", "compassion") if key not in TAGS]
    if not missing:
        raise ValueError("Both tags exist: bind the concern thirds before continuing")
    return {"tagNames": list(TAGS), "absent": missing, "disposition": "closed at binding",
            "readerPin": lane.pin(done), "source": WAVES, "rows": source.get("rows"),
            "limit": "The held tag head has no Compassion output. The registered pair cannot be measured."}


def measure(week, name, check):
    if name == "TP175-bind":
        return isear(week, check)
    if name == "TP176-bind":
        return event_readers(week, check)
    if name == "TP180-bind":
        return tag_names(week)
    raise ValueError("Unknown source binding")
