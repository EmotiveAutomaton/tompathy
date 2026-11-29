"""TP85 second implementation, using direct text weights and centered sentence scores."""

from itertools import combinations

import numpy as np
from day_surprise_b import estimate


def calculate(data, panel, check, compare=True):

    channels = ("SEEKING", "RAGE", "FEAR", "SADNESS")
    length = data["length"]
    pair = list(combinations(range(4), 2))
    keys = list(channels) + [channels[a] + " before " + channels[b] for a, b in pair]
    centre = np.empty((len(length), 4))
    offset = 0
    for i, k in enumerate(length):
        if i % 1000 == 0:
            check()
        segment = data["sentence"][offset : offset + k]
        shifted = segment - np.min(segment, axis=0)
        z = shifted.sum(0)
        centre[i] = np.divide(
            np.linspace(0, 1, k) @ shifted, z, out=np.full(4, 0.5), where=z != 0
        )
        offset += k
    stats = np.stack(
        [*centre.T, *(centre[:, b] - centre[:, a] for a, b in pair)], axis=1
    )
    strata = []
    unpaired = []
    for n in sorted(set(length)):
        first = np.flatnonzero((length == n) & data["loss"])
        second = np.flatnonzero((length == n) & ~data["loss"])
        if len(first) and len(second):
            strata.append((first, second))
        else:
            unpaired.append(int(n))
    exposed, controls = [], []
    for batch in np.array_split(
        data["weights"], max(1, (len(data["weights"]) + 31) // 32)
    ):
        check()
        batch = batch.astype(float)
        cases = np.zeros(len(batch))
        totals = np.zeros((len(batch), len(keys)))
        counter = np.zeros_like(totals)
        missing = np.zeros(len(batch), bool)
        for first, second in strata:
            wf = batch[:, data["who"][first]]
            ws = batch[:, data["who"][second]]
            nf = wf.sum(axis=1)
            ns = ws.sum(axis=1)
            cases += nf
            totals += wf @ stats[first]
            missing |= (nf > 0) & (ns == 0)
            counter += (ws @ stats[second]) * (nf / np.where(ns > 0, ns, 1))[:, None]
        divisor = np.where(cases > 0, cases, np.nan)[:, None]
        exposed.extend(totals / divisor)
        counter[missing] = np.nan
        controls.extend(counter / divisor)
    a, b = np.array(exposed), np.array(controls)
    table = {
        name: {
            "loss": estimate(a[:, j]),
            "lengthMatchedOther": estimate(b[:, j]),
            "difference": estimate(a[:, j] - b[:, j]),
            "earlier": estimate(b[:, j] - a[:, j]),
        }
        for j, name in enumerate(keys)
    }
    if compare:
        from day_order_inputs import verified_overlap

        verified_overlap(table, panel)
    links = {}
    for i, j in pair:
        first, second = channels[i], channels[j]
        name = first + " before " + second
        bounds = table[name]["difference"]["interval"]
        lo, hi = bounds if bounds else (None, None)
        one = table[first]["difference"]["interval"]
        two = table[second]["difference"]["interval"]
        if lo is None or hi is None:
            result = "unavailable"
        elif hi < 0:
            result = "against"
        elif lo <= 0:
            result = "unclear"
        elif one[1] < 0:
            result = "full"
        elif one[0] <= 0 <= one[1] and two[0] > 0:
            result = second + " is late"
        else:
            result = "pair only"
        links[name] = result
    links["fullSeekingRageSadnessChain"] = all(
        links[term] == "full" for term in ("SEEKING before RAGE", "RAGE before SADNESS")
    )
    return {
        "comparisons": table,
        "links": links,
        "unmatchedLengths": unpaired,
        "matchedLossTexts": sum(len(group) for group, _ in strata),
    }
