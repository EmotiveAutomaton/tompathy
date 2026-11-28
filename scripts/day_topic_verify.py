"""Second TP80 calculation on projected author halves and independently normalized group scores."""

import numpy as np


def repeats(pair, directions):
    # Direct Pearson correlation across the two held halves for each projection.
    x, y = (half @ directions.T for half in pair)
    x = x - np.mean(x, axis=0)
    y = y - np.mean(y, axis=0)
    return np.sum(x * y, axis=0) / np.sqrt(
        np.sum(x * x, axis=0) * np.sum(y * y, axis=0)
    )


def slope(x, y):
    design = np.column_stack((np.ones(len(x)), x))
    return float(np.linalg.lstsq(design, y, rcond=None)[0][1])


def winners(halves, cov, directions, groups):
    ans = []
    for half in halves:
        values = half @ directions.T
        sd = np.sqrt(np.sum((directions @ cov) * directions, axis=1))
        scores = np.column_stack(
            [np.mean(values[:, g] / sd[g], axis=1) for g in groups]
        )
        tie = (scores == scores.max(1)[:, None]).astype(float)
        ans.append(tie / tie.sum(1)[:, None])
    return np.stack(ans)


def highest(pair, weights):
    p = weights / weights.sum(axis=-1, keepdims=True)
    left, right = pair
    win = np.einsum("ij,ij->i", left, right)
    actual = p @ win
    chance = np.sum((p @ left) * (p @ right), axis=-1)
    return np.stack((actual, chance, actual - chance), axis=-1)


def rank_rows(values, trained):
    levels = np.quantile(values, [0.025, 0.5, 0.975])
    return {
        "low": float(levels[0]),
        "median": float(levels[1]),
        "high": float(levels[2]),
        "trainedPercentile": float(
            100
            * (
                np.count_nonzero(values < trained)
                + 0.5 * np.count_nonzero(values == trained)
            )
            / len(values)
        ),
        "position": "inside"
        if levels[0] <= trained <= levels[2]
        else "above"
        if trained > levels[2]
        else "below",
    }


def decision(slope_value, band, fraction):
    if slope_value < 0.90:
        return "no verdict", "no verdict"
    if band["position"] != "above":
        return "inside or below", "miss"
    return "above", "supported" if fraction < 0.5 else "miss"


def rebuild(
    out,
    check,
    source,
    panels,
    clusters,
    offset,
    weight,
    raw_lead,
    sets,
    saved_blocks=None,
):
    import hashlib

    from week_need_losses import GROUPS, TAGS
    from word_table_lane import pin, write

    def random(label):
        key = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "big")
        return np.random.default_rng(key)

    group = [
        np.array([TAGS.index(t) for t in terms])
        for name, terms in GROUPS.items()
        if name != "unplaced"
    ]
    tags = ["acceptance" if key == "belonging" else key for key in TAGS]
    primary = panels["100"]
    count = primary["datedCount"]
    centre = primary["datedSum"] / count
    covariance = (primary["datedGram"] - np.outer(primary["datedSum"], centre)) / count
    dates = np.stack([primary["date0"], primary["date1"]]) - centre
    equal = np.ones(dates.shape[1])
    actual = winners(dates, covariance, weight, group)
    point = highest(actual, equal)
    sampler = np.random.default_rng(23)
    probabilities = np.full(len(equal), 1 / len(equal))
    draws = []
    for _ in range(40):
        check()
        sample = sampler.multinomial(len(equal), probabilities, size=50)
        draws.extend(highest(actual, sample))
    lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
    ordered = ("100", "30", "300")
    halves = {k: (panels[k]["worry0"], panels[k]["worry1"]) for k in ordered}
    medians = {k: [] for k in ordered}
    topnull = []
    for start in range(0, sets, 25):
        if saved_blocks is not None and start in saved_blocks:
            check()
            block = saved_blocks[start]
            for column, k in enumerate(ordered):
                medians[k].extend(block[:, column])
            topnull.extend(block[:, len(ordered) :])
            continue
        shard = []
        for i in range(start, min(start + 25, sets)):
            check()
            q, r = np.linalg.qr(
                random("TP61:rot:" + str(i)).normal(
                    size=(weight.shape[1], weight.shape[1])
                )
            )
            rotation = weight @ (q * np.sign(r.diagonal()))
            labels = random("TP61:groups:rot:" + str(i)).permutation(len(tags))
            ends = np.cumsum([len(g) for g in group])
            allocated = [
                labels[a:b] for a, b in zip([0, *ends[:-1]], ends, strict=True)
            ]
            high = highest(winners(dates, covariance, rotation, allocated), equal)
            topnull.append(high)
            row = []
            for k in ordered:
                value = float(np.percentile(repeats(halves[k], rotation), 50))
                medians[k].append(value)
                row.append(value)
            shard.append([*row, *high])
        path = out / f"rot-b-{start:04d}.npz"
        with path.open("xb") as f:
            np.savez_compressed(f, rows=np.asarray(shard))
        write(
            out / "progress.json",
            {
                "build": "b",
                "completedRotations": start + len(shard),
                "latest": path.name,
                "latestPin": pin(path),
            },
        )
    if not np.isfinite(topnull).all():
        raise ValueError("Nonfinite highest-group reference")
    highest_rows = {}
    for i, key in enumerate(["paired", "dealt", "difference"]):
        highest_rows[key] = {
            "value": float(point[i]),
            "interval": [float(lo[i]), float(hi[i])],
            "validDraws": len(draws),
            "rotatedBand": rank_rows(np.array(topnull)[:, i], point[i]),
        }
    settings = {}
    for k in ordered:
        tab = panels[k]
        cor = repeats(halves[k], weight)
        fitted = float(np.quantile(cor, 0.5))
        refs = np.asarray(medians[k])
        if not np.isfinite(refs).all():
            raise ValueError("Nonfinite repeat reference")
        reference = rank_rows(refs, fitted)
        gain = fitted - reference["median"]
        fraction = gain / raw_lead
        beta = slope(offset, tab["projection"])
        call, additional = (
            decision(beta, reference, fraction)
            if k == "100"
            else ("sensitivity", "sensitivity")
        )
        n = source["openingOccurrences"]
        avg = tab["tagSum"] / n
        std = np.sqrt(np.maximum(0, (tab["tagSumSquares"] - tab["tagSum"] * avg) / n))
        settings[k] = {
            "trainedMedian": fitted,
            "individualRepeat": dict(zip(tags, cor.tolist(), strict=True)),
            "rotatedBand": reference,
            "lead": gain,
            "rawLead": raw_lead,
            "fractionOfRawLead": fraction,
            "survivorSlope": beta,
            "verdict": call,
            "analyst": additional,
            "clusters": clusters[k],
            "tagMeans": dict(zip(tags, avg.tolist(), strict=True)),
            "tagSD": dict(zip(tags, std.tolist(), strict=True)),
            "pAboveRotation": float(
                (1 + np.count_nonzero(refs >= fitted)) / (1 + len(refs))
            ),
        }
    return {
        "settings": settings,
        "highestGroup": highest_rows,
        "rotations": sets,
        "highestWriterDraws": len(draws),
    }
