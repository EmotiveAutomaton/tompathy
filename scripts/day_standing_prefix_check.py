"""Independent item-weighted calculation of the DU chat agreement and agency tables."""

import numpy as np

WORDS = ("proud", "impressed", "confident", "grateful")
PAIRS = (("own", "close"), ("own", "other"), ("close", "other"))
WHOSE = ["own", "close", "other", "no_one"]


def classification(value):
    if value is None or value < 0.4:
        return "not used"
    return "usable" if value >= 0.6 else "weak"


def summary(point, draws):
    finite = draws[np.isfinite(draws)]
    return {
        "value": float(point) if np.isfinite(point) else None,
        "interval": np.percentile(finite, [2.5, 97.5]).tolist()
        if len(finite)
        else None,
        "validDraws": len(finite),
    }


def estimate(vector):
    point = vector[0]
    boot = vector[1:]
    boot = boot[np.isfinite(boot)]
    result = summary(point, boot)
    if len(boot) > 1:
        se = float(boot.std(ddof=1))
        result.update(
            standardError=se,
            nearBar=bool(min(abs(q) for q in result["interval"]) <= se),
            pAboveBar=float(
                (1 + np.count_nonzero(boot - point >= point)) / (1 + len(boot))
            ),
        )
    return result


def agreement(a, b, persons, levels, check):
    """Rebuild item counts per writer and compute kappa from the disagreement probabilities."""
    nlevels = len(levels)
    unique, cluster = np.unique(persons, return_inverse=True)
    n = len(unique)
    valid = (a >= 0) & (b >= 0)
    if (
        not np.isin(a[valid], range(nlevels)).all()
        or not np.isin(b[valid], range(nlevels)).all()
    ):
        raise ValueError("Paired classification outside its registered levels")
    joint = np.bincount(
        cluster[valid] * nlevels**2 + a[valid].astype(int) * nlevels + b[valid],
        minlength=n * nlevels**2,
    ).reshape(n, nlevels**2)

    def score(counts):
        block = counts.reshape(-1, nlevels, nlevels)
        total = block.sum(axis=(1, 2))
        disagree = total - np.trace(block, axis1=1, axis2=2)
        expected_disagree = (
            (total[:, None] - block.sum(axis=1)) * block.sum(axis=2)
        ).sum(axis=1)
        return np.divide(
            expected_disagree - total * disagree,
            expected_disagree,
            out=np.full(len(total), np.nan),
            where=expected_disagree > 0,
        )

    counts = joint.sum(axis=0)
    k = score(counts)[0]
    draws = []
    rng = np.random.default_rng(23)
    if n >= 2:
        probs = np.full(n, 1 / n)
        for _ in range(40):
            check()
            draws.extend(score(rng.multinomial(n, probs, size=50) @ joint))
    samples = np.asarray(draws)
    finite = samples[np.isfinite(samples)]
    result = summary(k, samples)
    result.update(
        CW=classification(result["value"]),
        levels=levels,
        contingency=counts.reshape(nlevels, nlevels).tolist(),
        roster=len(a),
        clusters=n,
        jointlyValid=int(valid.sum()),
        BOnly=int(((a >= 0) & (b < 0)).sum()),
        WOnly=int(((b >= 0) & (a < 0)).sum()),
        bothMissing=int(((a < 0) & (b < 0)).sum()),
    )
    if len(finite):
        result.update(
            bootstrapSE=float(finite.std(ddof=1)) if len(finite) > 1 else None,
            atOrAboveUsable=float((1 + (finite >= 0.6).sum()) / (1 + len(finite))),
            atOrBelowUsable=float((1 + (finite <= 0.6).sum()) / (1 + len(finite))),
            atOrBelowWeakFloor=float((1 + (finite <= 0.4).sum()) / (1 + len(finite))),
        )
    return result


def paired(values, people, first, check):
    """Weight each report directly by its writer's multiplicity in each paired draw."""
    writers, code = np.unique(people, return_inverse=True)
    n = len(writers)
    rng = np.random.default_rng(23)
    probs = np.full(n, 1 / n)
    rows = {
        key: []
        for key in (
            "firstMean",
            "secondMean",
            "difference",
            "differenceInSD",
            "belowOneFifthSD",
        )
    }
    for batch in range(41 if n > 1 else 1):
        check()
        weights = np.ones((1, n)) if batch == 0 else rng.multinomial(n, probs, size=50)
        w = weights[:, code]
        with np.errstate(divide="ignore", invalid="ignore"):
            left = (w[:, first] @ values[first]) / w[:, first].sum(axis=1)
            right = (w[:, ~first] @ values[~first]) / w[:, ~first].sum(axis=1)
            mean = (w @ values) / w.sum(axis=1)
            sd = np.sqrt(
                (w * (values - mean[:, None]) ** 2).sum(axis=1) / w.sum(axis=1)
            )
            diff = left - right
            standardized = np.divide(
                diff, sd, out=np.full(len(sd), np.nan), where=sd > 0
            )
        for key, array in zip(
            rows, (left, right, diff, standardized, 0.2 - standardized), strict=True
        ):
            rows[key].extend(array)
    return {"writers": n, **{k: estimate(np.array(v)) for k, v in rows.items()}}


def direct(pride, words, writers, agency, usability, check):
    rows = {}
    for word in WORDS:
        mask = words == word
        codes = agency[mask]
        levels = WHOSE
        counts = {k: int(np.count_nonzero(codes == i)) for i, k in enumerate(levels)}
        counts["invalid"] = int(np.count_nonzero(codes < 0))
        contrasts = {}
        for left, right in PAIRS:
            key = left + "-" + right
            if usability == "not used":
                contrasts[key] = {"reason": "Agency is unavailable under CW."}
            elif min(counts[left], counts[right]) < 50:
                contrasts[key] = {
                    "reason": "Fewer than 50 reports on at least one side."
                }
            else:
                subset = mask & np.isin(
                    agency, [levels.index(left), levels.index(right)]
                )
                contrasts[key] = paired(
                    pride[subset],
                    writers[subset],
                    agency[subset] == levels.index(left),
                    check,
                )
        rows[word] = {"reports": len(codes), "counts": counts, "pairs": contrasts}
    return rows
