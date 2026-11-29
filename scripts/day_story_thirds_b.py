"""Direct story-weight calculation of the registered peak comparisons."""

import numpy as np
from day_surprise_b import estimate


def flag(segment):
    k = len(segment)
    j = np.arange(k) * 3
    masks = (j < k - 1, (j >= k - 1) & (j <= 2 * (k - 1)), j > 2 * (k - 1))
    top = np.array([segment[m].sum(0) / sum(m) for m in masks]).argmax(0)
    return [top[3] == 2 and top[2] == 0, top[3] == 2 and top[1] == 0]


def calculate(data, check):
    length = data["length"]
    owner = data["who"]
    loss = data["loss"]
    blocks = np.split(data["sentence"], length.cumsum()[:-1])
    pair = np.zeros((len(length), 2))
    strata = []
    all_shuffles = np.zeros(100)
    total = 0
    for size in sorted(set(length) - {1, 2}):
        check()
        members = np.flatnonzero(length == size)
        yes = members[loss[members]]
        no = members[~loss[members]]
        for index in members:
            pair[index] = flag(blocks[index])
        if len(yes) and len(no):
            strata.append((yes, no))
        gen = np.random.default_rng([23, int(size), 2])
        if len(yes):
            # Each writer's words stay inside their original story in every permutation.
            cube = np.stack([blocks[i] for i in yes])
            third = np.arange(size) * 3
            masks = (
                third < size - 1,
                (third >= size - 1) & (third <= 2 * (size - 1)),
                third > 2 * (size - 1),
            )
            for b in range(100):
                order = np.argsort(gen.random((len(yes), size)), axis=1)
                means = np.stack(
                    [
                        np.take_along_axis(cube, order[:, m, None], axis=1).sum(1)
                        / sum(m)
                        for m in masks
                    ]
                )
                tops = np.argmax(means, axis=0)
                all_shuffles[b] += np.count_nonzero(
                    (tops[:, 2] == 0) & (tops[:, 3] == 2)
                )
            total += len(yes)
    a = []
    b = []
    for wg in np.array_split(data["weights"], 50):
        check()
        left = np.zeros((len(wg), 2))
        right = np.zeros_like(left)
        den = np.zeros(len(wg))
        missing = np.zeros(len(wg), bool)
        for yes, no in strata:
            yc = wg[:, owner[yes]].astype(float)
            nc = wg[:, owner[no]].astype(float)
            ny = yc.sum(1)
            nn = nc.sum(1)
            left += yc @ pair[yes]
            right += (nc @ pair[no]) * (ny / np.maximum(nn, 1))[:, None]
            den += ny
            missing |= (ny > 0) & (nn == 0)
        right[missing] = np.nan
        den[den == 0] = np.nan
        a.extend(left / den[:, None])
        b.extend(right / den[:, None])
    a, b = map(np.array, (a, b))
    result = {}
    for j, name in enumerate(("fearEarlySadnessLate", "rageEarlySadnessLate")):
        result[name] = {
            "loss": estimate(a[:, j]),
            "other": estimate(b[:, j]),
            "difference": estimate(a[:, j] - b[:, j]),
        }
    shares = all_shuffles / total if total else None
    return {
        "matched": sum(len(y) for y, _ in strata),
        "peaks": result,
        "shuffle": {
            "lossStories": total,
            "draws": 100,
            "mean": float(shares.mean()),
            "range": [float(min(shares)), float(max(shares))],
        }
        if total
        else None,
    }
