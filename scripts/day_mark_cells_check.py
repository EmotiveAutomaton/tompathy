"""Independent TP82 build using report-level appraisal differences under writer weights."""

import numpy as np
from scipy.linalg import lstsq

GROUPS = ("competence", "respect", "belonging", "meaning", "body", "romance", "money")


def compare(d, use, with_authors, check):
    y = d["channels"].T
    tag_space = d["tags"].T
    coefficients = y - tag_space @ lstsq(tag_space, y, lapack_driver="gelsd")[0]
    for j in range(y.shape[1]):
        if np.linalg.norm(coefficients[:, j]) <= 1e-12 * np.linalg.norm(y[:, j]):
            coefficients[:, j] = 0
    responses = d["x"][use] @ coefficients
    author, word, labels = d["writer"][use], d["word"][use], d["mark"][use, 0]
    for strata in (word, author) if with_authors else (word,):
        for k in np.unique(strata):
            selection = strata == k
            responses[selection] -= np.mean(responses[selection], axis=0)
    sd = np.sqrt(np.mean((responses - responses.mean(0)) ** 2, axis=0))
    groups = [np.flatnonzero(labels == i) for i in range(7)]

    # Sums of the comparison group include valid "none" replies.
    def estimate(freq):
        w = freq[author]
        n = w.sum()
        total = w @ responses
        out = np.full((7, len(sd)), np.nan)
        for i, pos in enumerate(groups):
            n1 = w[pos].sum()
            if not 0 < n1 < n:
                continue
            yes = w[pos] @ responses[pos]
            delta = yes / n1 - (total - yes) / (n - n1)
            np.divide(delta, sd, out=out[i], where=sd > 0)
        return out

    population = d["draws"].shape[1]
    estimates = [estimate(np.ones(population))]
    for i, draw in enumerate(d["draws"]):
        if i % 16 == 0:
            check()
        estimates.append(estimate(np.bincount(draw, minlength=population)))
    return np.asarray(estimates)


def describe(rows):
    valid = rows[1:][np.isfinite(rows[1:])]
    n = int(valid.size)
    point = float(rows[0]) if np.isfinite(rows[0]) else None
    result = {
        "value": point,
        "validDraws": n,
        "interval": [None, None],
        "se": None,
        "pPositive": None,
        "pNegative": None,
    }
    if point is not None and n > 1:
        result.update(
            interval=np.percentile(valid, [2.5, 97.5]).tolist(),
            se=float(np.sqrt(np.sum((valid - np.mean(valid)) ** 2) / (n - 1))),
            pPositive=(1 + np.count_nonzero(valid <= 0)) / (n + 1),
            pNegative=(1 + np.count_nonzero(valid >= 0)) / (n + 1),
        )
    return result


def measure(d, person, tier, loss_tier, check):
    observed = d["mark"][:, 0] != -1
    valid = int(np.count_nonzero(observed))
    if not valid:
        return {"valid": 0, "lossValid": 0, "cells": {}, "highest": {}, "contrasts": {}}
    values = compare(d, observed, person, check)
    cells, defined = {}, []
    for i, need in enumerate(GROUPS):
        for j, channel in enumerate(d["names"]):
            entry = describe(values[:, i, j])
            key = f"{channel}/{need}"
            entry.update(
                named=int(np.count_nonzero(d["mark"][:, 0] == i)),
                keyed=False,
                adjusted=None,
            )
            cells[key] = entry
            if entry["pPositive"] is not None:
                defined.append(key)
    if defined:
        p = np.array(
            [
                min(1.0, 2 * min(cells[k]["pPositive"], cells[k]["pNegative"]))
                for k in defined
            ]
        )
        order = np.argsort(p, kind="stable")
        ordered = (p[order] * 70 / np.arange(1, len(p) + 1)).clip(0, 1)
        adjusted = np.minimum.accumulate(ordered[::-1])[::-1]
        for i, q in zip(order, adjusted, strict=True):
            cell = cells[defined[i]]
            cell["adjusted"] = float(q)
            cell["keyed"] = bool(
                tier == "usable"
                and q <= 0.1
                and cell["value"] > 0
                and cell["interval"][0] > cell["se"]
            )
    highest = {}
    for channel in d["names"]:
        scored = {
            k: cells[channel + "/" + k]["value"]
            for k in GROUPS
            if cells[channel + "/" + k]["keyed"]
        }
        highest[channel] = [k for k, v in scored.items() if v == max(scored.values())]
    pride = values[:, :, d["names"].index("PRIDE")]
    contrasts = {"PRIDE/competence-minus-respect": describe(pride[:, 0] - pride[:, 1])}
    loss_count = None
    if loss_tier in ("usable", "descriptive"):
        subset = observed & (d["mark"][:, 1] == 0)
        loss_count = int(np.count_nonzero(subset))
        if loss_count:
            other = compare(d, subset, person, check)[:, :, d["names"].index("SADNESS")]
            contrasts["SADNESS/belonging-minus-others-on-loss"] = describe(
                other[:, 2] - other[:, [0, 1, 3, 4, 5, 6]].sum(1) / 6
            )
    return {
        "valid": valid,
        "lossValid": loss_count,
        "cells": cells,
        "highest": highest,
        "contrasts": contrasts,
    }
