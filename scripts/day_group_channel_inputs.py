"""Collect the ten saved opening readings by writer for TP87, preserving repeated openings."""

import gzip
import json
from pathlib import Path

import numpy as np
from rapid_content import Q21
from rapid_head_check import Q20, bound, pin, read
from rapid_worry_repeat import ROOT, ROSTER, WEEK, vector_return
from tompathy_engine.eval.readers.tp30 import CHANNELS
from word_table_lane import write


def transfer(job, expected):
    t = read(WEEK / (job + "-transfer.json"))
    root = Path(t["mirror"])
    r = read(bound(root / "receipt.json", expected))
    if not (
        t["sourceReceiptPin"] == expected
        and t["nativeExited"]
        and t["priorFlockReleased"]
    ):
        raise ValueError("Unverified channel return: " + job)
    return root, r, t["files"]


def roster(check):
    folder, src = vector_return()
    with np.load(
        bound(folder / "author-index.npz", src["files"]["author-index.npz"]),
        allow_pickle=False,
    ) as f:
        names, counts = f["authors"].astype(str), f["all"]
    codes, people, opening = {}, [], []
    seen_authors = 0
    with gzip.open(
        bound(ROOT / "TP61-roster-a/author-order.jsonl.gz", ROSTER),
        "rt",
        encoding="utf8",
    ) as f:
        for row, line in enumerate(f):
            if row % 100 == 0:
                check()
            author, sides = json.loads(line)
            keys = [k for side in sides for k, _, _ in side]
            if author != names[row] or len(keys) != counts[row]:
                raise ValueError("Changed TP61 author order or opening count")
            people.extend([row] * len(keys))
            opening.extend(codes.setdefault(k, len(codes)) for k in keys)
            seen_authors += 1
    if seen_authors != 5428 or sum(counts > 0) != 5426 or len(opening) != 372842:
        raise ValueError("Incomplete original blog cohort")
    return codes, np.asarray(people), np.asarray(opening), counts


def means(values, people, openings, counts):
    mask = counts > 0
    rows = values[openings]
    total = np.zeros((len(counts), values.shape[1]))
    np.add.at(total, people, rows)
    first = total[mask] / counts[mask, None]
    second = np.column_stack(
        [
            np.bincount(people, weights=x, minlength=len(counts))[mask] / counts[mask]
            for x in rows.T
        ]
    )
    if not np.allclose(first, second, rtol=0, atol=1e-12):
        raise ValueError("Independent author means differ")
    return first, second


def restore(out, values, check):
    day = out.parent
    old = day / "TP87-channel-inputs-a"
    plan = read(day / "TP87-channel-inputs-confirm-plan.json")
    if plan["originalPlan"] != pin(day / "TP87-channel-inputs-plan.json"):
        raise ValueError("Original channel join registration differs")
    for name, h in plan["preserved"].items():
        check()
        p = bound(old / name, h)
        if not name.startswith("shards-"):
            continue
        into = out / name
        with into.open("xb") as f:
            f.write(p.read_bytes())
        with np.load(bound(into, h), allow_pickle=False) as f:
            ix = f["positions"]
            v = f["scores"]
            if (
                ix.dtype.kind not in "iu"
                or ix.ndim != 1
                or v.shape != (len(ix), 10)
                or len(set(ix)) != len(ix)
                or np.any((ix < 0) | (ix >= len(values)))
                or not np.isfinite(v).all()
                or np.any((v < 0) | (v > 1))
                or np.isfinite(values[ix]).any()
            ):
                raise ValueError("Invalid or overlapping saved channel shard")
            values[ix] = v
    return read(old / "progress.json")["verifiedShards"]


def run(out, check, continued=False):
    ix, people, openings, counts = roster(check)
    old, r20, m20 = transfer("Q20", Q20)
    new, r21, m21 = transfer("Q21", Q21)
    shards = sorted(r20["vectors"])
    if len(shards) != 10027 or {"blog-pride-" + s for s in shards} != {
        s for s in r21["outputs"] if s.startswith("blog-pride-")
    }:
        raise ValueError("Q20 and Q21 shard rosters differ")
    values = np.full((len(ix), 10), np.nan)
    start_at = restore(out, values, check) if continued else 0
    for start in range(start_at, len(shards), 100):
        positions = []
        batch = []
        for s in shards[start : start + 100]:
            check()
            a, b = "scores-" + s, "blog-pride-" + s
            if r20["outputs"][a] != m20[a] or r21["outputs"][b] != m21[b]:
                raise ValueError("Transfer manifest differs from original receipt")
            with np.load(bound(old / a, m20[a]), allow_pickle=False) as f:
                keys = f["ids"].astype(str)
                take = [i for i, k in enumerate(keys) if k in ix]
                if not take:
                    continue
                nine = f["channels"]
                if nine.shape != (len(keys), 9):
                    raise ValueError("Wrong Q20 reading width")
                with np.load(bound(new / b, m21[b]), allow_pickle=False) as extra:
                    pride = extra["pride"]
                    if pride.shape != (len(keys),):
                        raise ValueError("Different PRIDE shard size")
                    ten = np.column_stack((nine[take], pride[take]))
            dest = np.asarray([ix[keys[i]] for i in take])
            if (
                len(set(dest)) != len(dest)
                or np.isfinite(values[dest]).any()
                or not np.isfinite(ten).all()
                or np.any((ten < 0) | (ten > 1))
            ):
                raise ValueError("Repeated opening or invalid saved score")
            values[dest] = ten
            positions.extend(dest)
            batch.extend(ten)
        block = out / f"shards-{start:05d}.npz"
        with block.open("xb") as f:
            np.savez_compressed(
                f,
                positions=np.asarray(positions, dtype=int),
                scores=np.asarray(batch).reshape(-1, 10),
            )
        write(
            out / "progress.json",
            {
                "verifiedShards": min(start + 100, len(shards)),
                "total": len(shards),
                "latest": block.name,
                "latestPin": pin(block),
            },
        )
    if not np.isfinite(values).all():
        raise ValueError("Unmatched original openings")
    a, b = means(values, people, openings, counts)
    panel = out / "author-channel-means.npz"
    with panel.open("xb") as f:
        np.savez_compressed(f, means=a, count=counts[counts > 0])
    source = {
        "q20": Q20,
        "q21": Q21,
        "roster": ROSTER,
        "shards": len(shards),
        "openingOccurrences": len(openings),
        "uniqueOpenings": len(ix),
        "authors": len(a),
        "channels": [*CHANNELS, "PRIDE"],
        "privateMeansPin": pin(panel),
    }
    write(out / "input.json", source)
    info = []
    for label, data in (("a", a), ("b", b)):
        summary = {
            "authors": len(data),
            "channels": data.shape[1],
            "columnMeans": data.mean(0).tolist(),
        }
        write(out / f"build-{label}.json", summary)
        info.append(summary)
    return source, info
