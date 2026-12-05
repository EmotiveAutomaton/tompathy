"""TP136. Chronological forecasts and month-adjusted drift on the original blog rosters."""

import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import validate
from rapid_gpu import require_pin
from w39_leg40_gpu import Q45_PIN
from w39_week41_atlas import NEEDS, Q57, fit_topics
from w39_week41_calendar import CAP, TIMING, lines, load, roster


def needs(week, check):
    capped = week / "copies/blog-order.jsonl.gz"
    require_pin(capped, CAP)
    ids = [key for group in lines(capped) for key in group]
    folder = week / "jobs/Q45"
    require_pin(folder / "done.json", Q45_PIN)
    path = folder / "rows.jsonl"
    require_pin(path, lane.read(folder / "done.json")["rowsPin"])
    kept, code = [], []
    with path.open(encoding="utf8") as f:
        for i, (key, r) in enumerate(zip(ids, map(json.loads, f), strict=True)):
            if i % 8192 == 0:
                check()
            if key != r["id"]:
                raise ValueError("Q45 decisions and capped order differ")
            value = r["values"]["B-need"]
            if value is not None and validate(value) is None:
                raise ValueError("Invalid saved reading")
            if value is not None and value["need"] != "none":
                kept.append(key)
                code.append(NEEDS.index(value["need"]))
    if len(ids) != 304365 or len(set(ids)) != len(ids):
        raise ValueError("Q45 cap differs")
    return kept, np.eye(len(NEEDS))[code], Q45_PIN


def features(week, name, check):
    job = week / "jobs/Q57"
    require_pin(job / "done.json", Q57)
    proof = lane.read(job / "done.json")
    require_pin(job / "opening-keys.json", proof["orderPin"])
    pairs = lane.read(job / "opening-keys.json")
    ids = [row[0] for row in pairs]
    keys, occurrence = np.unique([r[1] for r in pairs], return_inverse=True)
    if len(ids) != 138833 or len(set(ids)) != len(ids) or len(keys) != 124171:
        raise ValueError("Wrong Q57 opening or content coverage")
    field, width = {
        "topics": ("x", 384),
        "vectors": ("x", 384),
        "tags": ("tags", 19),
        "channels": ("ten", 10),
    }[name]
    array = np.empty(
        (len(keys), width), dtype=np.float32 if field == "x" else np.float64
    )
    seen = np.zeros(len(keys), bool)
    positions = {key: i for i, key in enumerate(keys)}
    for filename, pin in sorted(proof["batches"].items()):
        check()
        batch = job / "batches" / filename
        require_pin(batch, pin)
        with np.load(batch, allow_pickle=False) as d:
            idx = [positions[key] for key in d["id"].tolist()]
            if (
                len(set(idx)) != len(idx)
                or seen[idx].any()
                or d[field].shape != (len(idx), width)
            ):
                raise ValueError("Duplicate or misaligned Q57 batch")
            array[idx] = d[field]
            seen[idx] = True
    if not seen.all() or not np.isfinite(array).all():
        raise ValueError("Incomplete Q57 features")
    if name == "topics":
        _, labels, _ = fit_topics(
            array, occurrence, check, week / "cards/TP136-topics", k=32
        )
        array = np.eye(32)[labels]
    return ids, array[occurrence], Q57


def monthly_others(X, people, months):
    """Remove the mean for other people's openings in each original calendar month."""
    pairs, joint = np.unique(
        np.column_stack((months, people)), axis=0, return_inverse=True
    )
    totals = np.zeros((months.max() + 1, X.shape[1]))
    mine = np.zeros((len(pairs), X.shape[1]))
    np.add.at(totals, months, X)
    np.add.at(mine, joint, X)
    counts = np.bincount(months)[months] - np.bincount(joint)[joint]
    ok = counts > 0
    adjusted = np.full(X.shape, np.nan)
    adjusted[ok] = X[ok] - (totals[months[ok]] - mine[joint[ok]]) / counts[ok, None]
    return adjusted, ok


def chronological(week, ids):
    days, months = load(week)
    groups = roster(week)
    original = [key for group in groups for key in group]
    owner = np.repeat(np.arange(len(groups)), [len(g) for g in groups])
    if len(original) != len(days) or len(set(original)) != len(original):
        raise ValueError("Calendar does not uniquely bind")
    pos = {key: i for i, key in enumerate(original)}
    take = np.array([pos[k] for k in ids], dtype=int)
    people, day, month = owner[take], days[take], months[take]
    # Date ties follow the same opaque-key tiebreak as the independent cap and parity.
    order = np.lexsort((np.asarray(ids), day, people))
    return order, people[order], day[order], month[order]


def measure(week, unit, check):
    import op_setpoint as op

    name = unit.removeprefix("TP136-")
    test = lane.read(week / "week41/selftests/setpoint.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Setpoint selftest failed")
    ids, x, source = (
        needs(week, check) if name == "needs" else features(week, name, check)
    )
    order, people, day, month = chronological(week, ids)
    if name != "needs" and len(np.unique(people)) != 852:
        raise ValueError("Expected the 852-source-writer cohort")
    x = x[order]
    adjusted, present = monthly_others(x, people, month)
    keep = np.bincount(people)[people] >= 150
    drift_keep = present & (
        np.bincount(people[present], minlength=people.max() + 1)[people] >= 150
    )
    n = int(keep.sum())
    source_writers = len(np.unique(people))
    binding = {"timing": TIMING, "pack": source, "operator": test["sha256"]}
    out = week / "cards" / unit
    check()
    stored = out / "forecast.json"
    seq = np.arange(len(people))
    if not stored.exists():
        fit = op.run(
            people[keep],
            seq[keep],
            x[keep],
            date=day[keep],
            block=10,
            match_stretches=True,
        )
        lane.write(stored, {"binding": binding, "table": fit})
    rec = lane.read(stored)
    if rec["binding"] != binding:
        raise ValueError("Forecast checkpoint has different inputs")
    fit = rec["table"]
    check()
    drift = op.drift(
        people[drift_keep], seq[drift_keep], adjusted[drift_keep], block=10
    )
    return {
        "sourcePins": binding,
        "sourceRows": len(ids),
        "sourceWriters": source_writers,
        "eligibleOpenings": n,
        "eligibleWriters": len(np.unique(people[keep])),
        "driftWriters": len(np.unique(people[drift_keep])),
        "driftOpenings": int(drift_keep.sum()),
        "noOtherWriterMonth": int((~present).sum()),
        "forecast": fit,
        "drift": drift,
        "rules": {
            k: op.verdict(fit, k, m=m)
            for k, m in (("own_beats_stranger", 0.023), ("own_beats_community", 0.019))
        },
        "standingMixAddsDescriptive": op.verdict(fit, "standing_mix_adds"),
        "driftDescriptive": {
            k: op.drift_verdict(drift, k) for k in ("returns_to_own", "drifts")
        },
        "limit": "Monthly adjustment uses all available source openings from other writers. A month without another writer supplies no drift observation. Drift interpretation waits for the source-shape simulation. Text also reflects what happened to the writer.",
    }
