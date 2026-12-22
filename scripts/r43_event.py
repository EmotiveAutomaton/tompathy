"""Within-person tempo contrasts and an event metadata bind for dec21a."""

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import r43_tempo
import word_table_lane as lane
from r43_lock import seed


def compare(rows, i, a, b, g):
    # Conditional on a writer having observations on each side, remove
    # all writer intercepts before drawing the complete writer's moments.
    stats = []
    counts = []
    for sample in rows.values():
        eligible = [
            (int(k in a), z[3], z[i])
            for k, z in sample
            if (k in a or k in b) and np.isfinite(z[[i, 3]]).all()
        ]
        if not eligible or len({v[0] for v in eligible}) < 2:
            continue
        part = np.asarray(eligible, dtype=float)
        counts.append(len(part))
        part -= part.mean(0)
        stats.append((part.T @ part).ravel())
    if len(stats) < 11:
        return {"suppressed": True}
    stats = np.stack(stats)

    def fit(m):
        return np.linalg.pinv(m[:, :2, :2]) @ m[:, :2, 2:3]

    m = stats.sum(0).reshape(1, 3, 3)
    if np.linalg.matrix_rank(m[0, :2, :2]) < 2:
        return {"suppressed": True}
    n = len(stats)
    out = []
    for _ in range(20):
        v = g.multinomial(n, np.full(n, 1 / n), 100)
        out.extend(fit((v @ stats).reshape(-1, 3, 3))[:, 0, 0].tolist())
    return {
        "writers": n,
        "reports": sum(counts),
        "estimate": [
            float(fit(m)[0, 0, 0]),
            *np.quantile(out, [0.025, 0.975]).tolist(),
        ],
    }


def event(w, root, unit, check, recalled):
    r43_tempo.fixture()
    bind = lane.read(root / "results/TP243-bind.json")["result"]
    assert bind["splitter"] == lane.pin(r43_tempo.__file__)
    a = {"anger", "fear"}
    b = {"sadness", "joy"}
    # Exercise the existing within-writer linear contrast on known responses.
    synthetic = {
        j: [
            ("fear", np.array([j + 1 + 2 * j, 0, 0, j])),
            ("joy", np.array([j + 2 * (j + j % 2), 0, 0, j + j % 2])),
        ]
        for j in range(50)
    }
    assert (
        abs(compare(synthetic, 0, a, b, np.random.default_rng(43))["estimate"][0] - 1)
        < 1e-8
    )
    first = unit == "TP243-first"
    source = recalled(w)[0 if first else 1]
    which = "first" if first else "second"
    assert Counter(y for _, y, _ in source) == bind[which]["labels"]
    ref = lane.read(w / "cards/TP185-bind/result.json")["groups"]
    rows = defaultdict(list)
    for u, y, t in source:
        k = y if first else ref[y]["feeling"]
        if k in (a | b):
            rows[u].append((k, r43_tempo.measure(t)))
    table = {}
    for x, y in [(a, b)] + [({c}, {e}) for c in sorted(a) for e in sorted(b)]:
        label = "+".join(sorted(x)) + " minus " + "+".join(sorted(y))
        for j, k in enumerate(["wps", "slope", "final"]):
            check()
            key = label + " / " + k
            table[key] = compare(
                rows, j, x, y, np.random.default_rng(seed(unit + ":" + key))
            )
    return {
        "table": table,
        "splitter": bind["splitter"],
        "source": which,
        "reports": len(source),
    }


def session(w, root, check):
    from w39_dec18b import ROSTER

    cfg = lane.read(w.parent / "bench/two-day-input-config.json")
    raw = Path(cfg["rawRoster"])
    assert lane.pin(raw) == ROSTER
    d = Path(cfg["rawRoot"]).resolve()
    excluded = {
        q["session"]
        for q in lane.read(w.parent / "readers/tp19-b/intake.json")["excluded"]
    }
    roster = lane.read(raw)
    assert len(roster) == 1445
    events = Counter()
    eligible = Counter()
    n = missing = 0
    for j, r in enumerate(roster):
        if r["session"] in excluded:
            continue
        if not j % 15:
            check()
        path = (d / r["path"]).resolve()
        assert (
            path.is_relative_to(d / "corpora/coauthor")
            and lane.pin(path) == r["source_sha256"]
        )
        n += 1
        per = Counter()
        with path.open(encoding="utf8") as f:
            for line in f:
                if not line.strip():
                    continue
                e = json.loads(line)
                key = e["eventName"]
                if (
                    key
                    not in (
                        "text-insert",
                        "text-delete",
                        "cursor-forward",
                        "cursor-backward",
                        "cursor-move",
                        "cursor-select",
                        "cursor-jump",
                        "text-select",
                        "selection-change",
                    )
                    and "cursor" not in key
                ):
                    continue
                if isinstance(
                    e.get("eventTimestamp", e.get("timestamp")), (float, int)
                ):
                    per[key] += 1
                else:
                    missing += 1
        events.update(per)
        eligible.update(per.keys())
    assert n == 1436
    return {
        "sessions": n,
        "rosterPin": ROSTER,
        "stamped": dict(events),
        "sessionsByType": dict(eligible),
        "missing": missing,
        "realTournament": "closed by TP238-cal"
        if lane.read(Path("docs/exchange/r43/dec21a/results/TP238-cal.json"))[
            "aggregate"
        ]["passed"]
        is False
        else "open",
    }
