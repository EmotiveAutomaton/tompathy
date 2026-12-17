"""TP198. Ordinary turns only, same speaker's immediate successor, no imputed strategy labels."""

import gzip
import json
import sqlite3
import time
from collections import Counter, defaultdict

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_blocks import writer_halves
from w39_week42_crossing import NEG16, calibrate16, cross_half, opposite
from w39_week42_r44_pairs import operator


def project(raw):
    db = sqlite3.connect(":memory:")
    try:
        # Only project the three ordinary-turn fields and strategy annotations.
        turns = db.execute(
            """
          select d.key,t.key,json_extract(t.value,'$.id'),json_extract(t.value,'$.text'),
                 json_extract(t.value,'$.task_data')
          from json_each(?) d, json_each(d.value,'$.chat_logs') t order by d.key,t.key""",
            (raw,),
        )
        rows = [
            (i, j + 1, ("mturk_agent_1", "mturk_agent_2").index(who), text)
            for i, j, who, text, task in turns
            if task in (None, "", "{}", "[]", 0)
        ]
        by_text = defaultdict(list)
        for key, text, value in db.execute(
            """
          select d.key,json_extract(a.value,'$[0]'),json_extract(a.value,'$[1]')
          from json_each(?) d, json_each(d.value,'$.annotations') a order by d.key,a.key""",
            (raw,),
        ):
            labels = frozenset(x.strip() for x in value.split(",") if x.strip())
            if labels:
                by_text[key, text].append(labels)
    finally:
        db.close()
    times = Counter((i, text) for i, _, _, text in rows)
    # No arbitrary tie breaking if a phrase occurs twice with different labels.
    aligned = {
        k: seq[0]
        for k, seq in by_text.items()
        if len(seq) == times[k] and len(set(seq)) == 1
    }
    return rows, [aligned.get((i, text)) for i, _, _, text in rows]


def successors(rows, annotations):
    last = {}
    pairs = []
    for j, ((key, _, who, _), label) in enumerate(zip(rows, annotations, strict=True)):
        role = key, who
        if role in last and label is not None:
            pairs.append((last[role], label))
        last[role] = j
    return pairs


def panel(week, check):
    inv = week / "cards/TP197-bind/result.json"
    pin = week / "cards/TP198-bind/result.json"
    bound = lane.read(pin)
    require_pin(inv, bound["inventoryPin"])
    path = week.parent / "readers/data/casino/data/casino.json"
    require_pin(path, bound["sourcePin"])
    root = week / "leg40/inputs"
    done = root / "Q62-source/done.json"
    require_pin(done, lane.read(inv)["tables"]["Q62"])
    info = lane.read(done)
    manifest = root / "q62-turns.json"
    require_pin(manifest, info["inputPin"])
    turn_file = root / "q62-turns.jsonl.gz"
    require_pin(turn_file, lane.read(manifest)["sha256"])
    check()
    rows, annotations = project(path.read_text("utf8"))
    if len(rows) != info["rows"] or len({r[0] for r in rows}) != bound["dialogues"]:
        raise ValueError("Different negotiation panel")
    with gzip.open(turn_file, "rt", encoding="utf8") as f:
        if not all(
            [i, role, text] == json.loads(s)
            for (i, _, role, text), s in zip(rows, f, strict=True)
        ):
            raise ValueError("Turn roster and negotiation binding disagree")
    labels = Counter(key for keys in annotations if keys for key in keys)
    observed = sum(1 for keys in annotations if keys)
    eligible = sorted(key for key, count in labels.items() if count * 20 >= observed)
    if not eligible or set(labels) - set(bound["labels"]):
        raise ValueError("No supported action or unknown code")
    draws = successors(rows, annotations)
    ix = np.array([j for j, _ in draws])
    turns = np.array([rows[j][1] for j in ix])
    who = np.array([(i, role) for i, _, role, _ in rows])
    ten = []
    start = 0
    for file, digest in sorted(info["batches"].items()):
        check()
        p = done.parent / file
        require_pin(p, digest)
        with np.load(p, allow_pickle=False) as z:
            batch = z["ten"]
            if not np.array_equal(z["who"], who[start : start + len(batch)]):
                raise ValueError("Dialogue or role order changed")
            ten.append(batch)
            start += len(batch)
    scores = np.concatenate(ten)
    if scores.shape != (len(rows), 10) or not np.isfinite(scores).all():
        raise ValueError("Unusable Q62 readings")
    cluster = who[ix, 0]
    speaker = cluster * 2 + who[ix, 1]
    half = writer_halves([str(i) for i in range(bound["dialogues"])])[cluster]
    outcomes = {k: np.array([int(k in s) for _, s in draws]) for k in eligible}
    # Q62's ten are in the packet's order. Use pre-outcome variation on the paired rows.
    values = {k: scores[ix, j] for j, k in enumerate(NEG16, 4)}
    constant = [k for k, col in values.items() if np.ptp(col) == 0]
    data = {
        "bindingPin": lane.pin(pin),
        "q62Pin": lane.pin(done),
        "counts": dict(labels),
        "eligible": eligible,
        "annotated": observed,
        "omitted": bound["labelledTurns"] - observed,
        "rows": len(ix),
        "halves": np.bincount(half).tolist(),
        "speakers": len(set(speaker)),
        "dialogues": len(set(cluster)),
        "turnNumber": "original dialogue, one-based",
        "constant": constant,
    }
    return (
        data,
        outcomes,
        {k: val for k, val in values.items() if k not in constant},
        turns,
        speaker,
        cluster,
        half,
    )


def measure(week, name, dest, check):
    start = time.monotonic()
    op, qual = operator(week, "workstation")
    base, outcomes, readings, turn, speaker, cluster, half = panel(week, check)
    base["qualificationPin"] = qual
    if name == "TP198-cal":
        if not {"SADNESS", "RAGE"}.issubset(readings):
            return dict(base, labels={}, closed="The planted pair lacks variation")
        results = {}
        for k, y in outcomes.items():
            folder = dest / k
            folder.mkdir(exist_ok=True)
            if not 0 < y.mean() < 1:
                results[k] = {
                    "passed": False,
                    "closed": "No next-turn outcome variation",
                }
                continue
            results[k] = calibrate16(
                op,
                folder,
                base["bindingPin"],
                half,
                speaker,
                list(readings),
                float(y.mean()),
                check,
                turn=turn,
                cluster=cluster,
            )
        return dict(base, labels=results, seconds=time.monotonic() - start)
    if name != "TP198-next":
        raise ValueError(name)
    parent = week / "cards/TP198-cal/result.json"
    calibration = lane.read(parent)
    if any(base[k] != calibration[k] for k in base):
        raise ValueError("Changed panel after calibration")
    results = {}
    for k, y in outcomes.items():
        controls = calibration["labels"].get(k, {})
        if "closed" in controls or not controls:
            results[k] = {"closed": True, "word": "could not say"}
            continue
        fits = [
            cross_half(
                op, half == side, y, speaker, readings, {"turn": turn}, check, cluster
            )
            for side in (0, 1)
        ]
        hits = [set(opposite(table, readings)) for table in fits]
        confirmed = sorted(hits[0] & hits[1])
        path = dest / (k + "-private.json")
        lane.write(path, fits)
        chosen = {q for pair in confirmed for q in pair}
        results[k] = {
            "found": len(hits[0]),
            "confirmed": confirmed,
            "privatePin": lane.pin(path),
            "confirmedFits": {q: [fit[q] for fit in fits] for q in sorted(chosen)},
            "voidFits": sum(
                v["interval"] is None for fit in fits for v in fit.values()
            ),
            "passedCalibration": controls["passed"],
            "word": "more than one number, confirmed"
            if confirmed and controls["passed"]
            else "could not say",
        }
    return dict(
        base,
        labels=results,
        calibrationPin=lane.pin(parent),
        seconds=time.monotonic() - start,
        word="more than one number, confirmed"
        if any(x["word"] != "could not say" for x in results.values())
        else "could not say",
    )
