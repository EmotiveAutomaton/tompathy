"""Independent TP84 description using report-level frequency weights and direct group means."""

import numpy as np
from scipy.linalg import lstsq
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def table(d, check):
    x = d["x"].astype(float)
    heads = d["tags"]
    if "needLabels" in d:
        categories, winners = d["needLabels"], d["needCodes"]
    else:
        logits = x @ heads.T
        categories = sorted(set(TAG_MAP_V2.values()))
        cols = []
        for g in categories:
            ids = [j for j, key in enumerate(TAGS) if TAG_MAP_V2.get(key) == g]
            cols.append(
                np.mean(
                    [
                        (logits[:, j] - np.mean(logits[:, j])) / np.std(logits[:, j])
                        for j in ids
                    ],
                    axis=0,
                )
            )
        values = np.column_stack(cols)
        winners = values.argmax(axis=1)
        highest = np.sort(values, axis=1)[:, -2:]
        winners[(highest[:, 1] - highest[:, 0]) < 0.25] = len(categories)
    h = d["sad"] - heads.T @ lstsq(heads.T, d["sad"], lapack_driver="gelsd")[0]
    if np.linalg.norm(h) <= 1e-12 * np.linalg.norm(d["sad"]):
        h[:] = 0
    series = {"perpendicular": x @ h, "plain": d["plain"]}
    if "intensity" in d:
        series["intensity"] = d["intensity"]
    result = {
        "leaders": {
            g: int((winners == j).sum()) for j, g in enumerate(categories + ["mixed"])
        },
        "outcomes": {},
    }
    num = len(categories)
    who = d["who"]
    for kind, scores in series.items():
        labels = np.unique(d["word"])
        eligible = np.isfinite(scores)
        subsets = [np.flatnonzero(eligible & (d["word"] == word)) for word in labels]

        def diff(freq, subsets=subsets, scores=scores):
            numerator = np.zeros(num)
            total = 0
            for ix in subsets:
                weights = freq[who[ix]]
                n = weights.sum()
                if not n:
                    return np.full(num, np.nan)
                y = scores[ix]
                sd = np.sqrt(
                    np.average(
                        (y - np.average(y, weights=weights)) ** 2, weights=weights
                    )
                )
                if sd == 0 or np.ptp(y[weights > 0]) == 0:
                    return np.full(num, np.nan)
                c = np.bincount(winners[ix], weights=weights, minlength=num + 1)[:num]
                s = np.bincount(winners[ix], weights=weights * y, minlength=num + 1)[
                    :num
                ]
                with np.errstate(invalid="ignore", divide="ignore"):
                    numerator += n * (s / c - (s.sum() - s) / (c.sum() - c)) / sd
                total += n
            return numerator / total

        point = diff(np.ones(int(who.max()) + 1))
        sampled = []
        for i, draw in enumerate(d["draws"]):
            if i % 32 == 0:
                check()
            sampled.append(diff(np.bincount(draw, minlength=int(who.max()) + 1)))
        cells = {}
        for i, (g, col) in enumerate(
            zip(categories, np.asarray(sampled).T, strict=True)
        ):
            usable = col[np.isfinite(col)]
            cells[g] = {
                "difference": float(point[i]) if np.isfinite(point[i]) else None,
                "validDraws": int(usable.size),
                "interval": np.percentile(usable, [2.5, 97.5]).tolist()
                if usable.size
                else [None, None],
            }
            if "needLabels" in d:
                cells[g]["standardError"] = (
                    float(np.std(usable, ddof=1)) if len(usable) > 1 else None
                )
        result["outcomes"][kind] = {
            "validReports": int(eligible.sum()),
            "groups": cells,
        }
    return result
