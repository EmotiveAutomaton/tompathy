"""Independent TP88 calculation: count ordered wins and ties against same-word alternatives."""

import hashlib

import numpy as np
from tompathy_engine.packs.trigger import TAGS

NEED_WORDS = (
    "competence",
    "respect",
    "belonging",
    "meaning",
    "body",
    "romance",
    "money",
    "none",
)
GROUPS = {
    "competence": ("curiosity",),
    "meaning": ("order", "savings", "serenity"),
    "belonging": ("belonging", "family", "contact"),
    "respect": ("status", "approval", "power", "competition", "honor"),
    "body": ("food", "rest", "health", "tranquility"),
    "savings": ("savings",),
    "romance": ("romance",),
}


def wins(values, words, labels, eligible):
    totals = np.zeros((len(eligible), values.shape[1]), dtype=np.int64)
    pairs = np.zeros(len(eligible), dtype=np.int64)
    for w in np.unique(words):
        take = words == w
        z = values[take]
        y = labels[take]
        for i, need in enumerate(eligible):
            case = y == need
            n = int(case.sum())
            pairs[i] += n * (len(y) - n)
            if n == 0 or n == len(y):
                continue
            for j in range(z.shape[1]):
                other = np.sort(z[~case, j])
                pos = z[case, j]
                # The two insertion counts credit a strict win twice and a tie once.
                totals[i, j] += np.searchsorted(other, pos, side="left").sum()
                totals[i, j] += np.searchsorted(other, pos, side="right").sum()
    return totals, pairs


def measure(x, tag, word, target, check, emit, rotations=1000, minimum=200):
    valid = target != -1
    labels = target[valid]
    counts = np.bincount(labels, minlength=len(NEED_WORDS))
    eligible = [i for i in range(7) if counts[i] >= minimum]
    groups = {k: [TAGS.index(t) for t in tags] for k, tags in GROUPS.items()}
    all_results = []
    for position in range(rotations + 1):
        check()
        if position:
            index = position - 1
            seed = int.from_bytes(
                hashlib.sha256(f"TP88:rot:{index}".encode()).digest()[:8], "big"
            )
            draw = np.random.default_rng(seed).standard_normal(
                (tag.shape[1], tag.shape[1])
            )
            q, upper = np.linalg.qr(draw)
            coefficients = tag @ (q * np.sign(upper.diagonal()))
        else:
            coefficients = tag
        readings = coefficients @ x.T
        centered = readings - np.mean(readings, axis=1, keepdims=True)
        spread = np.sqrt(np.mean(centered**2, axis=1))
        if not np.isfinite(spread).all() or (spread == 0).any():
            raise ValueError("Cannot standardize a source tag")
        normalized = centered / spread[:, None]
        scores = np.stack([normalized[ids].mean(0) for ids in groups.values()], axis=1)
        success, denominators = wins(scores[valid], word[valid], labels, eligible)
        series = np.divide(
            success,
            2 * denominators[:, None],
            where=denominators[:, None] > 0,
            out=np.zeros_like(success, dtype=float),
        )
        all_results.append(series)
        emit(
            position - 1,
            {
                NEED_WORDS[k]: series[i]
                for i, k in enumerate(eligible)
                if denominators[i]
            },
        )
    results = {}
    sample = np.array(all_results)
    for idx, label in enumerate(NEED_WORDS[:-1]):
        item = {
            "named": int(counts[idx]),
            "eligible": idx in eligible,
            "pairs": None,
            "scores": {},
        }
        results[label] = item
        if idx not in eligible:
            continue
        offset = eligible.index(idx)
        item["pairs"] = int(denominators[offset])
        if not denominators[offset]:
            continue
        for col, group in enumerate(groups):
            if (
                group == "savings"
                and label != "money"
                or group == "romance"
                and label != "romance"
            ):
                continue
            point = float(sample[0, offset, col])
            bounds = np.percentile(sample[1:, offset, col], [2.5, 97.5]).tolist()
            item["scores"][group] = {
                "auc": point,
                "band": bounds,
                "above": point > bounds[1],
            }
        candidates = list(groups)[:5]
        best = max(item["scores"][g]["auc"] for g in candidates)
        item["highest"] = [g for g in candidates if item["scores"][g]["auc"] == best]
        if label in ("belonging", "respect", "body"):
            item["ownLeadsAbove"] = item["scores"][label]["above"] and item[
                "highest"
            ] == [label]
    return results
