"""Independent blog comparison using each author's raw sums and cross-products."""

import numpy as np
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def independent(d, names, check):
    people = d["writer"]
    openings = d["occurrences"]
    count = np.bincount(people)
    mass = np.bincount(openings, minlength=len(d["probabilities"]))
    p = d["probabilities"]
    logits = np.log(p) - np.log1p(-p)
    mu = np.average(logits, weights=mass, axis=0)
    sigma = np.sqrt(np.average((logits - mu) ** 2, weights=mass, axis=0))
    scores = ((logits - mu) / sigma)[openings]
    columns = {ch: d["channel"][openings, i] for i, ch in enumerate(names)}
    group_names = sorted(set(TAG_MAP_V2.values()))
    for g in group_names:
        which = [j for j, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == g]
        columns[g] = sum(scores[:, j] for j in which) / len(which)
    columns["savings"] = scores[:, TAGS.index("savings")]
    columns["order+serenity"] = (
        scores[:, TAGS.index("order")] + scores[:, TAGS.index("serenity")]
    ) / 2
    # Cross-products are invariant to an author-specific origin. The first observation
    # keeps the raw-sum subtraction stable for writers with nearly constant readings.
    _, first = np.unique(people, return_index=True)
    columns = {key: values - values[first][people] for key, values in columns.items()}
    sums = {k: np.bincount(people, weights=x) for k, x in columns.items()}

    def cross(a, b):
        return (
            np.bincount(people, weights=columns[a] * columns[b])
            - sums[a] * sums[b] / count
        )

    variances = {k: cross(k, k) for k in columns}
    pairs = [(ch, g, f"{ch}/{g}") for ch in names for g in group_names]
    pairs.extend(
        (
            ("savings", "N4", "savings/Respect"),
            ("savings", "order+serenity", "savings/order+serenity"),
        )
    )
    covs = np.stack([cross(a, b) for a, b, _ in pairs], axis=1)
    left = np.stack([variances[a] for a, _, _ in pairs], axis=1)
    right = np.stack([variances[b] for _, b, _ in pairs], axis=1)

    def estimates(weights):
        denom = np.sqrt(np.maximum(weights @ left, 0) * np.maximum(weights @ right, 0))
        numerator = weights @ covs
        r = np.divide(
            numerator, denom, out=np.full_like(numerator, np.nan), where=denom > 0
        )
        return np.column_stack([r, r[:, -2] - r[:, -1]])

    values = [estimates(np.ones((1, len(count))))]
    for first in range(0, len(d["draws"]), 25):
        check()
        sample = d["draws"][first : first + 25]
        weights = np.zeros((len(sample), len(count)))
        for j, row in enumerate(sample):
            np.add.at(weights[j], row, 1)
        values.append(estimates(weights))
    stats = np.concatenate(values)
    labels = [label for _, _, label in pairs] + ["savings/difference"]
    results = {}
    for label, series in zip(labels, stats.T, strict=True):
        finite = series[1:][np.isfinite(series[1:])]
        results[label] = {
            "r": float(series[0]) if np.isfinite(series[0]) else None,
            "interval": np.percentile(finite, [2.5, 97.5]).tolist()
            if finite.size
            else [None, None],
            "validDraws": int(finite.size),
        }
    return results
