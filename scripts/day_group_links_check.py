"""Independent TP87 Spearman bootstrap using weighted ranks on the original roster."""

from collections import Counter

import numpy as np
from day_group_links import report
from scipy import linalg
from scipy.stats import rankdata


def independent(tags, corr, load, groups, ch, names, anchors, check, draws):
    ranked = np.column_stack([rankdata(column) for column in tags.T])
    ranked = (ranked - np.mean(ranked, 0)) / np.sqrt(np.var(ranked, 0))
    coef = linalg.lstsq(corr, load)[0]
    components = ranked @ coef
    keys = sorted(groups)
    averages = [sum(ranked[:, i] for i in groups[k]) / len(groups[k]) for k in keys]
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
    return report(observed, wins, usable, names, anchors + keys, len(anchors))
