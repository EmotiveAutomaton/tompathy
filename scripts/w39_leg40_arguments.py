"""Bind the two TP127 readers to the private, blinded argument roster."""

import gzip
import json
from collections import defaultdict

import word_table_lane as lane


def roster_ids(week):
    folder = week / "leg40/inputs"
    marker = folder / "tp127-blind.json"
    path = folder / "tp127-blind.jsonl.gz"
    gate = lane.read(week / "cards/TP127-prior/result.json")
    manifest = lane.read(marker)
    if (
        gate["qualified"] is not True
        or gate["manifestPin"] != lane.pin(marker)
        or gate["blindPin"] != manifest["pin"]
        or lane.pin(path) != manifest["pin"]
        or manifest["file"] != path.name
    ):
        raise ValueError("TP127 roster qualification or source binding differs")
    with gzip.open(path, "rt", encoding="utf8") as stream:
        ids = [json.loads(line)["id"] for line in stream]
    if (
        len(set(ids)) != len(ids)
        or len(ids) != manifest["rows"]
        or len(ids) != gate["comments"]
    ):
        raise ValueError("TP127 roster cardinality differs")
    return ids


def scores(week, job, ids):
    role = {"G32": "W", "Q56": "B"}[job]
    field = role + "-r40_argument"
    folder = week / "jobs" / job
    receipt = lane.read(folder / "done.json")
    path = folder / "rows.jsonl"
    if lane.pin(path) != receipt["rowsPin"] or receipt["rows"] != len(ids):
        raise ValueError("TP127 completed response ledger differs")
    values = {}
    with path.open(encoding="utf8") as stream:
        for key, line in zip(ids, stream, strict=True):
            row = json.loads(line)
            if (
                set(row) != {"id", "values"}
                or row["id"] != key
                or set(row["values"]) != {field}
            ):
                raise ValueError("TP127 response fields or order differ")
            value = row["values"][field]
            if value is not None:
                if (
                    set(value) != {"argument"}
                    or type(value["argument"]) is not int
                    or not 1 <= value["argument"] <= 7
                ):
                    raise ValueError("TP127 score is outside the registered field")
                value = value["argument"]
            values[key] = value
    return values


def agreement(left, right):
    import numpy as np

    common = [k for k in left if left[k] is not None and right[k] is not None]
    result = {
        "commonValid": len(common),
        "validB": sum(v is not None for v in left.values()),
        "validW": sum(v is not None for v in right.values()),
        "medianB": None,
        "medianW": None,
        "kappa": None,
        "tableLowHigh": None,
        "qualified": False,
    }
    if not common:
        return result
    values = np.array([[left[k], right[k]] for k in common])
    medians = np.median(values, axis=0)
    high = values > medians
    cells = np.bincount(2 * high[:, 0].astype(int) + high[:, 1], minlength=4).reshape(
        2, 2
    )
    n = len(common)
    expected = int(cells.sum(axis=1) @ cells.sum(axis=0))
    denominator = n * n - expected
    kappa = (n * int(cells.trace()) - expected) / denominator if denominator else None
    result.update(
        medianB=float(medians[0]),
        medianW=float(medians[1]),
        kappa=kappa,
        tableLowHigh=cells.tolist(),
        qualified=kappa is not None and kappa >= 0.60,
    )
    return result


def conditional_fit(differences, weights):
    """One awarded and one unawarded reply per stratum, conditioned on one award."""
    import numpy as np
    from scipy.special import expit

    if len(differences) == 0:
        return None
    active = weights > 0
    x = differences[active]
    weights = weights[active]
    if len(x) == 0 or np.linalg.matrix_rank(x) != x.shape[1]:
        return None
    beta = np.zeros(x.shape[1])
    for _ in range(80):
        logits = x @ beta
        error = expit(-logits)
        score = x.T @ (weights * error)
        info = x.T @ ((weights * error * expit(logits))[:, None] * x)
        if np.linalg.matrix_rank(info) != len(beta):
            return None
        step = np.linalg.solve(info, score)
        if np.max(np.abs(step)) < 1e-8:
            return beta
        old_loss = weights @ np.logaddexp(0, -logits)
        scale = 1.0
        while (
            weights @ np.logaddexp(0, -(x @ (beta + scale * step))) > old_loss + 1e-10
        ):
            scale *= 0.5
            if scale < 1e-10:
                return None
        beta += scale * step
    return None


def matched_fit(differences, threads, check, columns=2):
    import numpy as np
    from scipy.optimize import least_squares
    from scipy.special import expit

    x = np.array(differences, dtype=float).reshape(-1, columns)
    names, groups = np.unique(threads, return_inverse=True)
    point = conditional_fit(x, np.ones(len(x)))
    result = {
        "pairs": len(x),
        "threads": len(names),
        "logOddsCoefficients": None,
        "interval95": None,
        "attemptedDraws": 0,
        "finiteDraws": 0,
    }
    if point is None:
        return result
    result["logOddsCoefficients"] = point.tolist()
    # Independent solve of the matched likelihood score using the trust-region method.
    independent = least_squares(
        lambda beta: x.T @ expit(-(x @ beta)),
        np.zeros(x.shape[1]),
        xtol=1e-12,
        ftol=1e-12,
        gtol=1e-12,
    )
    result["secondBuildMaxAbsoluteDifference"] = float(
        np.max(np.abs(independent.x - point))
    )
    result["secondBuildWithin1eMinus6"] = bool(
        independent.success and np.allclose(independent.x, point, rtol=0, atol=1e-6)
    )
    draws = []
    rng = np.random.default_rng(23)
    for i in range(2000):
        if i % 25 == 0:
            check()
        counts = np.bincount(
            rng.integers(len(names), size=len(names)), minlength=len(names)
        )
        value = conditional_fit(x, counts[groups])
        if value is not None:
            draws.append(value)
    result.update(attemptedDraws=2000, finiteDraws=len(draws))
    if len(draws) == 2000:
        result["interval95"] = np.quantile(draws, [0.025, 0.975], axis=0).T.tolist()
    return result


def measure(week, check):
    from w39_leg40 import write

    ids = roster_ids(week)
    panels = {
        role: scores(week, job, ids) for role, job in (("B", "Q56"), ("W", "G32"))
    }
    gate = agreement(panels["B"], panels["W"])
    manifest = week / "leg40/inputs/tp127-blind.json"
    pairs_file = manifest.with_name("tp127-pairs.jsonl.gz")
    if lane.pin(pairs_file) != lane.read(manifest)["pairInfoPin"]:
        raise ValueError("TP127 private pair binding differs")
    groups = defaultdict(list)
    seen = set()
    with gzip.open(pairs_file, "rt", encoding="utf8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["id"] in seen:
                raise ValueError("Repeated comment in TP127 pairs")
            seen.add(row["id"])
            groups[row["pair"]].append(row)
    if seen != set(ids):
        raise ValueError("TP127 pairs and blind roster differ")
    controls = ("B", "W") if gate["qualified"] else ("length",)
    designs = {role: ([], []) for role in controls}
    for pair in groups.values():
        if len(pair) != 2 or {r["award"] for r in pair} != {1, 0}:
            raise ValueError("TP127 pair outcomes differ")
        win, lose = sorted(pair, key=lambda r: -r["award"])
        if (
            win["conversation"] != lose["conversation"]
            or win["author"] == lose["author"]
        ):
            raise ValueError("Invalid within-thread pair")
        common = all(panels[role][r["id"]] is not None for r in pair for role in panels)
        for role, (x, threads) in designs.items():
            if role == "length":
                delta = (win["words"] - lose["words"]) / 100
            elif common:
                delta = panels[role][win["id"]] - panels[role][lose["id"]]
            else:
                continue
            x.append([win["earlier"] - lose["earlier"], delta])
            threads.append(win["conversation"])
    result = {
        "card": "TP127-primary",
        "comments": len(ids),
        "pairs": len(groups),
        "agreement": gate,
        "fits": {
            role: matched_fit(x, threads, check)
            for role, (x, threads) in designs.items()
        },
        "pins": {
            job: lane.pin(week / "jobs" / job / "done.json") for job in ("Q56", "G32")
        },
        "pairInfoPin": lane.pin(pairs_file),
        "manifestPin": lane.pin(manifest),
        "scope": "Medians use the common valid comments. Ties fall in the lower category. On agreement, each reader supplies a separate quality control on common complete pairs. Otherwise use length in hundreds of words on all pairs. Coefficients are log odds per earlier visible award and per control unit. Percentile intervals use 2,000 whole-thread resamples; all must yield finite estimates.",
        "limit": "One poster's award is the outcome. The two models rate argument quality. The full D1 language columns and D2 follow-up are separate measurements.",
    }
    check()
    write(week / "cards/TP127-primary/result.json", result)
    return 0
