"""Independent TP87 final grouping estimates, including paired upper-band margins."""

import numpy as np


def estimate(series):
    values = np.asarray(series, dtype=float)
    return {
        "value": float(values[0]),
        "interval": np.percentile(values[1:], [2.5, 97.5]).tolist(),
        "standardError": float(
            np.sqrt(np.sum((values[1:] - np.mean(values[1:])) ** 2) / (len(values) - 2))
        ),
    }


def near(result):
    return any(abs(x) <= result["standardError"] for x in result["interval"])


def cell_check(trained, iso, rot):
    n = trained.shape[1] - 4
    out = {
        "trainedEigenvalues": trained[0, :n].tolist(),
        "groups": {},
        "floors": {},
        "excessComparisons": {},
    }
    bounds = {}
    for key, bank in (("rot", rot), ("iso", iso)):
        cutoff = np.percentile(bank[:, :, :n], 95, axis=0)
        floors = []
        for row, limit in zip(trained[:, :n], cutoff, strict=True):
            below = np.flatnonzero(row <= limit)
            floors.append(int(below[0]) if len(below) else n)
        out["floors"][key] = {
            "count": floors[0],
            "cutoffs": cutoff[0].tolist(),
            "resampleCounts": np.bincount(floors[1:], minlength=n + 1).tolist(),
            "resampleInterval": np.percentile(
                floors[1:], [2.5, 97.5], method="inverted_cdf"
            ).tolist(),
        }
        bounds[key] = np.percentile(bank[:, :, n:], [2.5, 50, 97.5], axis=0)
    excess = []
    placebo = []
    for j, group in enumerate(("map", "thread", "print", "meaning")):
        observed = trained[:, n + j]
        lower, center, upper = bounds["rot"][:, :, j]
        if np.any(upper <= lower):
            raise ValueError("Undefined rotated orientation width")
        excess.append((observed - center) / (upper - lower))
        placebo.append((rot[:, 0, n + j] - center[0]) / (upper[0] - lower[0]))
        entry = {"trained": estimate(observed), "excess": estimate(excess[-1])}
        for key, bank in (("rot", rot), ("iso", iso)):
            lo, mid, hi = bounds[key][:, :, j]
            refs = bank[:, 0, n + j]
            gap = estimate(observed - hi)
            entry[key] = {
                "lower": float(lo[0]),
                "median": float(mid[0]),
                "upper": float(hi[0]),
                "aboveBand": bool(observed[0] > hi[0]),
                "nearBar": near(gap),
                "marginAboveBand": gap,
                "orientationP": float((1 + sum(refs >= observed[0])) / (1 + len(refs))),
                "percentile": float(
                    100
                    * (sum(refs < observed[0]) + 0.5 * sum(refs == observed[0]))
                    / len(refs)
                ),
            }
        out["groups"][group] = entry
    for key, i, j in (
        ("printMinusThread", 2, 1),
        ("threadMinusMap", 1, 0),
        ("printMinusMap", 2, 0),
    ):
        v = excess[i] - excess[j]
        q = placebo[i] - placebo[j]
        res = estimate(v)
        out["excessComparisons"][key] = {
            **res,
            "positive": bool(v[0] > 0),
            "nearBar": near(res),
            "orientationP": float((np.count_nonzero(q >= v[0]) + 1) / (len(q) + 1)),
        }
    return out


def verdict(result):
    r = result["groups"]["map"]["rot"]
    a, b = r["marginAboveBand"]["interval"]
    if r["nearBar"] or a <= 0 <= b:
        return "unresolved"
    return (
        "above the rotated band" if r["aboveBand"] else "at or below the rotated band"
    )
