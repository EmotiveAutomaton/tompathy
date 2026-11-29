"""Independent TP74 implementation using item-level writer weights for the same two groups."""

import numpy as np
from day_standing_prefix_check import estimate


def compare(words, writers, marks, raw, cw, check):
    features = raw["competenceParts"]
    good = np.isfinite(features).all(axis=1)
    z = np.full(features.shape, np.nan)
    for col, values in enumerate(features.T):
        v = values[good]
        centre = v.sum() / len(v)
        scale = np.sqrt(np.sum((v - centre) ** 2) / len(v))
        z[good, col] = (v - centre) / scale
    values = {
        "Competence": z.sum(axis=1) / 3,
        "PRIDE": raw["pride"],
        "SHAME": raw["shame"],
        "Respect": sum(raw["standingTags"][:, i] for i in range(4)) / 4,
    }
    who, change, seen, effort = marks.T
    contrasts = {
        "earned-minus-unearned": (
            (change == 0) & (effort == 0),
            (change == 0) & (effort == 1),
            "earned",
        ),
        "unearned-minus-no-rise": (
            (change == 0) & (effort == 1),
            (change == 1) | (change == 2),
            "earned",
        ),
        "own-minus-others-fall": (
            (change == 1) & (who == 0),
            (change == 1) & ((who == 1) | (who == 2)),
            "whose",
        ),
        "seen-minus-unseen-fall": (
            (change == 1) & (seen == 0),
            (change == 1) & (seen == 1),
            "known",
        ),
    }
    result = {}
    for word in ["all", *sorted(set(words))]:
        contrasts_out = {}
        result[word] = contrasts_out
        for contrast, (a, b, field) in contrasts.items():
            labels = (cw[field], cw["standing"])
            gate = next(
                label for label in ("not used", "weak", "usable") if label in labels
            )
            columns = {}
            contrasts_out[contrast] = {"CW": gate, "outcomes": columns}
            for col in (
                ("PRIDE", "Respect", "Competence") if field == "earned" else ("SHAME",)
            ):
                check()
                use = (a | b) & np.isfinite(values[col])
                if word != "all":
                    use &= words == word
                v, first = values[col][use], a[use]
                people, idx = np.unique(writers[use], return_inverse=True)
                n = len(people)
                row = {
                    "left": int(np.count_nonzero(first)),
                    "right": len(v) - int(np.count_nonzero(first)),
                    "writers": n,
                }
                columns[col] = row
                if gate == "not used" or min(row["left"], row["right"]) < (
                    50 if word != "all" else 1
                ):
                    continue
                rng = np.random.default_rng(23)
                p = np.full(n, 1 / n)
                left, right = [], []
                for batch in range(41 if n > 1 else 1):
                    check()
                    m = (rng.multinomial(n, p, size=50) if batch else np.ones((1, n)))[
                        :, idx
                    ]
                    with np.errstate(invalid="ignore", divide="ignore"):
                        left.extend((m[:, first] @ v[first]) / m[:, first].sum(axis=1))
                        right.extend(
                            (m[:, ~first] @ v[~first]) / m[:, ~first].sum(axis=1)
                        )
                left, right = np.asarray(left), np.asarray(right)
                row.update(
                    leftMean=estimate(left),
                    rightMean=estimate(right),
                    difference=estimate(left - right),
                )
    return result
