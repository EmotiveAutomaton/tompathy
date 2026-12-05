"""TP111 descriptive direct-reader component of the R40 carry."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_leg40 import write
from w39_rosters import staged
from w39_source import SCALES, WAVES
from w39_worry_followup import load_answers, paired


def spread(waves):
    profile = np.asarray(waves, dtype=float).mean(axis=0)
    value = np.std(profile)
    independent = np.sqrt(np.mean((profile[:, None] - profile[None, :]) ** 2) / 2)
    if not np.isclose(value, independent, atol=1e-12):
        raise ValueError("Independent nine-scale spread differs")
    return float(value)


def profile_rows(reports, answers):
    cells = defaultdict(dict)
    for row, answer in zip(reports, answers, strict=True):
        who = row["writer"]
        wave, form = int(row["wave"]), row["kind"]
        if wave not in (1, 2, 3) or form not in ("long", "short") or (wave, form) in cells[who]:
            raise ValueError("Unexpected person-wave-text cell")
        truth = tuple(row["measures"].get(k) for k in SCALES)
        cells[who][wave, form] = (truth, answer)
    pairs = []
    for records in cells.values():
        if len(records) != 6:
            continue
        ratings, readings = [], []
        for wave in (1, 2, 3):
            (truth, left), (duplicate, right) = (records[wave, f] for f in ("long", "short"))
            if truth != duplicate:
                raise ValueError("The two forms have different writer ratings")
            try:
                original = np.asarray(truth, dtype=float)
            except (TypeError, ValueError):
                continue
            if not np.isin(original, range(1, 10)).all() or left is None or right is None:
                continue
            both = np.array([[a[k] for k in SCALES] for a in (left, right)], dtype=float)
            if not np.isfinite(both).all():
                raise ValueError("Invalid saved direct answer")
            ratings.append(original)
            readings.append(np.mean(both, axis=0))
        if len(ratings) == 3:
            pairs.append((spread(ratings), spread(readings)))
    return np.asarray(pairs).reshape(-1, 2), len(cells)


def measure(week, check):
    reports = [row for row in staged(week, WAVES) if row["kind"] in ("long", "short")]
    tables, pins = {}, {}
    for role, job in (("B", "Q40"), ("W", "G21")):
        check()
        folder = week / "jobs" / job / WAVES
        answers = load_answers(folder, reports, role + "-direct")
        pairs, total = profile_rows(reports, answers)
        tables[role] = paired(pairs, np.arange(len(pairs)), check)
        tables[role]["excludedWriters"] = total - len(pairs)
        pins[job] = lane.pin(folder / "done.json")
    write(week / "cards/TP128-direct-spread/result.json", {
        "card": "TP128-direct-spread", "sourcePins": pins, "namedScales": list(SCALES),
        "writers": total, "reports": len(reports), "tables": tables, "rotatedBand": None,
        "scope": "Each writer contributes once. Average the two reader forms within wave, then the three waves equally for each named scale. Take the population standard deviation across nine scale means. Require complete truth and both forms in all three waves for each reader separately.",
        "limit": "A wide spread can reflect scale use. Direct reader judgments have no rotatable head. Seven named scales have fixed matches and two lack them. The nine-head rotated comparison remains unavailable.",
    })
    return 0
