"""TP136. Chronological forecasts and month-adjusted drift on the original blog rosters."""

import hashlib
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


def full_history_needs(week, check):
    """Bind the completed, disjoint Q45 and Q76 rosters before selecting marked rows."""
    from w39_leg40_gpu import hash_ids
    from w39_leg40_reader_roster import ordered_rows
    from w39_week41_calendar import check_order

    job = week / "jobs/Q76"
    final = lane.read(job / "done.json")
    binding = job / "input-binding.json"
    require_pin(binding, final["sourceBinding"])
    extra = check_order(week, roster(week), load(week)[0])
    proof = final["arms"]["B-need"]
    if (len(extra), hash_ids(extra), proof["rows"], final["rows"]) != (
        68477,
        lane.read(binding)["orderPin"],
        68477,
        68477,
    ):
        raise ValueError("Q76 terminal roster differs from the uncapped openings")
    ids, values, capped_pin = needs(week, check)
    codes = []
    for expected, row in zip(
        extra, ordered_rows(job / "B-need", proof, check, False), strict=True
    ):
        if row["id"] != expected:
            raise ValueError("Q76 answer order differs")
        answer = row["values"]
        if answer is None:
            continue
        if validate(answer) is None:
            raise ValueError("Invalid Q76 need mark")
        if answer["need"] != "none":
            ids.append(expected)
            codes.append(NEEDS.index(answer["need"]))
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate marked opening in the full-history panel")
    return (
        ids,
        np.vstack((values, np.eye(len(NEEDS))[np.asarray(codes, dtype=int)])),
        {
            "Q45": capped_pin,
            "Q76": lane.pin(job / "done.json"),
            "extraOrder": hash_ids(extra),
            "extraValid": proof["valid"],
            "extraMarked": len(codes),
        },
    )


def second_reader_needs(week, check):
    import gzip

    from w39_leg40_reader_roster import ordered_rows
    from w39_local_blog_need import first_openings

    meta = lane.read(week / "leg40/inputs/filler-order.json")
    if meta["source"] != Q45_PIN or meta["rows"] != 304346:
        raise ValueError("Second-reader cohort differs from the Q45 source")
    file = week / "leg40/inputs" / meta["file"]
    require_pin(file, meta["pin"])
    with gzip.open(file, "rt", encoding="utf8") as stream:
        roster = json.load(stream)
    if len(roster) != len(set(roster)) or len(roster) != meta["rows"]:
        raise ValueError("Duplicate or missing openings in second-reader roster")
    cap = week / "copies/blog-order.jsonl.gz"
    require_pin(cap, CAP)
    first = first_openings(lines(cap), 30000)
    before = set(first)
    if not before.issubset(roster):
        raise ValueError("Original G24 openings missing from second-reader cohort")
    later = [key for key in roster if key not in before]
    ids, codes, pins = [], [], {"order": meta["pin"]}
    for unit, keys in (("G24", first), ("G33", later)):
        path = week / "jobs" / unit
        done = path / "done.json"
        proof = lane.read(done)["arms"]["W-need"]
        pins[unit] = lane.pin(done)
        rows = ordered_rows(path / "W-need", proof, check, False)
        for key, row in zip(keys, rows, strict=True):
            val = row["values"]
            if key != row["id"] or (val is not None and validate(val) is None):
                raise ValueError("Second-reader identity or need code differs")
            if val and val["need"] != "none":
                ids.append(key)
                codes.append(NEEDS.index(val["need"]))
    return ids, np.eye(len(NEEDS))[codes], pins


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

    halves = unit.startswith("TP153-")
    parent = unit.removeprefix("TP153-")
    second_grid = unit in ("TP154-TP155-TP136-needs-5", "TP154-TP155-TP136-needs-20")
    second = parent == "TP154-TP136-needs-W" or second_grid
    full_grid = unit in ("TP155-TP136-needs-long-5", "TP155-TP136-needs-long-20")
    full = parent == "TP136-needs-long" or full_grid
    grid = unit.startswith("TP155-TP136-") or second_grid
    if grid:
        name, stretch = (
            unit.removeprefix("TP154-").removeprefix("TP155-TP136-").rsplit("-", 1)
        )
        block = int(stretch)
        if full_grid:
            name = "needs"
        if block not in (5, 20):
            raise ValueError("Unregistered stretch")
    else:
        name = "needs" if second or full else parent.removeprefix("TP136-")
        block = 10
    test = lane.read(week / "week41/selftests/setpoint.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Setpoint selftest failed")
    if second:
        ids, x, source = second_reader_needs(week, check)
    elif full:
        ids, x, source = full_history_needs(week, check)
    elif name == "needs":
        ids, x, source = needs(week, check)
    else:
        ids, x, source = features(week, name, check)
    order, people, day, month = chronological(week, ids)
    if name != "needs" and len(np.unique(people)) != 852:
        raise ValueError("Expected the 852-source-writer cohort")
    x = x[order]
    if halves:
        original = week / "cards" / parent / "result.json"
        parent_data = lane.read(original)
        if not all(
            parent_data["rules"][k]["verdict"] == "met"
            for k in ("own_beats_stranger", "own_beats_community")
        ):
            raise ValueError("Halves require a qualified parent")
        if (
            parent_data["sourcePins"]["pack"] != source
            or parent_data["sourcePins"]["timing"] != TIMING
        ):
            raise ValueError("Parent inputs differ")
        # The parent's person key is its zero-based ordinal in the frozen Q24 author roster.
        groups = np.array(
            [
                hashlib.sha256(str(i).encode("ascii")).digest()[-1] & 1
                for i in range(int(people.max()) + 1)
            ]
        )
        rows = forecast_halves(x, people, day, groups, parent_data, check)
        return {
            "parentPin": lane.pin(original),
            "sourcePins": parent_data["sourcePins"],
            "halves": rows,
            "split": "Low bit of SHA-256 of the decimal parent person key in the fixed Q24 roster. Both comparison pools are recomputed within each half.",
        }
    binding = {"timing": TIMING, "pack": source, "operator": test["sha256"]}
    if full_grid:
        original = week / "cards/TP136-needs-long/result.json"
        if lane.read(original)["sourcePins"] != binding:
            raise ValueError("Uncapped grid differs from the original reader B panel")
        binding["originalB"] = lane.pin(original)
    if second_grid:
        original_w = week / "cards/TP154-TP136-needs-W/result.json"
        prior = lane.read(original_w)
        if (
            prior["sourcePins"]["pack"] != source
            or prior["sourcePins"]["timing"] != TIMING
        ):
            raise ValueError("Second-reader grid differs from its original W panel")
        binding["originalW"] = lane.pin(original_w)
    if grid or second:
        binding.update(unit=unit, block=block)
    return history_tables(week, unit, check, x, people, day, month, binding, block)


def forecast_halves(x, people, day, groups, parent_data, check):
    import op_setpoint as op

    eligible = np.bincount(people)[people] >= 150
    seq = np.arange(len(people))
    rows = []
    for bit in (0, 1):
        check()
        use = eligible & (groups[people] == bit)
        fit = op.run(
            people[use],
            seq[use],
            x[use],
            date=day[use],
            block=10,
            match_stretches=True,
        )
        if fit["void"]:
            raise ValueError(
                "Expected both writer halves to support the registered forecast"
            )
        rows.append(
            {
                "half": bit,
                "writers": len(np.unique(people[use])),
                "openings": int(use.sum()),
                "table": fit,
                "rules": {
                    k: op.verdict(fit, k, m=m)
                    for k, m in (
                        ("own_beats_stranger", 0.023),
                        ("own_beats_community", 0.019),
                    )
                },
            }
        )
    if (
        sum(r["writers"] for r in rows) != parent_data["eligibleWriters"]
        or sum(r["openings"] for r in rows) != parent_data["eligibleOpenings"]
    ):
        raise ValueError("The split lost parent writers or openings")
    return rows


def history_tables(week, unit, check, x, people, day, month, binding, block=10):
    """Apply the registered forecast and drift operators to a chronological panel."""
    import op_setpoint as op

    adjusted, present = monthly_others(x, people, month)
    keep = np.bincount(people)[people] >= 150
    drift_keep = present & (
        np.bincount(people[present], minlength=people.max() + 1)[people] >= 150
    )
    n = int(keep.sum())
    source_writers = len(np.unique(people))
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
            block=block,
            match_stretches=True,
        )
        lane.write(stored, {"binding": binding, "table": fit})
    rec = lane.read(stored)
    if rec["binding"] != binding:
        raise ValueError("Forecast checkpoint has different inputs")
    fit = rec["table"]
    check()
    drift = op.drift(
        people[drift_keep], seq[drift_keep], adjusted[drift_keep], block=block
    )
    return {
        "sourcePins": binding,
        "sourceRows": len(people),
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
