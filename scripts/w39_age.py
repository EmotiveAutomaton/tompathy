"""TP104(c) compares recalled-event age in two registered stress strata."""

import csv
import re

import numpy as np
from day_archive_jobs import AREA, STORIES
from rapid_gpu import require_pin
from scipy.stats import rankdata
from w39_cards import CHANNELS
from w39_rosters import stories


def elapsed(values):
    units = {
        "d": 1,
        "day": 1,
        "days": 1,
        "w": 7,
        "week": 7,
        "weeks": 7,
        "month": 365.25 / 12,
        "months": 365.25 / 12,
        "y": 365.25,
        "year": 365.25,
        "years": 365.25,
    }
    output = []
    scale = set()
    for v in values:
        m = re.fullmatch(r"([0-9]+(?:\.\d+)?)\s*([a-z]*)", str(v).strip().lower())
        if not m or (m[2] and m[2] not in units) or float(m[1]) <= 0:
            output.append(np.nan)
        else:
            scale.add("source units" if not m[2] else "days")
            output.append(np.log(float(m[1]) * units.get(m[2], 1)))
    if len(scale) > 1:
        raise ValueError("Elapsed times mix unlabelled numbers and named units")
    return np.array(output), next(iter(scale), "unavailable")


def ties(a):
    ix = np.argsort(a, kind="stable")
    v = a[ix]
    boundaries = np.r_[0, np.flatnonzero(v[1:] != v[:-1]) + 1, len(a)]
    return np.repeat((boundaries[:-1] + boundaries[1:] + 1) / 2, np.diff(boundaries))[
        np.argsort(ix)
    ]


def effect(a, second):
    if len(a) < 6:
        return None
    ranks = (
        np.column_stack([ties(col) for col in a.T]) if second else rankdata(a, axis=0)
    )
    z = np.column_stack((np.ones(len(a)), ranks[:, -2:]))
    v = ranks[:, :-2]
    if second:
        from scipy.linalg import pinv

        resid = v - z @ (pinv(z) @ v)
        sums = resid.T @ resid
        den = np.sqrt(sums[0, 0] * np.diag(sums)[1:])
        return np.divide(
            sums[0, 1:], den, out=np.full(v.shape[1] - 1, np.nan), where=den > 1e-12
        )
    residual = v - z @ np.linalg.lstsq(z, v, rcond=None)[0]
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.corrcoef(residual.T)[0, 1:]


def run(week, check):
    full, parts, root, receipt = stories(week)
    n = np.array([v["n"] for v in full])
    sums = np.zeros((len(full), 10))
    membership = np.repeat(np.arange(len(n)), n)
    pos = 0
    for path in sorted((root / "frozen").glob("from-*.npz")):
        check()
        require_pin(path, receipt["artifacts"]["frozen/" + path.name])
        with np.load(path, allow_pickle=False) as f:
            end = pos + len(f["id"])
            if list(f["id"]) != [r["id"] for r in parts[pos:end]]:
                raise ValueError("Q30 sentence order changed")
            np.add.at(sums, membership[pos:end], f["ten"])
            pos = end
    if pos != len(parts):
        raise ValueError("Incomplete Q30 sentence readings")
    y = sums / n[:, None]
    with (AREA / STORIES).open(encoding="utf-8-sig", newline="") as stream:
        data = csv.DictReader(stream)
        needed = ["timeSinceEvent", "stressful", "importance"]
        missing = [k for k in needed if k not in data.fieldnames]
        if missing:
            return {
                "counts": {"stories": len(full)},
                "control": {"rosterBound": True},
                "unavailableColumns": missing,
            }
        answers = [[r[k] for k in needed] for r in data]
    if len(answers) != len(full):
        raise ValueError("Story and rating roster differ")
    age, units = elapsed([a[0] for a in answers])

    def num(v):
        try:
            return float(v)
        except ValueError:
            return np.nan

    stress, importance = np.array([[num(v) for v in a[1:]] for a in answers]).T
    levels = set(stress[np.isfinite(stress)])
    known = [
        {-1, -0.5, 0, 0.5, 1},
        set(range(5)),
        set(range(1, 6)),
        set(range(1, 8)),
        set(range(-2, 3)),
    ]
    if levels not in known:
        return {
            "counts": {"stories": len(full), "stressLevels": sorted(levels)},
            "control": {"rosterBound": True},
            "unavailable": "The scale's top two steps could not be bound.",
        }
    threshold = sorted(levels)[-2]
    length = np.array([len(v["text"].split()) for v in full])
    a = np.column_stack(
        (
            age,
            y.sum(1),
            y[:, CHANNELS.index("SADNESS")],
            y[:, CHANNELS.index("PLAY")],
            importance,
            length,
        )
    )
    good = np.isfinite(a).all(1) & np.isfinite(stress)
    a = a[good]
    group = stress[good] >= threshold
    person = np.array([v["writer"] for v, keep in zip(full, good, strict=True) if keep])
    unique, who = np.unique(person, return_inverse=True)
    counts = {
        "stories": len(full),
        "used": len(a),
        "writers": len(unique),
        "topTwo": int(group.sum()),
        "rest": int((~group).sum()),
    }
    if min(counts["topTwo"], counts["rest"]) < 6:
        return {
            "counts": counts,
            "control": {"rosterBound": True},
            "unavailable": "Insufficient complete observations in both strata",
        }
    indices = np.argsort(who, kind="stable")
    blocks = np.split(indices, np.cumsum(np.bincount(who))[:-1])
    means = []
    bands = []
    for second in (False, True):
        rng = np.random.default_rng(23)

        def estimate(ix, second=second):
            top = effect(a[ix[group[ix]]], second)
            rest = effect(a[ix[~group[ix]]], second)
            if top is None or rest is None:
                return np.full((3, 3), np.nan)
            return np.array((top, rest, top - rest))

        means.append(estimate(np.arange(len(a))))
        bootstrap = []
        for j in range(2000):
            if j % 25 == 0:
                check()
            draw = rng.integers(len(blocks), size=len(blocks))
            bootstrap.append(estimate(np.concatenate([blocks[i] for i in draw])))
        bands.append(np.nanpercentile(bootstrap, [2.5, 97.5], axis=0))
    for both in (means, bands):
        if not np.allclose(*both, atol=0.001, rtol=0, equal_nan=True):
            raise ValueError("Independent partial-rank estimates differ")

    def clean(a):
        if a.ndim:
            return [clean(v) for v in a]
        return float(a) if np.isfinite(a) else None

    return {
        "card": "TP104",
        "part": "c",
        "counts": counts,
        "control": {"twoBuilds": True, "resamples": 2000},
        "elapsedUnits": units,
        "topTwoThreshold": threshold,
        "rowOrder": ["top two", "rest", "top two minus rest"],
        "columns": ["sum of ten readings", "SADNESS", "PLAY"],
        "correlations": clean(means[0]),
        "interval": clean(bands[0]),
        "limit": "Story length is measured in words. Writers reported elapsed time and importance retrospectively. This table is descriptive.",
    }
