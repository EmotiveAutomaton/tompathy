"""TP233-full. Verify the old panel before expanding it with Q85's completed marks."""

import hashlib
import json

import numpy as np
import word_table_lane as lane
from w39_dec19c import CACHE, artifact, digest
from w39_dec19c_time import PATHS, PREFIX, distinct, eligible, estimate

DONE = "ea4f8d16bb4e475c142d8d992712166ed2321f39edd0bb47840ca23d4cc26cbd"
FLAT = "538d3d53f033f66d887747dca87ee97606a24ee4135125aeababc1cb58691e66"
ORDER = "752a5c265cbf5680e3b8f47ee2021b56f5c808ca810dd3e1fd46cefda5647e3a"
ANSWER = "jobs/Q85/hs/rows.jsonl"
RECEIPT = "jobs/Q85/done.json"
PANEL = "cards/TP233-opening/panel.npz"
PARENT = "cards/TP233-opening/result.json"
CLOCKS = [(lag, days) for lag in (1, 2, 3) for days in (1, 3, 7) if lag <= days]


def refs(w):
    audit = lane.read(w / CACHE / "Q85-verified-dec19.json")
    s, a = audit["state"], audit["result"]
    assert s["released"] and not s["native"] and s["gpuFreeAtVerification"]
    assert s["dispatcher"] == a["exit"]["owner"] and a["lockFree"]
    job = s["units"]["Q85"]
    assert job["nativeExited"] and job["exit"] == 0 and not job["workerNative"]
    assert a["done"] == DONE == lane.pin(w / "week42/verified/92/Q85.json")
    assert a["flatPin"] == FLAT and a["orderPin"] == ORDER and a["prefixPin"] == PREFIX
    assert (a["rows"], a["valid"], a["priority"]) == (304346, 304345, 138829)
    return [*PATHS, ANSWER, RECEIPT, PANEL, PARENT]


def assemble(groups, calendar, scores, bounds):
    ids = [k for g in groups for k in g]
    assert ids and len(ids) == len(set(ids))
    u = np.repeat(np.arange(len(groups)), list(map(len, groups)))
    d, m = np.asarray([calendar[k] for k in ids], dtype=int).T
    assert np.all((np.diff(u) > 0) | (np.diff(d) >= 0))
    y = np.array([scores.get(k, np.nan) for k in ids], float)
    v = distinct(u, d) & np.isfinite(y)
    return u, d, m, y, v, bounds


def validate(old, panel):
    for a, b in zip(old, panel, strict=True):
        np.testing.assert_array_equal(a, b)


def opportunity(panel, last):
    # Question about the calendar only. Missing marks cannot erase observed returns.
    u, d, *_ = panel
    single = distinct(u, d)
    keep = single & (d <= last - 7)
    # A known later dated opening counts even if several openings share that later day.
    nxt = (u[:-1] == u[1:]) & (d[1:] - d[:-1] <= 7)
    return int(keep.sum()), int((keep[:-1] & nxt).sum())


def fixture():
    ids = list("abcdefgh")
    dates = dict(zip(ids, [(x, 0) for x in (0, 1, 2, 3, 3, 5, 6, 7)], strict=True))
    marks = {k: i % 5 + 1 for i, k in enumerate(ids) if k != "b"}
    p = assemble([ids[:6], ids[6:]], dates, marks, np.array([1, 2]))
    assert eligible(p, 1, 7)[0].tolist() == [6]
    assert eligible(p, 2, 7)[0].size == 0
    assert opportunity(p, 10) == (3, 3)
    validate(p, p)
    try:
        validate(p, assemble([ids[:6], ids[6:]], dates, dict(marks, a=5), p[-1]))
    except AssertionError:
        return True
    raise AssertionError("Changed priority mark passed")


def bind(w, check):
    from w39_week41_calendar import check_order, lines, load, roster
    from w39_week42_r44_drift import ROSTER

    assert lane.pin(w / RECEIPT) == DONE
    receipt = lane.read(w / RECEIPT)
    assert lane.pin(w / ANSWER) == receipt["rowsPin"] == FLAT
    assert receipt["sourceBinding"] == lane.pin(w / PATHS[6])
    assert lane.pin(w / PATHS[2]) == ROSTER
    wanted = {r["id"] for r in lines(w / PATHS[2])}
    scores = {}
    with (w / ANSWER).open("rb") as stream:
        for i, line in enumerate(stream):
            if i % 4096 == 0:
                check()
            r = json.loads(line)
            k, v = r["id"], r["values"]["B-features"]
            assert k not in scores
            assert v is None or (
                len(v) == 8 and all(type(x) is int and 1 <= x <= 5 for x in v)
            )
            scores[k] = np.nan if v is None else float(v[0])
    assert hashlib.sha256("\n".join(scores).encode()).hexdigest() == ORDER
    assert len(scores) == 304346 and len(wanted) == 138829 and wanted <= scores.keys()
    assert np.isfinite(list(scores.values())).sum() == 304345
    days, months = load(w)
    roster_groups = roster(w)
    check_order(w, roster_groups, days)
    check()
    calendar = dict(
        zip(
            (k for g in roster_groups for k in g),
            zip(days, months, strict=True),
            strict=True,
        )
    )
    assert len(calendar) == len(days)
    groups = list(lines(w / PATHS[3]))
    priority = [[k for k in g if k in wanted] for g in groups]
    old_groups = [g for g in priority if g]
    assert len(old_groups) == 852 and sum(map(len, old_groups)) == len(wanted)
    parent = lane.read(w / PARENT)
    assert parent["prefix"] == PREFIX and lane.pin(w / PANEL) == parent["panel"]
    with np.load(w / PANEL, allow_pickle=False) as saved:
        old = tuple(saved[x] for x in "udmyvb")
    bounds = old[-1]
    assert bounds.tolist() == [61, 64]
    validate(old, assemble(old_groups, calendar, scores, bounds))
    covered = set(scores)
    new_groups = [
        g
        for g, prev in zip(groups, priority, strict=True)
        if not prev and covered.intersection(g)
    ]
    union = [g for g in groups if covered.intersection(g)]
    keys = {k for g in union for k in g}
    old_days = set(old[1].tolist())
    extra = sum(
        len(
            {calendar[k][0] for k in g if k in covered} - {calendar[k][0] for k in prev}
        )
        for g, prev in zip(groups, priority, strict=True)
    )
    coverage = {
        "originalWriters": 852,
        "originalOpenings": len(wanted),
        "newWriters": len(new_groups),
        "addedWriterDays": extra,
        "additionalOldWriterRows": sum(
            len(covered.intersection(g)) - len(prev)
            for g, prev in zip(groups, priority, strict=True)
            if prev
        ),
        "addedCalendarDays": len({calendar[k][0] for k in covered & keys} - old_days),
        "offCalendar": len(covered - keys),
        "unscoredSlots": len(keys - covered),
        "missingAnswers": 1,
    }
    panels = {}
    for label, cohort in (
        ("additional writers", new_groups),
        ("dependent union", union),
    ):
        check()
        panel = assemble(cohort, calendar, scores, bounds)
        u, d, _, y, v, _ = panel
        coverage[label] = {
            "writers": len(cohort),
            "slots": len(u),
            "marked": int(np.isfinite(y).sum()),
            "tied": int((~distinct(u, d)).sum()),
            "usable": int(v.sum()),
            "calendarDays": len(np.unique(d)),
            "opportunityAndReturns": opportunity(panel, int(days.max())),
        }
        panels[label] = panel
    assert (
        coverage["dependent union"]["marked"]
        + sum(int(np.isfinite(scores[k])) for k in covered - keys)
        == 304345
    )
    assert coverage["dependent union"]["slots"] == len(keys)
    return panels, coverage


def run(w, name, dest, check):
    assert name == "TP233-full" and fixture()
    panels, coverage = bind(w, check)
    anchor = digest([lane.pin(__file__), DONE, FLAT, lane.pin(w / PANEL), coverage])
    rows, parts = [], []
    for label, panel in panels.items():
        c = coverage[label]
        for lag, days in CLOCKS:
            check()
            p = dest / f"{len(parts)}.json"

            def score(panel=panel, lag=lag, days=days):
                people, _, m, _, _, b = panel
                src, end, *_ = eligible(panel, lag, days)
                u = people[src]
                tr = m[end] < b[0]
                dev = (m[src] >= b[0]) & (m[end] < b[1])
                te = m[src] >= b[1]
                if min(len(np.unique(u[mask])) for mask in [tr, dev, te]) < 11:
                    return [
                        [
                            k,
                            lag,
                            days,
                            int(te.sum()),
                            len(np.unique(u[te])),
                            *([None] * 7),
                        ]
                        for k in ["above training mean", "level"]
                    ]
                return estimate(panel, lag, days)

            data = artifact(p, digest([anchor, label, lag, days]), score)
            parts.append(lane.pin(p))
            rows.extend(
                [
                    [
                        label,
                        c["writers"],
                        c["marked"],
                        c["usable"],
                        *c["opportunityAndReturns"],
                        *r,
                    ]
                    for r in data
                ]
            )
            lane.write(
                dest / "progress.json",
                {"at": lane.now(), "saved": len(parts), "total": 2 * len(CLOCKS)},
            )
    return {
        "columns": [
            "panel",
            "writers",
            "marked",
            "usable",
            "at risk",
            "returned by day 7",
            "outcome",
            "lag",
            "days",
            "test pairs",
            "test writers",
            "rival",
            "shrinkage",
            "rival loss",
            "proposed loss",
            "writer gain",
            "lo",
            "hi",
        ],
        "rows": rows,
        "coverage": coverage,
        "anchor": anchor,
        "shards": parts,
        "receipt": DONE,
        "panel": lane.pin(w / PANEL),
    }
