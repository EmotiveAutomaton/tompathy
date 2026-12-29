"""TP280. Lexical markers and turn clocks only. No scoring of human trait or affect labels."""

import csv
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r44_workstation import components, intervals, merge
from r45_tp259_bind import read_file
from r47_lock import seed
from r47_voice import INDEX

PATTERN = re.compile(r"V(\d+)_S(\d+)_I\d+_P(\w+)")
LAUGH = re.compile(
    r"\b(?:ha(?:[ -]?ha)+|he(?:[ -]?he)+|laugh(?:s|ing|ter|ed)?|chuckl(?:e|es|ing)|giggl(?:e|es|ing)|lol)\b",
    re.IGNORECASE,
)


def roster(root, check):
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    src = root.parents[1] / "r44/dec22a/speech-index.json"
    assert lane.pin(src) == INDEX
    records = lane.read(src)
    prior = root.parents[1] / "r45/dec23a/speech"
    meta = {}
    for n, f in enumerate(sorted(prior.glob("?????.json"))):
        if n % 150 == 0:
            check()
        r = lane.read(f)
        assert r["index"] == INDEX and r["key"] not in meta
        meta[r["key"]] = r
    assert (
        hashlib.sha256(json.dumps(meta, sort_keys=True).encode()).hexdigest()
        == "dd2c4c86b8a5a114bddb538de1b458816f4cd5d78efcb4ae278695d5288a59f0"
    )
    listing = base / "open/seamless-interaction-tables/raw/assets/filelist.csv"
    assert (
        lane.pin(listing)
        == "e8ecdfd690286502193489b638208b70d1834dc3e25e2145050618e14dd568dc"
    )
    people = defaultdict(set)
    with listing.open(encoding="utf-8-sig") as stream:
        rows = csv.reader(stream)
        pos = next(rows).index("file_id")
        for line in rows:
            v, s, p = PATTERN.fullmatch(line[pos]).groups()
            people[v, s].add((v, p))
    graph = components(people)
    assigned = {}
    ids = {}
    for i, rec in enumerate(records):
        key = rec["key"]
        assert key not in ids
        r = meta[key]
        assert rec["files"]["audio"]["sha256"] == r["audioPin"]
        v, s, p = PATTERN.fullmatch(key).groups()
        group = graph[v, s]
        assert assigned.setdefault(group, rec["fold"]) == rec["fold"]
        ids[key] = (i, group, r.get("1P-IS", 0))
    assert len(ids) == 1652 and sum(bool(v[2]) for v in ids.values()) == 481
    assert sum(v[2] for v in ids.values()) == 646
    assert len({v[1] for v in ids.values() if v[2]}) == 27
    return base, records, ids


def bind(root, check):
    _, records, ids = roster(root, check)
    clocks = {r["files"]["vad"]["path"] for r in records}
    first = [r for r in records if ids[r["key"]][2]]
    return {
        "sides": len(records),
        "first": len(first),
        "spans": sum(z[2] for z in ids.values()),
        "completePartners": sum(r["other"]["path"] in clocks for r in first),
        "components": len({t[1] for t in ids.values() if t[2]}),
        "index": INDEX,
        "supervised": False,
        "eligible": True,
    }


def control(i, swapped):
    rng = np.random.default_rng(seed(f"TP280-cal:{int(swapped)}:{i}"))
    group = np.repeat(np.arange(27), 32)
    n = len(group)
    main = rng.standard_normal(n)
    context = rng.integers(0, 5, n)
    y = main + 0.5 * rng.normal(size=27)[group] + rng.normal(size=n)
    if swapped:
        # A real context effect in another room, paired by a random nonzero lag.
        other = (np.arange(n) + 32 * int(rng.integers(1, 27))) % n
        y += np.linspace(-1, 1, 5)[context[other]]
    a = np.column_stack([np.ones(n), main])
    b = np.column_stack([a, np.eye(5)[context][:, 1:]])
    gain = np.empty(n)
    for k in range(5):
        test = group % 5 == k

        def error(x, test=test):
            z = x[~test]
            p = np.linalg.solve(z.T @ z + np.eye(x.shape[1]), z.T @ y[~test])
            return (y[test] - x[test] @ p) ** 2

        gain[test] = (error(a) - error(b)) / 2
    u = gain.reshape(27, 32).mean(1)
    return [float(u.mean()), float(u.std(ddof=1) / np.sqrt(27))]


def calibration(root, check):
    assert lane.read(root / "results/TP280-bind.json")["result"]["eligible"]
    calls = []
    for i in range(200):
        if i % 10 == 0:
            check()
        calls.append([control(i, False), control(i, True)])
    f = root / "laughter-controls.json"
    lane.write(f, calls)
    v = np.array(calls)
    counts = (v[:, :, 0] > 1.96 * v[:, :, 1]).sum(0).tolist()
    return {
        "counts": counts,
        "passed": max(counts) <= 10,
        "panels": 200,
        "pin": lane.pin(f),
        "primary": False,
    }


def clocks(text, other):
    """Reference time is the transcript span end. Negative lag indicates existing overlap."""
    starts = np.array([u for u, v in other])
    ends = np.array([v for u, v in other])
    assert np.all(starts < ends) and np.all(ends[:-1] <= starts[1:])
    for line in text.splitlines():
        if not line.strip():
            continue
        segment = json.loads(line)
        val = segment.get("transcript")
        a, b = float(segment["start"]), float(segment["end"])
        if (
            not isinstance(val, str)
            or not val.strip()
            or not (0 <= a < b and np.isfinite(b))
        ):
            continue
        j = int(np.searchsorted(ends, b, side="right"))
        if j == len(ends):
            yield None
            continue
        words = val.lower()
        laugh = bool(LAUGH.search(words))
        cues = [
            bool(re.search(expr, words))
            for expr in (
                r"\b(?:yeah|right|exactly|okay)\b",
                r"\b(?:joke|funny|weird|silly)\b",
                r"\b(?:sure|agree|fine)\b",
                r"\b(?:seriously|actually|sorry|ridiculous)\b",
                r"\b(?:um|uh|maybe|guess)\b|\?",
            )
        ]
        delay = float(starts[j] - b)
        yield [
            int(laugh),
            *map(int, cues),
            float(b - a),
            delay,
            float(delay < 0),
            float(0 <= delay <= 1),
        ]


def describe(root, check):
    assert not lane.read(root / "results/TP277-cal.json")["result"]["passed"]
    assert lane.read(root / "results/TP280-cal.json")["result"]["passed"]
    base, records, ids = roster(root, check)
    groups = defaultdict(list)
    skip = Counter()
    table = root / "timing"
    table.mkdir(exist_ok=True)
    folder = Path(__file__).resolve().parent.parent
    for i, r in enumerate(records):
        _, group, spans = ids[r["key"]]
        if not spans:
            continue
        check()
        path = table / f"{i:05d}.json"
        if not path.exists():
            text = read_file(base, r["files"]["transcript"])
            other = merge(intervals(read_file(base, r["other"])))
            saved = list(clocks(text, other))
            lane.write(
                path,
                {"rows": saved, "index": INDEX, "operator": lane.pin(Path(__file__))},
            )
        d = lane.read(path)
        assert d["index"] == INDEX and d["operator"] == lane.pin(Path(__file__))
        for row in d["rows"]:
            if row is None:
                skip["censored"] += 1
            else:
                groups[group].append(row)
        if i % 10 == 0:
            lane.write(
                folder / "progress.json",
                {"unit": "TP280-laughter-pragmatics", "sideIndex": i},
            )
    blocks = []
    for group, rows in sorted(groups.items()):
        a = np.asarray(rows)
        slices = [a[:, 0] == 0, a[:, 0] == 1] + [
            (a[:, 0] == 1) & (a[:, j] == 1) for j in range(1, 6)
        ]
        blocks.append([[int(v.sum()), *a[v, -2:].sum(0)] for v in slices])
    v = np.array(blocks)
    assert len(v) >= 11 and np.isfinite(v).all()
    f = root / "timing-summary.json"
    lane.write(f, v.tolist())
    n = len(v)
    rng = np.random.default_rng(seed("TP280-laughter-pragmatics:components:0"))
    samples = np.einsum("ig,gjk->ijk", rng.multinomial(n, np.ones(n) / n, size=2000), v)
    total = v.sum(0)
    summary = []
    for j, row in enumerate(total):
        count = int(np.sum(v[:, j, 0] > 0))
        item = {"n": int(row[0]), "groups": count}
        if count >= 11:
            trials = samples[:, j]
            assert trials[:, 0].min() > 0
            rates = trials[:, 1:] / trials[:, :1]
            item["rates"] = np.vstack(
                [row[1:] / row[0], np.quantile(rates, [0.025, 0.975], axis=0)]
            ).T.tolist()
        summary.append(item)
    return {
        "sources": n,
        "categories": summary,
        "censored": skip["censored"],
        "primary": False,
        "supervised": False,
        "pin": lane.pin(f),
    }


def run(root, name, check):
    return {
        "TP280-bind": bind,
        "TP280-cal": calibration,
        "TP280-laughter-pragmatics": describe,
    }[name](root, check)
