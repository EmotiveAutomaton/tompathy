"""Independent TP87 Spearman bootstrap using weighted ranks on the original roster."""

from collections import Counter

import numpy as np
from scipy import linalg
from scipy.stats import rankdata


def independent(
    tags, corr, load, groups, ch, names, anchors, check, draws, *, linear=False
):
    ranked = np.column_stack([rankdata(column) for column in tags.T])
    ranked = (ranked - np.mean(ranked, 0)) / np.sqrt(np.var(ranked, 0))
    components = (
        ranked @ linalg.lstsq(corr, load)[0]
        if load.shape[1]
        else np.empty((len(tags), 0))
    )
    keys = sorted(groups)
    base = (
        (tags - np.average(tags, axis=0)) / np.sqrt(np.var(tags, axis=0))
        if linear
        else ranked
    )
    averages = [sum(base[:, i] for i in groups[k]) / len(groups[k]) for k in keys]
    reference = np.column_stack([components, *averages])
    x = np.column_stack([ch, reference.round(12)])
    # Aggregate ties before assigning each replicated author its average rank.
    codes = []
    for col in x.T:
        _, inv = np.unique(col, return_inverse=True)
        codes.append(inv)
    n = len(x)

    def correlations(w):
        transformed = []
        for inv in codes:
            freq = np.bincount(inv, weights=w)
            mid = (np.cumsum(freq) - freq * 0.5)[inv]
            v = mid - (w @ mid) / n
            scale = np.sqrt(w @ (v * v))
            transformed.append(v / scale if scale > 0 else np.full(n, np.nan))
        a = np.asarray(transformed)
        return (a[: len(names)] * w) @ a[len(names) :].T

    observed = correlations(np.ones(n))
    wins = np.zeros_like(observed)
    usable = Counter()
    generator = np.random.default_rng(23)
    for i in range(draws):
        if i % 25 == 0:
            check()
        weights = np.bincount(generator.integers(0, n, n), minlength=n)
        mat = correlations(weights)
        for j, row in enumerate(mat):
            for typ, indices in (
                ("components", range(len(anchors))),
                ("mapGroups", range(len(anchors), len(row))),
            ):
                valid = [t for t in indices if np.isfinite(row[t])]
                if valid:
                    high = max(row[t] for t in valid)
                    tied = [t for t in valid if abs(row[t] - high) <= 1e-12]
                    wins[j, tied] += 1 / len(tied)
                    usable[j, typ] += 1
    result = {name: {} for name in names}
    for j, name in enumerate(names):
        for family, labels, start in (
            ("components", anchors, 0),
            ("mapGroups", keys, len(anchors)),
        ):
            values, fractions = {}, {}
            for i, label in enumerate(labels, start):
                score = observed[j, i]
                values[label] = float(score) if np.isfinite(score) else None
                fractions[label] = (
                    float(wins[j, i] / usable[j, family])
                    if values[label] is not None and usable[j, family]
                    else None
                )
            peak = max((v for v in values.values() if v is not None), default=None)
            result[name][family] = {
                "correlations": values,
                "winnerShare": fractions,
                "usableDraws": usable[j, family],
                "highest": [
                    k
                    for k, v in values.items()
                    if v is not None and abs(v - peak) <= 1e-12
                ],
            }
    return result
