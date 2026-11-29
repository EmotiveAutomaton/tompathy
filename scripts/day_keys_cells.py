"""TP82 tag-cell descriptions from source and within-word vector covariance matrices."""

import numpy as np
from rapid_nulls import heads
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def groups():
    mapped = {
        g: [i for i, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == g]
        for g in sorted(set(TAG_MAP_V2.values()))
    }
    return {
        **mapped,
        "power": [TAGS.index("power")],
        "order": [TAGS.index("order")],
        "savings": [TAGS.index("savings")],
        "order+serenity": [TAGS.index("order"), TAGS.index("serenity")],
    }


def center(x, label):
    sums = np.zeros((int(np.max(label)) + 1, x.shape[1]))
    np.add.at(sums, label, x)
    return x - (sums / np.bincount(label)[:, None])[label]


def directions(tag, channel, cov, groups):
    sd = np.sqrt(np.einsum("ij,ij->i", tag @ cov, tag))
    if not np.all(sd > 0):
        raise ValueError("Undefined tag standardization")
    scaled = tag / sd[:, None]
    group = np.array([scaled[v].mean(0) for v in groups.values()])
    _, s, vt = np.linalg.svd(tag, full_matrices=False)
    keep = s > s[0] * max(tag.shape) * np.finfo(float).eps
    basis = vt[keep]
    residual = channel - (channel @ basis.T) @ basis
    residual[
        np.linalg.norm(residual, axis=1) < 1e-12 * np.linalg.norm(channel, axis=1)
    ] = 0
    return np.vstack([channel, residual, group])


def values(gram, channels, g):
    diag = np.sqrt(np.maximum(gram.diagonal(), 0))
    denom = np.outer(diag, diag)
    corr = np.divide(gram, denom, out=np.full_like(gram, np.nan), where=denom > 0)
    start = 2 * channels
    keys = list(g)
    cells = corr[:start, start : start + 8]
    special = corr[
        start + keys.index("savings"),
        [start + keys.index("N4"), start + keys.index("order+serenity")],
    ]
    return np.r_[cells.ravel(), special, special[0] - special[1]]


def bootstrap(panel, people, draws, channels, g, check):
    # Whole-writer sufficient statistics retain the original centring and scale.
    n = int(people.max()) + 1
    ix = np.argsort(people, kind="stable")
    counts = np.bincount(people, minlength=n)
    segments = np.split(panel[ix], np.cumsum(counts)[:-1])
    sums = np.vstack([v.sum(0) for v in segments])
    grams = np.stack([v.T @ v for v in segments]).reshape(n, -1)
    results = []
    for start in range(0, len(draws), 16):
        check()
        weights = np.stack(
            [np.bincount(row, minlength=n) for row in draws[start : start + 16]]
        )
        totals = weights @ counts
        sum_draw = weights @ sums
        scatter = (weights @ grams).reshape(-1, panel.shape[1], panel.shape[1])
        for count, vec, cov in zip(totals, sum_draw, scatter, strict=True):
            results.append(values(cov - np.outer(vec, vec) / count, channels, g))
    return np.asarray(results)


def calculate(out, panel, d, check, nsets):
    x = d["x"].astype(float)
    xc = x - x.mean(0)
    cov = xc.T @ xc / len(x)
    y = center(x, d["word"])
    c = d["channelHeads"]
    t = d["tagHeads"]
    g = groups()
    outputs = center(d["channelOutputs"].astype(float), d["word"])
    merged = np.column_stack((outputs, y))
    scatter = merged.T @ merged / len(y)

    def complete_basis(tag_heads):
        vectors = directions(tag_heads, c, cov, g)
        basis = np.zeros((len(vectors), len(c) + x.shape[1]))
        basis[: len(c), : len(c)] = np.eye(len(c))
        basis[len(c) :, len(c) :] = vectors[len(c) :]
        return basis

    w = complete_basis(t)
    trained = values(w @ scatter @ w.T, len(c), g)
    draws = bootstrap(merged @ w.T, d["writer"], d["draws"], len(c), g, check)
    null = {}
    for family in ("iso", "rot"):
        all_rows = []
        for start in range(0, nsets, 25):
            block = []
            for j in range(start, min(nsets, start + 25)):
                check()
                target = complete_basis(heads(t, "TP82", family, j))
                block.append(values(target @ scatter @ target.T, len(c), g))
            with (out / f"{panel}-a-{family}-{start:04d}.npz").open("xb") as f:
                np.savez_compressed(f, cells=block)
            all_rows.extend(block)
        null[family] = np.asarray(all_rows)
    return trained, draws, null


def summarize(data, names):
    point, draws, controls = data
    labels = [
        f"{kind}/{ch}/{key}"
        for kind in ("plain", "perpendicular")
        for ch in names
        for key in list(groups())[:8]
    ]
    labels += ["savings/Respect", "savings/order+serenity", "savings/difference"]
    result = {}
    for i, label in enumerate(labels):
        val = point[i]
        samples = draws[:, i]
        use = np.isfinite(samples)
        row = {
            "r": float(val) if np.isfinite(val) else None,
            "interval": np.quantile(samples[use], [0.025, 0.975]).tolist()
            if use.any()
            else [None, None],
            "validDraws": int(use.sum()),
        }
        for name, bank in controls.items():
            v = bank[:, i]
            v = v[np.isfinite(v)]
            row[name] = {
                "band": np.quantile(v, [0.025, 0.975]).tolist()
                if len(v)
                else [None, None],
                "validSets": len(v),
                "percentile": float(100 * (np.mean(v < val) + 0.5 * np.mean(v == val)))
                if len(v) and np.isfinite(val)
                else None,
            }
        result[label] = row
    return result


def run(out, check, card="TP82-tag-inputs"):
    from pathlib import Path

    from day_keys_cells_check import independent, table
    from day_land_ceilings import verified
    from rapid_head_check import bound
    from word_table_lane import write

    receipt, rec, _ = verified(card)
    root = Path(".local/day-20261128") / (card + "-a")
    src = {"preparation": receipt, **rec["source"], "sets": 1000, "writerDraws": 2000}
    write(out / "input.json", src)
    results = [{}, {}]
    for name in ("ed", "envent"):
        entry = src["panels"][name]
        with np.load(
            bound(root / (name + "-keys.npz"), entry["inputPin"]), allow_pickle=False
        ) as f:
            data = dict(f)
        for k, fn, summary in ((0, calculate, summarize), (1, independent, table)):
            check()
            values = fn(out, name, data, check, 1000)
            results[k][name] = summary(values, entry["channels"])
            write(out / f"{name}-{'ab'[k]}-table.json", results[k][name])
    for k, r in zip("ab", results, strict=True):
        write(out / f"build-{k}.json", r)
    return src, results
