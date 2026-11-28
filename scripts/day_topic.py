"""Cross-fit TP80 topics on the original opening occurrences. All opening arrays stay on Spark."""

import hashlib

import numpy as np
from scipy.sparse import csr_matrix


def rng_for(label):
    seed = int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "big")
    return np.random.default_rng(seed)


def assignment(x, centers, check):
    norm = np.einsum("ij,ij->i", centers, centers)
    labels = np.empty(len(x), dtype=np.int32)
    for i in range(0, len(x), 4096):
        check()
        labels[i : i + 4096] = (norm - 2 * (x[i : i + 4096] @ centers.T)).argmin(1)
    return labels


def totals(labels, x, k, dtype=np.float64):
    weights = csr_matrix(
        (np.ones(len(labels), dtype=dtype), (labels, np.arange(len(labels)))),
        shape=(k, len(labels)),
    )
    return weights @ x, np.bincount(labels, minlength=k)


def residuals(train, test, k, fold, check, progress):
    centers = train[
        rng_for(f"TP80:kmeans:{k}:{fold}").choice(len(train), k, replace=False)
    ].copy()
    before = None
    for step in range(1, 13):
        labels = assignment(train, centers, check)
        if before is not None and np.array_equal(before, labels):
            break
        sums, counts = totals(labels, train, k, np.float32)
        keep = counts > 0
        centers[keep] = sums[keep] / counts[keep, None]
        before = labels
        progress(step)
    fitted = assignment(train, centers, check)
    placed = assignment(test, centers, check)
    sums, sizes = totals(fitted, train, k)
    means = sums / np.maximum(sizes, 1)[:, None]
    return test - means[placed], sizes, np.bincount(placed, minlength=k), step


def plant(index, metadata, weights):
    gen = rng_for("TP80:plant:0")
    basis, _ = np.linalg.qr(weights.T)
    direction = basis @ gen.normal(size=basis.shape[1])
    direction /= np.linalg.norm(direction)
    sides = [metadata[f"worry{h}"] @ direction for h in (0, 1)]
    left, right = (v[index] for v in sides)
    variance = np.var(left - right, ddof=1) / 2
    if not variance > 0:
        raise ValueError("No half-mean noise available for the plant")
    return direction, np.sqrt(variance) * gen.normal(size=len(sides[0]))


def prepare_fold(
    x,
    opening,
    author,
    half,
    worry,
    authorfold,
    k,
    f,
    weights,
    bias,
    direction,
    constants,
    planted,
    check,
    progress,
):
    # Membership is on each original occurrence, including shared wording.
    tr = authorfold[author] != f
    te = ~tr
    train = x[opening[tr]]
    test = x[opening[te]]
    if planted:
        for array, people in ((train, author[tr]), (test, author[te])):
            for i in range(0, len(array), 4096):
                check()
                array[i : i + 4096] += constants[people[i : i + 4096], None] * direction
    held, sizes, assigned, passes = residuals(train, test, k, f, check, progress)
    who, h, wh = author[te], half[te], worry[te]
    result = {"trainSizes": sizes, "heldSizes": assigned, "passes": np.array(passes)}
    if planted:
        s, n = totals(who, (held @ direction)[:, None], len(authorfold))
        result.update(projectionSum=s.ravel(), count=n)
        return result
    for name, mask in (
        ("all", np.ones(len(who), bool)),
        ("date0", h == 0),
        ("date1", h == 1),
        ("worry0", wh == 0),
        ("worry1", wh == 1),
    ):
        s, n = totals(who[mask], held[mask], len(authorfold))
        result[name] = s / np.maximum(n, 1)[:, None]
        result[name + "Count"] = n
    check()
    # The original highest-group calibration used dated openings only.
    dated = held[h < 2]
    result.update(
        datedSum=dated.sum(0),
        datedGram=dated.T @ dated,
        datedCount=np.array(len(dated)),
    )
    score = held @ weights.T + bias
    result.update(tagSum=score.sum(0), tagSumSquares=(score**2).sum(0))
    return result
