"""TP191. Recompute deciles and overlap inside every whole-writer draw."""
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from w39_leg40 import write

WORDS = ("anxious", "apprehensive", "sad", "disappointed", "lonely", "afraid", "terrified")
SIZES = (774, 608, 857, 770, 814, 797, 782)
WRITERS = (247, 273, 241, 259, 251, 244, 246)
GROUP = np.array([0, 0, 1, 1, 1, 2, 2])
CELLS = (0., .1, .2, .3)


def synthetic(effect, seed):
    """Seven measured word counts. The other 25 labels form a balanced reference."""
    rng = np.random.default_rng(seed)
    people = []
    for n, m in zip(SIZES, WRITERS, strict=True):
        pool = rng.choice(810, m, replace=False)
        people.extend(np.r_[pool, rng.choice(pool, n-m)])
    other = 24850-sum(SIZES)
    people = np.r_[people, np.arange(810), rng.integers(810, size=other-810)]
    labels = np.r_[np.repeat(np.arange(7), SIZES), 7+np.arange(other)%25]
    group = GROUP[labels[:sum(SIZES)]]
    offset = np.r_[group, np.ones(other)]
    length = rng.normal(size=24850) + .25*offset
    pleasant = rng.normal(size=24850) - .25*offset
    tags = np.column_stack((length, pleasant)) @ rng.normal(size=(2, 19))
    tags += rng.normal(size=tags.shape)
    tags[np.isin(labels, [0, 1, 5, 6])] += effect*rng.normal(size=19)
    return tags, labels, people, length, pleasant


def decile(x, order, mass):
    """Equivalent to quantile on an expanded integer-weight sample, including ties."""
    end = np.cumsum(mass[order])
    at = (end[-1]-1)*(np.arange(1, 10)/10)
    lo = np.floor(at).astype(int)
    lower = x[order[np.searchsorted(end, lo, side="right")]]
    upper = x[order[np.searchsorted(end, np.ceil(at).astype(int), side="right")]]
    cuts = lower + (upper-lower)*(at-lo)
    return np.searchsorted(cuts, x, side="left")


def rematch(u, v, order, group, mass):
    cell = 10*decile(u, order[0], mass) + decile(v, order[1], mass)
    counts = np.bincount(cell*3+group, weights=mass, minlength=300).reshape(100, 3)
    denom = counts[cell, group]
    weights = mass*counts.min(axis=1)[cell]/np.maximum(1, denom)
    kept = np.bincount(group, weights=mass*(weights > 0), minlength=3)
    return weights, kept / np.bincount(group, weights=mass, minlength=3)


def likeness(total, squared):
    """Original TP55 normalization across all 32 word means. Three equal-word profiles."""
    count = total[:, 0]
    if np.any(count <= 0):
        raise ValueError("Missing word profile")
    avg = total[:, 1:] / count[:, None]
    sd = np.sqrt(squared/count.sum() - (total[:, 1:].sum(0)/count.sum())**2)
    profiles = (avg[:7]-avg.mean(axis=0))/sd
    z = np.stack([profiles[GROUP == i].mean(axis=0) for i in range(3)])
    z -= z.mean(axis=1, keepdims=True)
    z /= np.linalg.norm(z, axis=1, keepdims=True)
    a, b = z[1:] @ z[0]
    return np.array([a, b, a-b])


def panel(tags, labels, writer, length, pleasant, check, draws=2000):
    n = len(labels)
    if tags.shape != (n, 19) or not np.isfinite(tags).all() or set(labels) != set(range(32)):
        raise ValueError("Expected all 32 labels and 19 finite tags")
    _, person = np.unique(writer, return_inverse=True)
    m = int(person.max())+1
    inside = labels < 7
    ref = ~inside
    a = np.zeros((m, 32, 20))
    np.add.at(a, (person[ref], labels[ref]), np.column_stack((np.ones(ref.sum()), tags[ref])))
    squares = np.zeros((m, 19))
    np.add.at(squares, person[ref], tags[ref]**2)
    w = person[inside]
    u, v = length[inside], pleasant[inside]
    order = np.argsort(u), np.argsort(v)
    group = GROUP[labels[inside]]
    packed = np.column_stack((np.ones(len(w)), tags[inside]))
    tag_sq = tags[inside]**2
    indices = [np.flatnonzero(labels[inside] == i) for i in range(7)]
    rng = np.random.default_rng(0)
    scores = []
    for start in range(0, draws+1, 32):
        check()
        num = min(32, draws+1-start)
        sample = rng.integers(m, size=(num, m)) + m*np.arange(num)[:, None]
        counts = np.bincount(sample.ravel(), minlength=num*m).reshape(num, m)
        if start == 0:
            counts[0] = 1
        total = (counts @ a.reshape(m, -1)).reshape(num, 32, 20)
        sq = counts @ squares
        for multiplicity, table, s in zip(counts, total, sq, strict=True):
            mass, share = rematch(u, v, order, group, multiplicity[w])
            if not scores:
                retained = share.tolist()
            for i, ix in enumerate(indices):
                table[i] = mass[ix] @ packed[ix]
            scores.append(likeness(table, s + mass @ tag_sq))
    if not np.isfinite(scores).all():
        raise ValueError("Undefined matched profile")
    lo, hi = np.quantile(scores[1:], [.025, .975], axis=0)
    return dict(retained=retained, estimate=scores[0].tolist(), lo=lo.tolist(), hi=hi.tolist())


def summary(rows):
    if len(rows) != 80 or {(z["effect"], z["rep"]) for z in rows} != {
            (k, i) for k in CELLS for i in range(20)}:
        raise ValueError("Incomplete matching calibration")
    margin = max(0., float(np.quantile([-z["estimate"][2] for z in rows if not z["effect"]], .95)))
    hits = {str(k): sum(min(z["retained"]) >= .5 and z["hi"][2] < -margin
                        for z in rows if z["effect"] == k) for k in CELLS}
    smallest = next((k for k in CELLS[1:] if hits[str(k)] >= 16), None)
    return dict(margin=margin, hits=hits, smallest=smallest,
                passed=hits["0.0"] < 2 and smallest is not None)


def calibrate(dest, check):
    start = time.monotonic()
    code = lane.pin(Path(__file__))
    rows = []
    for i, effect in enumerate(CELLS):
        for rep in range(20):
            check()
            seed = 20*i+rep
            path = dest/"match-worlds"/f"{seed:02d}.json"
            binding = dict(effect=effect, seed=seed, rep=rep, code=code)
            if path.is_file():
                row = lane.read(path)
                if any(row[k] != z for k, z in binding.items()):
                    raise ValueError("Different matching checkpoint")
            else:
                row = dict(binding, **panel(*synthetic(effect, seed), check))
                write(path, row)
            rows.append(row)
    return dict(table=rows, **summary(rows), draws=2000, writers=810, reports=24850, tags=19,
                counts=list(SIZES), writerCounts=list(WRITERS), seconds=time.monotonic()-start,
                limit="Synthetic profiles only. Preserve seven word and writer counts. Approximate overlap with random writer pools and balance the other 25 reference labels. A shared direction is measured in added tag noise units.")

