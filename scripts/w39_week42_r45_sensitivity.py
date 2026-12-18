"""Block 134. Exploratory checks on the frozen block 133 populations."""

import hashlib
import time

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r45_followup import (
    checked_interval,
    coping_counts,
    rank_effects,
    style_panel,
)

PLAN = "docs/exchange/r42/block-134/EXPLORATORY.md"
PIN = "40ae55526368eae3df0d22c2f8f1797aa95a2b01f7b5a44bd47ce9a570c59b45"
CHECKS = {
    "TP207-overlap": "TP207-dialogues",
    "TP202-split": "TP202-style",
    "TP206-third": "TP206-held",
}


def recall_gaps(table, weights):
    """Last axes are position, label multiplicity and [positives, recognised]."""
    n, hit = table[..., 0], table[..., 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        raw = hit.sum(-1) / n.sum(-1)
        standardised = (hit / n) @ weights
    diff = raw[..., 0] - raw[..., 1]
    adj = standardised[..., 0] - standardised[..., 1]
    return np.stack((diff, adj, adj - diff), axis=-1)


def overlap(w, parent, check):
    from w39_week42_negotiation16 import project
    from w39_week42_r45_reader import values45

    source = w.parent / "readers/data/casino/data/casino.json"
    require_pin(source, lane.read(w / "cards/TP198-bind/result.json")["sourcePin"])
    turns, labels = project(source.read_text(encoding="utf8"))
    codes = values45(w, "G67", check)
    assert len(turns) == len(codes) == len(labels) == 11919
    grouped = {}
    for i, ((key, *_), label) in enumerate(zip(turns, labels, strict=True)):
        if label is None:
            continue
        t = grouped.setdefault(key, np.zeros((2, 2, 2), dtype=int))
        if "small-talk" not in label:
            continue
        edge = (
            i == 0
            or turns[i - 1][0] != key
            or i == len(turns) - 1
            or turns[i + 1][0] != key
        )
        assert codes[i] in ("YES", "NO")
        t[int(not edge), int(len(label) > 1)] += (1, int(codes[i] == "YES"))
    cells = np.stack(list(grouped.values()))
    total = cells.sum(0)
    assert len(cells) == parent["dialogues"] == 396 and total[..., 0].sum() == 1054
    rows = []
    for pos, r in enumerate(parent["rows"][1:]):
        assert total[pos].sum(0).tolist() == [r[1] + r[3], r[1]]
        for j, kind in enumerate(["Only", "Multiple"]):
            n, hit = map(int, total[pos, j])
            rows.append(
                [
                    r[0],
                    kind,
                    n,
                    hit,
                    n / int(total[pos, :, 0].sum()),
                    hit / n if n else None,
                ]
            )
    weights = total[..., 0].sum(0) / 1054
    point = recall_gaps(total, weights)
    rng = np.random.default_rng(2072)
    samples = []
    for _ in range(50):
        check()
        draw = cells[rng.integers(len(cells), size=(100, len(cells)))].sum(1)
        samples.append(recall_gaps(draw, weights))
    draws = np.vstack(samples)
    gaps = []
    for i, name in enumerate(["Raw", "Standardised", "Change"]):
        valid = np.isfinite(draws[:, i])
        lo, hi = (
            checked_interval(draws[valid, i]).tolist() if valid.any() else (None, None)
        )
        gaps.append(
            [
                name,
                float(point[i]) if np.isfinite(point[i]) else None,
                lo,
                hi,
                int((~valid).sum()),
            ]
        )
    return {
        "rows": rows,
        "weights": weights.tolist(),
        "gaps": gaps,
        "draws": 5000,
        "dialogues": len(cells),
    }


def adjusted(a):
    return rank_effects(a)[:, 1]


def split_gap(a, mask):
    return float(abs(adjusted(a[mask])[0] - adjusted(a[~mask])[0]))


def split_study(w, parent, check):
    panel, people, _ = style_panel(w, check)
    values, mask = panel[:, :-1], panel[:, -1] == 0
    assert (
        people == parent["people"]
        and len(values) == parent["complete"] == 994
        and mask.sum() == 494
    )
    expected = [r[4] for r in parent["rows"] if r[2] == "Also hold other six"]
    points = np.r_[adjusted(values), adjusted(values[mask]), adjusted(values[~mask])]
    np.testing.assert_allclose(points, expected, rtol=0, atol=1e-10)
    observed = split_gap(values, mask)
    rng = np.random.default_rng(2022)
    gaps = []
    for i in range(2000):
        if i % 30 == 0:
            check()
        gaps.append(split_gap(values, rng.permutation(mask)))
    paired = []
    for i in range(2000):
        if i % 30 == 0:
            check()
        c, o = adjusted(values[rng.integers(len(values), size=len(values))])
        paired.append(c - o)
    count = int(np.sum(np.asarray(gaps) >= observed))
    return {
        "people": len(values),
        "links": points.tolist(),
        "observed": observed,
        "median": float(np.median(gaps)),
        "q95": float(np.quantile(gaps, 0.95)),
        "asLarge": count,
        "fraction": (count + 1) / 2001,
        "difference": float(points[0] - points[1]),
        "interval": checked_interval(np.asarray(paired)).tolist(),
        "draws": 2000,
    }


def folds(keys):
    if len(set(keys)) != len(keys):
        raise ValueError("Expected unique people")
    order = sorted(
        range(len(keys)),
        key=lambda i: hashlib.sha256(("TP206-third:" + str(keys[i])).encode()).digest(),
    )
    group = np.empty(len(keys), dtype=int)
    group[order] = np.arange(len(keys)) % 5
    return group


def forecasts(counts, group, h):
    from w39_week42_r45_b import fit45

    train = counts[group != h].sum(axis=0)
    if np.any(train <= 0):
        raise ValueError("Empty training cell")
    b2, p2 = fit45(train, "b2")
    b3, p3 = fit45(train, "b3")
    if b3["dev"] > b2["dev"] + 1e-6:
        raise ValueError("Rank three failed nesting")
    probs = np.stack([p2, p3, (train + 0.5) / (train.sum(axis=1, keepdims=True) + 2.5)])
    assert np.all(probs > 0) and np.allclose(probs.sum(axis=2), 1)
    return probs


def savings(t):
    losses = t[..., :3] / t[..., 3:]
    return losses[..., :2] - losses[..., 1:]


def third(w, parent, check):
    keys, counts = coping_counts(w, check)
    assert [len(keys), counts.sum()] == parent["rows"][0][2:4] == [1096, 6343]
    assert (counts.sum((1, 2)) > 0).all()
    group = folds(keys)
    rng = np.random.default_rng(2063)
    sums = np.zeros((2000, 4))
    rows = []
    pooled = np.zeros(4)
    for h in range(5):
        check()
        probs = forecasts(counts, group, h)
        test = counts[group == h]
        losses = np.einsum("pij,mij->pm", test, -np.log(probs))
        unit = np.column_stack([losses, test.sum((1, 2))])
        t = unit.sum(0)
        rows.append(
            [
                f"Fold {h + 1}",
                len(test),
                int(t[3]),
                *(t[:3] / t[3]).tolist(),
                *savings(t).tolist(),
            ]
        )
        pooled += t
        for start in range(0, 2000, 100):
            check()
            sums[start : start + 100] += unit[
                rng.integers(len(unit), size=(100, len(unit)))
            ].sum(1)
    assert pooled[3] == 6343 and sum(r[1] for r in rows) == 1096
    rows.insert(
        0,
        [
            "Pooled",
            len(keys),
            int(pooled[3]),
            *(pooled[:3] / pooled[3]).tolist(),
            *savings(pooled).tolist(),
        ],
    )
    return {
        "rows": rows,
        "intervals": checked_interval(savings(sums)).T.tolist(),
        "draws": 2000,
    }


def sensitivity(w, name, check):
    start = time.monotonic()
    root = w.parents[1]
    require_pin(root / PLAN, PIN)
    parent = CHECKS[name]
    source = root / f"docs/exchange/r42/block-133/results/{parent}.json"
    receipt = lane.read(source)
    assert receipt["unit"] == parent
    op = {"TP207-overlap": overlap, "TP202-split": split_study, "TP206-third": third}[
        name
    ]
    result = op(w, receipt["aggregate"], check)
    check()
    return dict(
        result,
        parent=parent,
        parentPin=lane.pin(source),
        registrationPin=PIN,
        exploratory=True,
        seconds=time.monotonic() - start,
    )
