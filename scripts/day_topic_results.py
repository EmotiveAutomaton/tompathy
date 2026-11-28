"""Original TP61 methods on the topic-held author means, with a separately coded verification."""

import numpy as np
from day_topic_inputs import load
from rapid_highest_need import PLACED, TAGS, allocation, leaders, statistic
from rapid_nulls import heads
from rapid_worry_repeat import distribution, moments, repeats
from tompathy_engine.eval.readers.person_halves import resamples, summary
from word_table_lane import pin, write


def observed_slope(x, y):
    x = x - x.mean()
    return float(x @ (y - y.mean()) / (x @ x))


def decide(slope, position, fraction):
    if slope < 0.90:
        return "no verdict", "no verdict"
    return (
        "above" if position == "above" else "inside or below",
        "supported" if position == "above" and fraction < 0.5 else "miss",
    )


def first(out, check, source, panels, cluster, constants, w, raw_lead, sets):
    groups = [np.asarray([TAGS.index(t) for t in g]) for g in PLACED.values()]
    grams = {k: moments(p["worry0"], p["worry1"]) for k, p in panels.items()}
    dated = panels["100"]
    n = int(dated["datedCount"])
    mean = dated["datedSum"] / n
    cov = dated["datedGram"] / n - np.outer(mean, mean)
    halves = np.stack([dated["date0"] - mean, dated["date1"] - mean])
    equal = np.ones(halves.shape[1])
    pair = leaders(halves, cov, w, groups)
    pt = statistic(pair, equal)
    boot = []
    for batch in np.array_split(resamples(len(equal)), 40):
        check()
        boot.extend(statistic(pair, batch))
    top = {
        key: summary(v, np.array(boot)[:, i])
        for i, (key, v) in enumerate(
            zip(("paired", "dealt", "difference"), pt, strict=True)
        )
    }
    blocks = []
    for start in range(0, sets, 25):
        block = []
        for i in range(start, min(start + 25, sets)):
            check()
            dirs = heads(w, "TP61", "rot", i)
            h = statistic(leaders(halves, cov, dirs, allocation("rot", i)), equal)
            block.append([*(np.median(repeats(g, dirs)) for g in grams.values()), *h])
        arr = np.array(block)
        if not np.isfinite(arr).all():
            raise ValueError("Nonfinite rotated controls")
        path = out / f"rot-a-{start:04d}.npz"
        with path.open("xb") as f:
            np.savez_compressed(f, rows=arr)
        blocks.append(arr)
        write(
            out / "progress.json",
            {
                "build": "a",
                "completedRotations": start + len(arr),
                "latest": path.name,
                "latestPin": pin(path),
            },
        )
    null = np.concatenate(blocks)
    table = {}
    names = ["acceptance" if t == "belonging" else t for t in TAGS]
    for j, (k, p) in enumerate(panels.items()):
        rs = repeats(grams[k], w)
        trained = float(np.median(rs))
        band = distribution(null[:, j], trained)
        slope = observed_slope(constants, p["projection"])
        lead = trained - band["median"]
        frac = lead / raw_lead
        verdict, analyst = (
            decide(slope, band["position"], frac)
            if k == "100"
            else ("sensitivity", "sensitivity")
        )
        mu = p["tagSum"] / source["openingOccurrences"]
        sd = np.sqrt(
            np.maximum(0, p["tagSumSquares"] / source["openingOccurrences"] - mu**2)
        )
        table[k] = {
            "trainedMedian": trained,
            "individualRepeat": dict(zip(names, rs.tolist(), strict=True)),
            "rotatedBand": band,
            "lead": lead,
            "rawLead": raw_lead,
            "fractionOfRawLead": frac,
            "survivorSlope": slope,
            "verdict": verdict,
            "analyst": analyst,
            "clusters": cluster[k],
            "tagMeans": dict(zip(names, mu.tolist(), strict=True)),
            "tagSD": dict(zip(names, sd.tolist(), strict=True)),
            "pAboveRotation": float((1 + (null[:, j] >= trained).sum()) / (sets + 1)),
        }
    for i, key in enumerate(top):
        top[key]["rotatedBand"] = distribution(
            null[:, len(panels) + i], top[key]["value"]
        )
    return {
        "settings": table,
        "highestGroup": top,
        "rotations": sets,
        "highestWriterDraws": 2000,
    }


def run(out, check):
    from day_topic_verify import rebuild

    args = load(check)
    write(out / "input.json", args[0])
    first_result = first(out, check, *args, 1000)
    write(out / "build-a.json", first_result)
    second_result = rebuild(out, check, *args, 1000)
    write(out / "build-b.json", second_result)
    return args[0], [first_result, second_result]
