"""Apply the TP65 within-report timing operator to the saved recalled-story panel."""

import hashlib
import json
import sys

import numpy as np

import day_story_order as source
from day_order_math import draws, estimate

JOB = "TP65-stories"
NAMES = ("SEEKING", "PLAY", "LUST", "CARE", "SADNESS", "RAGE", "FEAR", "DISGUST", "SHAME", "PRIDE")
CLASSES = ("none", "ahead", "already", "ongoing")
PAIRS = {"changeMinusNeither": ((1, 2), (0,)), "aheadMinusNeither": ((1,), (0,)),
         "landedMinusNeither": ((2,), (0,)), "aheadMinusLanded": ((1,), (2,))}


def prepare(check):
    from tp31_teacher import valid_label

    root = source.host.DAY / "archive-b/jobs/Q30"
    rec = source.lane.read(source.host.bound(root / "receipt.json", source.SOURCE))
    read, bound = source.lane.read, source.host.bound
    rel = read(root / "released.json")
    if (read(root / "complete.json") != {"sourceReceiptPin": source.SOURCE}
            or rel["owner"] != rec["owner"] or rel["exitCode"] or not all(
                rel[k] for k in ("nativeExited", "childWaited", "sharedLeaseReacquired"))
            or rec["result"]["sourcePin"] != source.ARCHIVE or rec["owner"]["registration"] != source.REG):
        raise ValueError("Different original Q30 source or release")
    pins = rec["artifacts"]
    stories = read(bound(root / "stories.json", pins["stories.json"]))
    people, writers = np.unique([s["writer"] for s in stories], return_inverse=True)
    lengths = np.asarray([s["n"] for s in stories])
    ids = [s["id"] for s in stories]
    parent = np.repeat(np.arange(len(stories)), lengths)
    pos = np.arange(len(parent)) - np.repeat(np.cumsum(lengths) - lengths, lengths)
    arm = rec["result"]["sentence"]
    protocol = read(bound(root / "sentence/protocol.json", arm["protocolPin"]))
    if ((len(stories), len(set(ids)), len(people), len(parent), arm["valid"], protocol["width"])
            != (2779, 2779, 2662, 49395, 49395, 1) or np.any(lengths < 1)):
        raise ValueError("Sentence roster differs")
    keys = [hashlib.sha256(f"{ids[p]}:{j}".encode()).hexdigest() for p, j in zip(parent, pos, strict=True)]
    if hashlib.sha256("\n".join(keys).encode()).hexdigest() != arm["inputPin"] or protocol["inputPin"] != arm["inputPin"]:
        raise ValueError("Reader sentence order differs")
    y = np.empty((len(keys), len(NAMES)))
    labels = np.empty(len(keys), dtype=np.int8)
    for start in range(0, len(keys), 100):
        check()
        stop = min(start + 100, len(keys))
        name = f"frozen/from-{start:06d}.npz"
        with np.load(bound(root / name, pins[name]), allow_pickle=False) as batch:
            if (batch["id"].tolist() != keys[start:stop] or not np.array_equal(batch["position"], pos[start:stop])
                    or batch["story"].tolist() != [ids[p] for p in parent[start:stop]]):
                raise ValueError("Frozen channel and reader orders differ")
            y[start:stop] = batch["ten"]
        for i in range(start, stop):
            name = f"sentence/from-{i:06d}.json"
            [row] = read(bound(root / name, pins[name]))
            label = valid_label(row["values"])
            if row["id"] != keys[i] or label is None or label != json.loads(row["response"]):
                raise ValueError("Invalid original sentence answer")
            labels[i] = CLASSES.index(label["when"])
    if not np.all(np.isfinite(y) & (y >= 0) & (y <= 1)):
        raise ValueError("Invalid frozen score")
    return labels, y, parent, writers, pos / np.maximum(lengths[parent] - 1, 1)


def moments_a(x, t, y, parent, who, n):
    data = np.column_stack((x, t, y))
    totals = np.zeros((parent.max() + 1, data.shape[1]))
    np.add.at(totals, parent, data)
    data -= totals[parent] / np.bincount(parent)[parent, None]
    x, t, y = data[:, 0], data[:, 1], data[:, 2:]
    sums = np.zeros((n, 3 + 2 * y.shape[1]))
    np.add.at(sums, who[parent], np.column_stack((x*x, x*t, t*t, x[:, None]*y, t[:, None]*y)))
    return sums


def moments_b(x, t, y, parent, who, n):
    sums = np.zeros((n, 3 + 2 * y.shape[1]))
    boundaries = np.r_[0, np.flatnonzero(np.diff(parent)) + 1, len(parent)]
    for first, last in zip(boundaries[:-1], boundaries[1:], strict=True):
        predictors = np.column_stack((x[first:last], t[first:last]))
        responses = y[first:last]
        counts = predictors.sum(axis=0)
        xx = predictors.T @ predictors - np.outer(counts, counts) / len(responses)
        xy = predictors.T @ responses - np.outer(counts, responses.mean(axis=0))
        sums[who[parent[first]]] += np.r_[xx[0, 0], xx[0, 1], xx[1, 1], xy.ravel()]
    return sums


def compare(method, data, weights, check):
    labels, scores, parent, writers, places = data
    result = {}
    for name, (yes, no) in PAIRS.items():
        take = np.isin(labels, yes + no)
        p = parent[take]
        if not len(p):
            result[name] = {"sentences": 0, "storiesWithBoth": 0, "outputs": {}}
            continue
        x = np.isin(labels[take], yes).astype(float)
        counts = np.bincount(p)
        positives = np.bincount(p, weights=x)
        mixed = np.flatnonzero((positives > 0) & (positives < counts))
        per = method(x, places[take], scores[take], p, writers, weights.shape[1])
        slopes = []
        k = len(NAMES)
        for w in np.array_split(weights, 40):
            check()
            m = w @ per
            xx, xt, tt = m[:, :3].T
            xy, ty = m[:, 3:3+k], m[:, 3+k:]
            adj = np.divide(xt, tt, out=np.zeros_like(xt), where=tt > 1e-12)
            den = xx - xt * adj
            slopes.append(np.divide(xy - adj[:, None]*ty, den[:, None], out=np.full_like(xy, np.nan),
                                    where=(den > 1e-10*np.maximum(1, xx))[:, None]))
        values = np.vstack(slopes)
        result[name] = {"sentences": len(p), "stories": len(np.unique(p)), "storiesWithBoth": len(mixed),
                        "writersWithBoth": len(np.unique(writers[mixed])),
                        "outputs": {ch: estimate(values[:, i]) for i, ch in enumerate(NAMES)}}
    return result


def run(check):
    def guarded():
        check()
        if any((source.host.DAY / p / "STOP").exists() for p in ("archive", "archive-b")):
            raise RuntimeError("Archive queue STOP")
    data = prepare(guarded)
    labels, _, _, people, _ = data
    area = source.host.DAY / (JOB + "-a")
    counts = {k: int(np.sum(labels == i)) for i, k in enumerate(CLASSES)}
    source.lane.write(area / "census.json", {"stories": len(people), "writers": len(set(people)), "classes": counts})
    weights = draws(len(set(people)))
    for tag, method in (("a", moments_a), ("b", moments_b)):
        source.lane.write(area / f"build-{tag}.json", compare(method, data, weights, guarded))
    return {"Q30": source.SOURCE, "files": {f: source.lane.pin(area / f) for f in ("census.json", "build-a.json", "build-b.json")}}


if __name__ == "__main__":
    sys.exit(source.main(JOB, run, __file__))
