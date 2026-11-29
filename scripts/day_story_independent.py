"""Independent calculation of the two recalled-story tables from their saved inputs."""

import hashlib
import sys
from itertools import groupby

import numpy as np

JOB = "TP65-76-independent-b"


def writer_weights(n):
    # Sort writer keys before calling. Each draw resamples n entire writers.
    rng = np.random.default_rng(23)
    yield np.ones(n, dtype=int)
    yield from rng.multinomial(n, np.full(n, 1 / n), size=2000)


def summarize(point, sample):
    finite = np.array(sample)[np.isfinite(sample)]
    interval = np.percentile(finite, [2.5, 97.5]) if len(finite) else None
    result = {"value": float(point) if np.isfinite(point) else None,
              "validDraws": len(finite), "interval": None if interval is None else interval.tolist()}
    if len(finite) > 1:
        se = float(finite.std(ddof=1))
        result.update(standardError=se, nearBar=bool(np.min(np.abs(interval)) <= se),
                      pAboveBar=(1 + np.count_nonzero(finite >= 2 * point)) / (1 + len(finite)))
    return result


def timing(data, check):
    labels, y, story, author, time = data
    outputs = ("SEEKING", "PLAY", "LUST", "CARE", "SADNESS", "RAGE", "FEAR", "DISGUST", "SHAME", "PRIDE")
    pairs = (("changeMinusNeither", [1, 2], 0), ("aheadMinusNeither", [1], 0),
             ("landedMinusNeither", [2], 0), ("aheadMinusLanded", [1], 2))
    n = len(np.unique(author))
    weights = np.array(list(writer_weights(n)))
    result = {}
    for name, target, ref in pairs:
        selected = np.flatnonzero(np.isin(labels, [*target, ref]))
        # Cross products for a two-predictor within-story regression, by writer.
        blocks = np.zeros((n, 2, 2 + len(outputs)))
        mixed = []
        for sid, ix in groupby(selected, key=lambda i: story[i]):
            idx = np.fromiter(ix, dtype=int)
            design = np.column_stack((labels[idx] != ref, time[idx])).astype(float)
            if np.ptp(design[:, 0]) > 0:
                mixed.append(sid)
            design -= design.mean(axis=0)
            responses = y[idx] - y[idx].mean(axis=0)
            blocks[author[sid]] += design.T @ np.column_stack((design, responses))
        packed = weights @ blocks.reshape(n, -1)
        slopes = []
        for i, matrix in enumerate(packed.reshape(-1, 2, 2 + len(outputs))):
            if i % 100 == 0:
                check()
            gram = matrix[:, :2]
            slopes.append(np.linalg.solve(gram, matrix[:, 2:])[0])
        series = np.stack(slopes)
        result[name] = {"sentences": len(selected), "stories": len(np.unique(story[selected])),
                        "storiesWithBoth": len(mixed), "writersWithBoth": len(np.unique(author[mixed])),
                        "outputs": {k: summarize(series[0, j], series[1:, j]) for j, k in enumerate(outputs)}}
    return result


def correlation(x, y):
    def centered_ranks(values):
        levels, counts = np.unique(values, return_counts=True)
        right = np.cumsum(counts)
        # Midpoint of each occupied rank interval, centred on the whole panel.
        return (right - (counts - 1) / 2 - (len(values) + 1) / 2)[np.searchsorted(levels, values)]

    a, b = centered_ranks(x), centered_ranks(y)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def openness_inputs(day, check):
    from day_topic_spark import bound
    from word_table_lane import read

    root = day / "archive-b/jobs/Q30"
    raw = read(bound(root / "receipt.json", "50ee468762c6507745ef66e0a99808ad832775f01078096ef88d9a0f8da0f4e1"))
    prior = day / "TP76-openness-a"
    complete = read(bound(prior / "receipt.json", "c7e3d2bbaf6c2ad67b0971559c32f5ca7c132ab1f42127fbdee79b2b8c692da1"))
    census = read(bound(prior / "census.json", complete["result"]["files"]["census.json"]))
    stories = read(bound(root / "stories.json", raw["artifacts"]["stories.json"]))
    sizes = np.array([s["n"] for s in stories])
    # Stack only the current 100-row block; accumulated rows are story means.
    mean = np.zeros((len(stories), 770))
    starts = np.r_[0, np.cumsum(sizes)]
    digest = hashlib.sha256()
    for i in range(0, starts[-1], 100):
        check()
        file = f"from-{i:06d}.npz"
        path = prior / "need-blocks" / file
        digest.update(file.encode() + hashlib.sha256(path.read_bytes()).digest())
        orig = "frozen/" + file
        with (np.load(path, allow_pickle=False) as a,
              np.load(bound(root / orig, raw["artifacts"][orig]), allow_pickle=False) as b):
            if a["order"].item() != hashlib.sha256("".join(b["id"].tolist()).encode()).hexdigest():
                raise ValueError("Recovered vector order differs")
            probs = np.column_stack((b["tags"][:, 5], b["ten"][:, 0]))
            values = np.column_stack((np.log(probs / (1-probs)), a["x"], b["x"]))
        j = np.searchsorted(starts[1:], np.arange(i, i + len(values)), side="right")
        for sid in np.unique(j):
            mean[sid] += values[j == sid].sum(axis=0) / sizes[sid]
    if digest.hexdigest() != census["privateManifest"]:
        raise ValueError("Changed private vector manifest")
    people = {}
    for i, s in enumerate(stories):
        people.setdefault(s["writer"], []).append(i)
    x, y = [], []
    for key in sorted(people):
        idx = people[key]
        ratings = {stories[i]["openness"] for i in idx}
        if len(ratings) == 1 and np.isfinite(next(iter(ratings))):
            y.append(ratings.pop())
            x.append(mean[idx].mean(axis=0))
    if len(y) != census["eligible"]:
        raise ValueError("Writer inclusion differs")
    week = day.parent / "week-20261122"
    cfg = read(bound(week / "registration.json", "22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9"))
    models = week / "models"
    with np.load(bound(models / "tags.npz", cfg["models"]["tags.npz"]), allow_pickle=False) as f:
        tag = f["weights"][5].astype(float)
    with np.load(bound(models / "channels.npz", cfg["models"]["channels.npz"]), allow_pickle=False) as f:
        seek = f["parameters"][:-1, f["active"].tolist().index(0)].astype(float)
    return np.asarray(y), np.stack(x), (tag, seek)


def openness(ratings, x, heads, check):
    outputs = ("curiosity", "SEEKING")
    sample = []
    for i, counts in enumerate(writer_weights(len(ratings))):
        if i % 50 == 0:
            check()
        ix = np.repeat(np.arange(len(ratings)), counts)
        sample.append([correlation(x[ix, j], ratings[ix]) for j in range(2)])
    v = np.asarray(sample)
    result = {"trained": {k: summarize(v[0, j], v[1:, j]) for j, k in enumerate(outputs)}, "bands": {}}
    for mode in ("iso", "rot"):
        null = np.zeros((1000, 2))
        for i in range(1000):
            if i % 8 == 0:
                check()
            for j, key in enumerate(outputs):
                salt = hashlib.sha256(f"TP76:{key}:{mode}:{i}".encode()).digest()[:8]
                rng = np.random.default_rng(int.from_bytes(salt, "big"))
                if mode == "iso":
                    direction = rng.standard_normal(384)
                    direction /= np.linalg.norm(direction)
                else:
                    q, r = np.linalg.qr(rng.standard_normal((384, 384)))
                    direction = (heads[j] @ q) * np.sign(np.diag(r))
                start = 2 + j * 384
                null[i, j] = abs(correlation(x[:, start:start+384] @ direction, ratings))
        result["bands"][mode] = {"sets": 1000, "family95": float(np.percentile(null.max(axis=1), 95)),
                                 "cell975": float(np.percentile(null, 97.5)),
                                 "percentiles": {k: float(np.mean(null[:, j] <= abs(v[0, j]))) for j, k in enumerate(outputs)}}
    return result


def run(check):
    from day_story_timing import prepare  # Input verification/decoding only.
    from day_topic_spark import DAY
    from word_table_lane import pin, write

    out = DAY / (JOB + "-a")

    def guard():
        check()
        if any((DAY / q / "STOP").exists() for q in ("archive", "archive-b")):
            raise RuntimeError("Source STOP")

    write(out / "timing.json", timing(prepare(guard), guard))
    write(out / "openness.json", openness(*openness_inputs(DAY, guard), guard))
    return {"Q30": "50ee468762c6507745ef66e0a99808ad832775f01078096ef88d9a0f8da0f4e1",
            "files": {f: pin(out / f) for f in ("timing.json", "openness.json")}}


if __name__ == "__main__":
    from day_story_order import main

    sys.exit(main(JOB, run, __file__))
