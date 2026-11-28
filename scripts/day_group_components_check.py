"""Independent TP87 calculation with rank correlations, varimax and exhaustive component matching."""

import itertools

import numpy as np
from rapid_group_return import DISPLAY
from scipy import linalg, stats


def rotate(corr, k):
    vals, vec = linalg.eigh(corr, driver="evd")
    base = vec[:, -k:][:, ::-1] * np.sqrt(vals[-k:][::-1])
    r = np.eye(k)
    score = 0.0
    for _ in range(500):
        projected = base @ r
        update = projected**3 - projected * np.mean(projected**2, axis=0)
        left, sig, right = linalg.svd(base.T @ update, lapack_driver="gesvd")
        r = left @ right
        old, score = score, sig.sum()
        if score < old * (1 + 1e-10):
            break
    return (base @ r).T


def best(left, right):
    def cosine(a, b):
        return abs(np.dot(a, b)) / np.sqrt(np.dot(a, a) * np.dot(b, b))

    sims = [[float(cosine(a, b)) for b in right] for a in left]
    if len(left) > 6:
        from scipy.optimize import linear_sum_assignment

        row, col = linear_sum_assignment(np.array(sims), maximize=True)
        return col.tolist(), [sims[i][j] for i, j in zip(row, col, strict=True)]
    chosen = max(
        itertools.permutations(range(len(left))),
        key=lambda v: sum(sims[i][j] for i, j in enumerate(v)),
    )
    return list(chosen), [sims[i][j] for i, j in enumerate(chosen)]


def independent(scores, half, original, floor, check):
    corr = [
        stats.spearmanr(x).statistic
        for x in (scores, scores[half == 0], scores[half == 1])
    ]
    if np.max(np.abs(corr[0] - original)) > 1e-8:
        raise ValueError("Independent full matrix differs from the original")
    sets = {}
    for count in range(max(0, floor - 1), min(scores.shape[1], floor + 1) + 1):
        check()
        if count == 0:
            sets["0"] = []
            continue
        full, a, b = [rotate(c, count) for c in corr]
        perm, _ = best(full, a)
        _, matches = best(a[perm], b)
        columns = []
        for v, congruence in zip(full, matches, strict=True):
            center = np.argmax(abs(v))
            values = v if v[center] > 0 else -v
            weights = {t: float(w) for t, w in zip(DISPLAY, values, strict=True)}
            columns.append(
                {
                    "anchor": DISPLAY[center],
                    "loadings": weights,
                    "salient": [t for t in weights if abs(weights[t]) >= 0.4],
                    "halfCongruence": congruence,
                    "keptForNaming": congruence >= 0.85,
                }
            )
        sets[str(count)] = sorted(
            columns, key=lambda item: (item["anchor"], tuple(item["loadings"].values()))
        )
    return {"rotatedFloor": floor, "components": sets}
