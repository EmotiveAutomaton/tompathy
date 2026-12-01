"""Descriptive TP106 regression on published country-item means with item-cluster resampling."""

import csv
import json

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_rosters import staged
from w39_source import PRIDE, verify_stage


def fit_both(x, y, item, draws, check):
    """Check frequency-weighted normal equations against expanded-row least squares."""

    def fits(count):
        weights = count[item]
        gram = x.T @ (weights[:, None] * x)
        if np.linalg.matrix_rank(gram) < x.shape[1]:
            return None
        first = np.linalg.solve(gram, x.T @ (weights * y))
        rows = np.repeat(np.arange(len(y)), weights)
        other = np.linalg.lstsq(x[rows], y[rows], rcond=None)[0]
        if not np.allclose(first, other, atol=1e-8, rtol=1e-8):
            raise ValueError("Independent item-cluster regression differs")
        return first

    n = int(item.max()) + 1
    point = fits(np.ones(n, dtype=int))
    if point is None:
        return {"available": False, "reason": "Item predictors are linearly dependent"}
    values = []
    for i, draw in enumerate(draws):
        if i % 100 == 0:
            check()
        coef = fits(np.bincount(draw, minlength=n))
        if coef is not None:
            values.append(coef)
    limits = np.quantile(values, [0.025, 0.975], axis=0)
    return {
        "available": True,
        "coefficients": point.tolist(),
        "lower": limits[0].tolist(),
        "upper": limits[1].tolist(),
        "usableDraws": len(values),
        "attemptedDraws": len(draws),
    }


def measure(week, card, check):
    if card != "TP106":
        raise ValueError("Unexpected pride card")
    source = verify_stage(PRIDE, check)
    roster = staged(week, PRIDE)
    folder = week / "jobs/Q44" / PRIDE
    rec = lane.read(folder / "done.json")
    require_pin(folder / "rows.jsonl", rec["rowsPin"])
    roles = ("B", "C")
    skills = {}
    with (folder / "rows.jsonl").open(encoding="utf8") as stream:
        for item, answer in zip(roster, map(json.loads, stream), strict=True):
            if answer["id"] != item["id"] or item["id"] in skills:
                raise ValueError("Blind item identity or order differs")
            skills[item["id"]] = [answer["values"][k + "-skill"] for k in roles]
    rows = []
    with (source / "pride-shame-item-statistics.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        for row in csv.DictReader(stream):
            if (
                row["source"] == "10.1073/pnas.1614389114"
                and row["emotion"].lower() == "pride"
            ):
                code = int(row["item_number"])
                rows.append(
                    (code, float(row["valuation_mean"]), float(row["emotion_mean"]))
                )
    code, valuation, pride = np.asarray(rows).T
    code = code.astype(int) - 1
    if (
        len(skills) != 25
        or len(rows) != 400
        or not np.array_equal(np.bincount(code), np.full(25, 16))
    ):
        raise ValueError("Published item support differs")
    if not np.isfinite([valuation, pride]).all() or not (
        min(valuation.min(), pride.min()) >= 1
        and max(valuation.max(), pride.max()) <= 7
    ):
        raise ValueError("Published item mean outside its scale")
    item_table = []
    for i in range(25):
        use = code == i
        row = {
            "item": i + 1,
            "valuation": float(valuation[use].mean()),
            "pride": float(pride[use].mean()),
        }
        for j, role in enumerate(roles):
            answer = skills[f"pride-item-{i + 1}"][j]
            row[role] = None if answer is None else answer["skill"]
        item_table.append(row)
    fits = {}
    for role in roles:
        score = np.array(
            [i[role] if i[role] is not None else np.nan for i in item_table]
        )
        if np.any(np.isfinite(score) & ((score < 1) | (score > 7))):
            raise ValueError("Skill outside the saved question's scale")
        use = np.isfinite(score[code])
        _, idx = np.unique(code[use], return_inverse=True)
        n = len(np.unique(idx))
        if n < 3:
            fits[role] = {"available": False, "items": n, "rows": int(use.sum())}
            continue
        x = np.column_stack((np.ones(use.sum()), valuation[use], score[code[use]]))
        draws = np.random.default_rng(23).integers(n, size=(2000, n))
        fits[role] = dict(
            fit_both(x, pride[use], idx, draws, check), items=n, rows=int(use.sum())
        )
    return {
        "card": card,
        "counts": {"countryItems": 400, "items": 25, "publishedRowsPerItem": 16},
        "control": {
            "independentRegression": True,
            "itemRosterBound": True,
            "valuationPrideCorrelation": float(np.corrcoef(valuation, pride)[0, 1]),
        },
        "tables": {
            "columnOrder": ["intercept", "valuation", "skill"],
            "itemMeans": item_table,
            "regressions": fits,
        },
        "limit": "Descriptive. The 25 published items were not selected to separate skill from valuation. Each reader is reported independently.",
    }
