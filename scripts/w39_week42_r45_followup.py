"""Exploratory block 133. Saved answers only. No confirmation endpoint is opened."""

import time

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import rankdata
from w39_week42_event_plain import half_mask

PLAN = "docs/exchange/r42/block-133/EXPLORATORY.md"
PIN = "2c71d940d89f92e8dc1740810b5d5af5c87604d6afa02480f871dc085cd833b8"
PARENTS = {
    "TP207-dialogues": (132, "TP207-confirm"),
    "TP209-missing": (123, "TP209-cal"),
    "TP202-style": (127, "TP202-sadness-second"),
    "TP206-held": (123, "TP206-fits"),
}


def metrics(cells):
    """Cells in TP, FP, FN, TN order. The first index can be a draw axis."""
    tp, fp, fn, tn = np.moveaxis(np.asarray(cells, dtype=float), -1, 0)
    n = tp + fp + fn + tn
    expected = (tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.stack(
            [
                (n * (tp + tn) - expected) / (n * n - expected),
                tp / (tp + fp),
                tp / (tp + fn),
            ],
            axis=-1,
        )


def checked_interval(draws):
    if not np.isfinite(draws).all():
        raise ValueError("Undefined bootstrap statistic")
    return np.quantile(draws, [0.025, 0.975], axis=0)


def agreement(cells, check):
    """Rows represent dialogues, with separate boundary and interior tables."""
    tables = np.concatenate((cells.sum(axis=1, keepdims=True), cells), axis=1)
    totals = tables.sum(axis=0)
    drop = metrics(totals[0] - tables[:, 0])[:, 0]
    if not np.isfinite(drop).all():
        raise ValueError("Undefined deletion estimate")
    rng = np.random.default_rng(207)
    draws = []
    for _ in range(50):
        check()
        idx = rng.integers(len(cells), size=(100, len(cells)))
        draws.append(metrics(tables[idx].sum(axis=1)))
    lo, hi = checked_interval(np.concatenate(draws))
    rows = []
    for i, name in enumerate(("All", "First or last", "Interior")):
        row = [name, *totals[i].tolist()]
        for j, val in enumerate(metrics(totals[i])):
            row.extend(map(float, (val, lo[i, j], hi[i, j])))
        rows.append(row)
    return {
        "rows": rows,
        "dialogues": len(cells),
        "dropsAtBar": int((drop >= 0.60).sum()),
        "dropRange": [float(drop.min()), float(drop.max())],
        "draws": 5000,
    }


def dialogues(w, parent, check):
    from w39_week42_negotiation16 import project
    from w39_week42_r45_reader import values45

    require_pin(w / "jobs/G67/done.json", parent["readerPin"])
    source = w.parent / "readers/data/casino/data/casino.json"
    require_pin(source, lane.read(w / "cards/TP198-bind/result.json")["sourcePin"])
    turns, labels = project(source.read_text(encoding="utf8"))
    codes = values45(w, "G67", check)
    assert len(turns) == len(codes) == len(labels) == 11919
    # The positions use all ordinary turns. An unlabelled boundary stays missing.
    grouped = {}
    for i, ((key, *_), label) in enumerate(zip(turns, labels, strict=True)):
        if label is None:
            continue
        edge = (
            i == 0
            or turns[i - 1][0] != key
            or i == len(turns) - 1
            or turns[i + 1][0] != key
        )
        assert codes[i] in ("YES", "NO")
        column = 2 * int(codes[i] == "NO") + int("small-talk" not in label)
        grouped.setdefault(key, np.zeros((2, 4), dtype=int))[int(not edge), column] += 1
    cells = np.stack(list(grouped.values()))
    assert len(cells) == 396 and cells.sum() == parent["annotated"] == 4615
    assert abs(metrics(cells.sum(axis=(0, 1)))[0] - parent["gate"]["kappa"]) < 1e-12
    return agreement(cells, check)


def bounds(gate):
    n, a, b, m = (gate[k] for k in ("n", "marked", "otherSide", "missing"))
    candidates = [
        [i, a - i, b - i, n - a - b + i]
        for i in range(max(0, a + b - n), min(a, b) + 1)
    ]
    exact = [c for c in candidates if abs(metrics(c)[0] - gate["kappa"]) < 1e-12]
    if len(exact) != 1:
        raise ValueError("Ambiguous aggregate table")
    tp, fp, fn, tn = exact[0]
    extra = [
        [i, j, k, m - i - j - k]
        for i in range(m + 1)
        for j in range(m - i + 1)
        for k in range(m - i - j + 1)
    ]
    kappas = metrics(np.array(extra) + exact[0])[:, 0]
    assert np.isfinite(kappas).all()
    return {
        "observed": exact[0],
        "compared": n,
        "missing": m,
        "completions": len(extra),
        "positive": 2 * tp / (2 * tp + fp + fn),
        "negative": 2 * tn / (2 * tn + fp + fn),
        "kappa": gate["kappa"],
        "low": float(kappas.min()),
        "high": float(kappas.max()),
    }


def rank_effects(a):
    """Partial Spearman statistics, reranking all columns in each sample."""
    ranks = rankdata(a, axis=0)
    y, other, length = ranks[:, 0], ranks[:, 1], ranks[:, 2]
    signals = ranks[:, 3:]

    def links(outcome, controls):
        design = np.column_stack([np.ones(len(y)), *controls])
        z = np.column_stack([outcome, signals])
        z -= design @ np.linalg.lstsq(design, z, rcond=None)[0]
        norms = np.linalg.norm(z, axis=0)
        if np.any(norms < 1e-8):
            raise ValueError("Constant residual")
        z /= norms
        return z[:, 0] @ z[:, 1:]

    base = links(y, [length])
    adjusted = links(y, [length, other])
    return np.stack([base, adjusted, adjusted - base, links(other, [length])], axis=1)


def style_panel(w, check):
    from w39_week42_r44_panels import CHANNELS, second
    from w39_week42_r45_contrast import standard

    assert lane.read(w / "cards/TP212-ints/result.json")["direction"] == 1
    f, who, y, length, _, ten = second(w, check, False)
    observed = np.sum((f == "sadness") & np.isfinite(y))
    split = half_mask(who, 1)
    z = standard(ten)
    j = CHANNELS.index("SADNESS")
    contrast = z[:, j] - np.delete(z, j, axis=1).mean(axis=1)
    people = {}
    for i, person in enumerate(who):
        people.setdefault(person, []).append(i)
    selected = []
    for indices in people.values():
        if (
            len(indices) != 7
            or len(set(f[indices])) != 7
            or not np.isfinite(y[indices]).all()
        ):
            continue
        (i,) = [ii for ii in indices if f[ii] == "sadness"]
        other = np.mean([y[ii] for ii in indices if ii != i])
        selected.append([y[i], other, length[i], contrast[i], z[i, j], split[i]])
    return np.asarray(selected), len(people), observed


def style(w, parent, check):
    a, total, observed = style_panel(w, check)
    assert observed == parent["rows"][0]["n"]
    rng = np.random.default_rng(202)
    rows = []
    for title, part in [
        ("All", a),
        ("Half 1", a[a[:, -1] == 0]),
        ("Half 2", a[a[:, -1] == 1]),
    ]:
        values = part[:, :-1]
        point = rank_effects(values)
        draws = []
        for rep in range(2000):
            if rep % 50 == 0:
                check()
            draws.append(rank_effects(values[rng.integers(len(part), size=len(part))]))
        lo, hi = checked_interval(draws)
        for col, label in enumerate(("Contrast", "Own")):
            for k, title2 in enumerate(
                (
                    "Length held",
                    "Also hold other six",
                    "Adjusted minus initial",
                    "Other six as target",
                )
            ):
                rows.append(
                    [
                        title,
                        label,
                        title2,
                        len(part),
                        float(point[col, k]),
                        float(lo[col, k]),
                        float(hi[col, k]),
                    ]
                )
    return {
        "people": total,
        "complete": len(a),
        "excluded": total - len(a),
        "rows": rows,
        "draws": 2000,
    }


def held_losses(counts, split, check):
    """One count matrix per respondent. Neither fit sees its test people."""
    from w39_week42_r45_b import MODELS, fits45

    names = [*MODELS, "table"]
    losses = np.full((len(counts), len(names)), np.nan)
    if set(np.unique(split)) != {0, 1}:
        raise ValueError("Two disjoint halves required")
    for h in (0, 1):
        check()
        train = counts[split != h].sum(axis=0)
        if np.any(train <= 0):
            raise ValueError("Empty training cell")
        fits = fits45(train)
        probs = np.stack(
            [fits[k][1] for k in MODELS]
            + [(train + 0.5) / (train.sum(axis=1, keepdims=True) + 2.5)]
        )
        assert np.all(probs > 0) and np.allclose(probs.sum(axis=2), 1)
        losses[split == h] = np.einsum(
            "pij,mij->pm", counts[split == h], -np.log(probs)
        )
    assert np.isfinite(losses).all()
    return names, losses


def coping_counts(w, check):
    from w39_week42_r45 import rowdata
    from w39_week42_r45_b import COUNTS

    _, fields, roster, _ = rowdata(w, check)
    who = np.array([row[1] for row in roster])
    keys, ix = np.unique(who, return_inverse=True)
    counts = np.zeros((len(keys), 6, 5), dtype=int)
    for i, (feeling, coping) in enumerate(
        zip(fields["EMOT"], fields["COPING"], strict=True)
    ):
        if int(feeling) in range(2, 8) and coping in ("1", "2", "3", "4", "5"):
            counts[ix[i], int(feeling) - 2, int(coping) - 1] += 1
    if not np.array_equal(counts.sum(axis=0), COUNTS[:6]):
        raise ValueError("Coping margins disagree with TP206")
    return keys, counts


def held(w, parent, check):
    assert "b2" in parent["fits"]
    keys, counts = coping_counts(w, check)
    split = half_mask(keys, 1).astype(int)
    sizes = counts.sum(axis=(1, 2))
    ok = sizes > 0
    groups = split[ok]
    names, losses = held_losses(counts[ok], groups, check)
    totals = np.column_stack([losses, sizes[ok]])

    def mean_loss(t):
        return t[..., :-1] / t[..., -1:]

    def savings(t):
        return t - t[..., names.index("b2"), None]

    rng = np.random.default_rng(206)
    parts, draws = [], []
    for h in (0, 1):
        a = totals[groups == h]
        parts.append(a)
        batches = []
        for _ in range(20):
            check()
            batches.append(a[rng.integers(len(a), size=(100, len(a)))].sum(axis=1))
        draws.append(np.vstack(batches))
    rows = []
    for title, part, samples in [
        ("Pooled", totals, draws[0] + draws[1]),
        ("Half 1", parts[0], draws[0]),
        ("Half 2", parts[1], draws[1]),
    ]:
        loss = mean_loss(part.sum(axis=0))
        lo, hi = checked_interval(savings(mean_loss(samples)))
        for i, model in enumerate(names):
            rows.append(
                [
                    title,
                    model,
                    len(part),
                    int(part[:, -1].sum()),
                    float(loss[i]),
                    float(savings(loss)[i]),
                    float(lo[i]),
                    float(hi[i]),
                ]
            )
    return {
        "rows": rows,
        "excluded": int((~ok).sum()),
        "draws": 2000,
        "countsMatch": True,
    }


def followup(w, name, check):
    start = time.monotonic()
    root = w.parents[1]
    require_pin(root / PLAN, PIN)
    block, parent_name = PARENTS[name]
    source = root / f"docs/exchange/r42/block-{block}/results/{parent_name}.json"
    receipt = lane.read(source)
    assert receipt["unit"] == parent_name
    parent = receipt["aggregate"]
    if name in ("TP207-dialogues", "TP209-missing"):
        assert parent["gate"]["kappa"] < 0.60 and "closed" in parent
    if name == "TP207-dialogues":
        result = dialogues(w, parent, check)
    elif name == "TP209-missing":
        result = bounds(parent["gate"])
    elif name == "TP202-style":
        result = style(w, parent, check)
    elif name == "TP206-held":
        result = held(w, parent, check)
    check()
    return dict(
        result,
        parent=parent_name,
        parentPin=lane.pin(source),
        registrationPin=PIN,
        exploratory=True,
        seconds=time.monotonic() - start,
    )
