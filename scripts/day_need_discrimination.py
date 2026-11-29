"""TP88 within-word rank-sum AUCs and rotated comparison."""

import numpy as np
from day_need import NEEDS
from rapid_nulls import heads
from scipy.stats import rankdata
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def layout(target, word, minimum):
    strata = [np.flatnonzero(word == w) for w in np.unique(word)]
    cells = {}
    for j, name in enumerate(NEEDS):
        if name == "none" or np.count_nonzero(target == j) < minimum:
            continue
        positive = [target[ix] == j for ix in strata]
        counts = [int(mask.sum()) for mask in positive]
        pairs = sum(n * (len(ix) - n) for ix, n in zip(strata, counts, strict=True))
        cells[name] = (positive, sum(n * (n + 1) / 2 for n in counts), pairs)
    return strata, cells


def ranks(scores, strata, cells):
    ranks_by_word = [rankdata(scores[ix], axis=0) for ix in strata]
    values = {}
    for need, (positive, base, pairs) in cells.items():
        if pairs:
            positives = sum(
                r[mask].sum(axis=0)
                for r, mask in zip(ranks_by_word, positive, strict=True)
            )
            values[need] = (positives - base) / pairs
    return values


def measure(
    x, tag, word, target, check, emit, rotations=1000, minimum=200, restored=None
):
    names = [
        "competence",
        "meaning",
        "belonging",
        "respect",
        "body",
        "savings",
        "romance",
    ]
    group_ids = ["N1", "N2", "N3", "N4", "N6"]
    groups = [
        [i for i, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == g] for g in group_ids
    ]
    groups += [[TAGS.index(k)] for k in names[-2:]]
    valid = target >= 0
    strata, cells = layout(target[valid], word[valid], minimum)
    points = {}
    bank = {k: [] for k in cells}
    for index in range(-1, rotations):
        check()
        rows = restored(index) if restored is not None else None
        if rows is None:
            weight = tag if index < 0 else heads(tag, "TP88", "rot", index)
            linear = x @ weight.T
            std = linear.std(axis=0)
            if not np.isfinite(std).all() or np.any(std <= 0):
                raise ValueError("Undefined source tag scale")
            scaled = (linear - linear.mean(axis=0)) / std
            scores = np.column_stack([scaled[:, ix].mean(axis=1) for ix in groups])
            rows = ranks(scores[valid], strata, cells)
        elif set(rows) != {k for k, cell in cells.items() if cell[2]} or any(
            value.shape != (len(names),)
            or not np.isfinite(value).all()
            or np.any((value < 0) | (value > 1))
            for value in rows.values()
        ):
            raise ValueError(
                "Saved orientation has different cells, dimensions or AUCs"
            )
        for k, values in rows.items():
            if index < 0:
                points[k] = values
            else:
                bank[k].append(values)
        emit(index, rows)
    out = {}
    for j, need in enumerate(NEEDS):
        if need == "none":
            continue
        total = int(np.count_nonzero(target == j))
        row = {
            "named": total,
            "eligible": total >= minimum,
            "pairs": None,
            "scores": {},
        }
        out[need] = row
        if need not in cells:
            continue
        row["pairs"] = cells[need][2]
        if need not in points:
            continue
        for i, label in enumerate(names):
            if i >= 5 and (need, label) not in (
                ("money", "savings"),
                ("romance", "romance"),
            ):
                continue
            v = float(points[need][i])
            low, high = np.quantile(np.asarray(bank[need])[:, i], [0.025, 0.975])
            row["scores"][label] = {
                "auc": v,
                "band": [float(low), float(high)],
                "above": bool(v > high),
            }
        top = max(points[need][:5])
        row["highest"] = [
            s for s, val in zip(names[:5], points[need][:5], strict=True) if val == top
        ]
        if need in ("respect", "body", "belonging"):
            row["ownLeadsAbove"] = (
                row["highest"] == [need] and row["scores"][need]["above"]
            )
    return out
