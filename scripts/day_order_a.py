"""TP85 short texts, pooled as writer sums within exact-length strata."""

import numpy as np
from day_order_inputs import COLUMNS, PAIRS, decisions, summarize, verified_overlap
from rapid_short_order import centres
from rapid_word_contrasts import ratios


def build(data, panel, check, compare=True):
    length, owner, loss = (data[key] for key in ("length", "who", "loss"))
    weight = data["weights"].astype(float)
    n = weight.shape[1]
    starts = np.r_[0, np.cumsum(length)[:-1]]
    left = np.zeros((len(weight), len(COLUMNS)))
    right = np.zeros_like(left)
    denominator = np.zeros((len(weight), 1))
    unpaired = []
    for k in np.unique(length):
        check()
        idx = np.flatnonzero(length == k)
        group = loss[idx]
        if not group.any() or group.all():
            unpaired.append(int(k))
            continue
        rows = starts[idx, None] + np.arange(k)
        c = centres(data["sentence"][rows], np.arange(k) / (k - 1))
        values = np.column_stack((c, *(c[:, b] - c[:, a] for a, b in PAIRS)))
        counts = []
        sums = []
        for mask in (group, ~group):
            members = owner[idx[mask]]
            counts.append((weight @ np.bincount(members, minlength=n))[:, None])
            total = np.zeros((n, values.shape[1]))
            np.add.at(total, members, values[mask])
            sums.append(weight @ total)
        left += sums[0]
        right += np.where(counts[0] == 0, 0.0, counts[0] * ratios(sums[1], counts[1]))
        denominator += counts[0]
    table = summarize(ratios(left, denominator), ratios(right, denominator))
    if compare:
        verified_overlap(table, panel)
    return {
        "comparisons": table,
        "matchedLossTexts": int(denominator[0, 0]),
        "unmatchedLengths": unpaired,
        "links": decisions(table),
    }
