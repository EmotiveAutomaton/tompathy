"""TP187. Fixed cross-fitted corners, paired within-feeling partial ranks."""
import time

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_week42_r44_bind import EVENTS
from w39_week42_r44_builds import corners, partial_links

CELLS = ("matter", "radius", .1, .2, .3)


def rank_plan(x):
    plan = []
    for col in x.T:
        order = np.argsort(col, kind="stable")
        start = np.r_[0, 1 + np.flatnonzero(np.diff(col[order]))]
        plan.append((order, start, np.argsort(order), np.diff(np.r_[start, len(col)])))
    return plan


def links(plan, weights):
    """Exactly midrank repeated rows without materializing their expanded copies."""
    n = weights.sum(axis=1)
    if (n < 5).any():
        raise ValueError("Too few rows in a feeling")
    ranks = np.empty((*weights.shape, 4))
    for j, (order, start, inverse, times) in enumerate(plan):
        counts = np.add.reduceat(weights[:, order], start, axis=1)
        middle = counts.cumsum(axis=1) - (counts + n[:, None]) / 2
        ranks[:, :, j] = np.repeat(middle, times, axis=1)[:, inverse]
    cross = ranks.transpose(0, 2, 1) @ (ranks * weights[:, :, None])
    precision = np.linalg.inv(cross)
    scale = np.sqrt(precision[:, 0, :1] * precision[:, (1, 2), (1, 2)])
    result = -precision[:, 0, 1:3] / scale
    if not np.isfinite(result).all():
        raise ValueError("Undefined partial rank")
    return result


def intervals(x, f, writer, check, draws=2000):
    _, idx = np.unique(writer, return_inverse=True)
    people = int(idx.max()) + 1
    strata = [(idx[f == k], rank_plan(x[f == k])) for k in np.unique(f)]
    rng = np.random.default_rng(0)
    boot = []
    for i in range(0, draws, 64):
        check()
        size = min(draws-i, 64)
        which = rng.integers(people, size=(size, people)) + people*np.arange(size)[:, None]
        counts = np.bincount(which.ravel(), minlength=size*people).reshape(size, people)
        total = np.zeros((size, 2))
        for columns, plan in strata:
            weights = counts[:, columns]
            total += links(plan, weights) * weights.sum(1)[:, None]
        boot.extend(total / counts[:, idx].sum(1)[:, None])
    est = partial_links(x, f)
    lo, hi = np.quantile(boot, [.025, .975], axis=0)
    return {k: dict(est=float(est[i]), lo=float(lo[i]), hi=float(hi[i]))
            for i, k in enumerate(("own", "other"))}


def world(f, writer, kind, seed):
    """Choose a slope on design noise, then generate a fresh, untuned outcome."""
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(len(f), 20)) + rng.normal(size=(len(np.unique(f)), 20))[f]
    near = corners(x, f, writer)
    matter = near[:, 0] + rng.normal(size=len(x))
    design = rng.normal(size=len(x))
    if kind == "matter":
        mean = matter
    elif kind == "radius":
        mean = np.linalg.norm(x - x.mean(axis=0), axis=1)
    else:
        lo, hi = -2., 2.
        for _ in range(18):
            slope = (lo + hi)/2
            trial = np.column_stack((design + slope*near[:, 0], near, matter))
            if partial_links(trial, f)[0] < float(kind):
                lo = slope
            else:
                hi = slope
        mean = slope*near[:, 0]
    return np.column_stack((mean + rng.normal(size=len(f)), near, matter))


def summarize(rows):
    if len(rows) != 100 or {(x["cell"], x["rep"]) for x in rows} != {
            (str(k), i) for k in CELLS for i in range(20)}:
        raise ValueError("Incomplete gradient controls")
    groups = {str(k): [x for x in rows if x["cell"] == str(k)] for k in CELLS}
    margin = max(0., *(float(np.quantile([x["own"]["est"] for x in groups[k]], .95))
                        for k in ("matter", "radius")))
    hits = {k: sum(x["own"]["lo"] > 0 and x["own"]["est"] > margin
                   and x["other"]["est"] < margin for x in val)
            for k, val in groups.items()}
    smallest = next((k for k in CELLS[2:] if hits[str(k)] >= 16), None)
    return dict(margin=margin, hits=hits, smallest=smallest,
                passed=smallest is not None and max(hits["matter"], hits["radius"]) < 2)


def calibrate(week, dest, check):
    start = time.monotonic()
    path = week/"copies/events.npz"
    require_pin(path, EVENTS)
    with np.load(path, allow_pickle=False) as data:
        writer = data["writer"]
        labels, f = np.unique(data["emotion"], return_inverse=True)
    if (len(writer), len(np.unique(writer)), len(labels)) != (6600, 2379, 13):
        raise ValueError("Event roster changed")
    from pathlib import Path
    code = lane.pin(Path(__file__))
    rows = []
    for j, cell in enumerate(CELLS):
        for i in range(20):
            check()
            out = dest/"gradient-worlds"/f"{j}-{i:02d}.json"
            binding = dict(cell=str(cell), rep=i, source=EVENTS, code=code, seed=j*20+i)
            if out.is_file():
                record = lane.read(out)
                if any(record[k] != val for k, val in binding.items()):
                    raise ValueError("Different gradient checkpoint")
            else:
                x = world(f, writer, cell, binding["seed"])
                record = dict(binding, **intervals(x, f, writer, check))
                write(out, record)
            rows.append(record)
    return dict(source=EVENTS, writers=2379, events=6600, feelings=13, draws=2000,
                table=rows, seconds=time.monotonic()-start, **summarize(rows),
                limit="Independent synthetic intensity outcomes only. The margin is the larger 95th percentile across the two nulls, bounded below by zero.")

