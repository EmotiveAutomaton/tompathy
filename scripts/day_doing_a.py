"""TP83 build A. Recover each bootstrap fit from per-writer cross-products."""

import numpy as np


def stats(series):
    draws = series[1:][np.isfinite(series[1:])]
    return {
        "value": float(series[0]) if np.isfinite(series[0]) else None,
        "interval": np.quantile(draws, [0.025, 0.975]).tolist()
        if len(draws)
        else [None, None],
        "validDraws": len(draws),
    }


def arm(d, y, standing, mask, cells, check):
    keep = mask & np.isfinite(d["own"]) & np.isfinite(standing)
    people = len(np.unique(d["writer"]))
    who, own, s, outcome = (
        d["writer"][keep],
        d["own"][keep],
        standing[keep],
        y[keep].copy(),
    )
    words, label = np.unique(d["word"][keep], return_inverse=True)
    nword = len(words)
    reports = np.bincount(label, minlength=nword)
    outcome -= (np.bincount(label, weights=outcome) / reports)[label]
    outcome /= outcome.std()
    o = (own - own.mean()) / own.std()
    z = (s - s.mean()) / s.std()
    arr = np.column_stack([o, z, o * z, outcome])
    group = who * nword + label
    sums = np.zeros((people * nword, 5))
    np.add.at(sums, group, np.column_stack([np.ones(len(who)), arr]))
    sums = sums.reshape(people, -1)
    scatter = np.zeros((people, 4, 4))
    for i in range(4):
        for j in range(i, 4):
            scatter[:, i, j] = scatter[:, j, i] = np.bincount(
                who, weights=arr[:, i] * arr[:, j], minlength=people
            )
    if cells:
        valid = own != 3
        cell = 2 * (own[valid] >= 4).astype(int) + (s[valid] == 1).astype(int)
        ix = group[valid] * 4 + cell
        entries = np.zeros((people * nword * 4, 2))
        np.add.at(entries, ix, np.column_stack([np.ones(len(ix)), outcome[valid]]))
        entries = entries.reshape(people, -1)
    sizes = ["own", "standing", "interaction"]
    names = ["lowOther", "lowRose", "highOther", "highRose"]
    estimates = {k: [] for k in sizes + (names if cells else [])}
    missing = []
    for start in range(0, len(d["draws"]) + 1, 16):
        check()
        weights = np.vstack(
            [
                np.ones(people)
                if n == 0
                else np.bincount(d["draws"][n - 1], minlength=people)
                for n in range(start, min(start + 16, len(d["draws"]) + 1))
            ]
        )
        blocks = (weights @ sums).reshape(-1, nword, 5)
        total = (weights @ scatter.reshape(people, -1)).reshape(-1, 4, 4)
        for k, block in enumerate(blocks):
            n, sx = block[:, 0], block[:, 1:]
            live = n > 0
            centered = total[k] - (sx[live].T / n[live]) @ sx[live]
            gram = centered[:3, :3]
            beta = (
                np.linalg.solve(gram, centered[:3, 3])
                if np.linalg.matrix_rank(gram) == 3
                else np.full(3, np.nan)
            )
            for name, v in zip(sizes, beta, strict=True):
                estimates[name].append(v)
        if cells:
            tab = (weights @ entries).reshape(-1, nword, 4, 2)
            for k, table in enumerate(tab):
                n, sy = table[:, :, 0], table[:, :, 1]
                eligible = np.all(n > 0, axis=1)
                if start + k == 0:
                    missing = words[~eligible].tolist()
                v = (
                    np.average(
                        sy[eligible] / n[eligible], axis=0, weights=n[eligible].sum(1)
                    )
                    if eligible.any()
                    else np.full(4, np.nan)
                )
                for name, val in zip(names, v, strict=True):
                    estimates[name].append(val)
    return {
        "reports": len(who),
        "writers": len(set(who)),
        "feelings": words.tolist(),
        "omittedCellFeelings": missing,
        "estimates": {k: stats(np.array(v)) for k, v in estimates.items()},
    }


def build(d, source, check):
    tag = d["tagWeights"]
    pride = d["prideWeight"]
    weights = pride - tag.T @ np.linalg.lstsq(tag.T, pride, rcond=None)[0]
    y = d["x"] @ weights
    all_rows = np.ones(len(y), bool)
    result = {
        "all": arm(d, y, d["rose"], all_rows, True, check),
        "plainTags": arm(
            d, d["plain"], d["standingTags"].mean(1), all_rows, False, check
        ),
    }
    labels = (
        ("pride", "joy", "relief", "trust")
        if source == "envent"
        else ("proud", "joyful", "relieved", "trusting")
    )
    result["positive"] = arm(d, y, d["rose"], np.isin(d["word"], labels), False, check)
    if source == "envent":
        result["outsideFit"] = arm(d, y, d["rose"], ~d["fitted"], False, check)
        a, b = result["outsideFit"]["estimates"]["own"]["interval"]
        s = result["outsideFit"]["estimates"]["standing"]["interval"][0]
        result["verdict"] = {
            "ownPositive": a is not None and a > 0,
            "ownInsideMargin": a is not None and a > -0.05 and b < 0.05,
            "bothPositiveDescriptive": a is not None
            and a > 0
            and s is not None
            and s > 0,
        }
    return result
