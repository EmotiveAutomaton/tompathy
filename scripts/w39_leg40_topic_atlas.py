"""TP133 fold-specific descriptive need profiles and held-out writer ratings."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import NEEDS
from w39_leg40 import write
from w39_leg40_topics import NAMES, marks, source_panel
from w39_source import COSO


def profiles(labels, values, count, level_count):
    need, direction = values["need"], values["direction"]
    marked = (need != -1) & (direction >= 0) & (direction <= 2)
    labels = labels[marked]
    counts = np.bincount(labels, minlength=count)
    direction = (direction[marked] == 1).astype(int) - (direction[marked] == 2)
    data = []
    for level in range(level_count):
        weights = (need[marked] == level) * direction
        total = np.bincount(labels, weights=weights, minlength=count)
        data.append(
            np.where(
                counts,
                total / np.maximum(counts, 1),
                weights.mean() if len(weights) else 0.0,
            )
        )
    return np.column_stack(data), counts


def writer_means(values, index, size):
    result = np.full((size, values.shape[1]), np.nan)
    for j, col in enumerate(values.T):
        ok = np.isfinite(col)
        count = np.bincount(index[ok], minlength=size)
        total = np.bincount(index[ok], weights=col[ok], minlength=size)
        np.divide(total, count, out=result[:, j], where=count > 0)
    return result


def measure(week, name, check):
    import op_topics as op

    slug = name.split("-")[1]
    source = NAMES[slug]
    parent = ("TP117-" if source == COSO else "TP118-") + slug
    path = week / "cards" / parent / "result.json"
    original = lane.read(path)
    role = "both" if source == COSO else "B"
    chosen = next(
        key
        for k in (16, 8)
        if (key := f"{role}-k{k}-adjusted") in original["tables"]
        and not original["tables"][key]["result"]["void"]
    )
    previous = original["tables"][chosen]["result"]
    k = previous["counts"]["k"]
    rows, d, who, types, scores, names, _ = source_panel(week, source, check)
    if source == COSO and any(
        r["kind"] not in ("past", "yesterday", "future") for r in rows
    ):
        raise ValueError("CoSoWELL reader marks cover personal narratives only")
    vectors = np.asarray(d["x"], dtype=float)
    keep = np.isfinite(vectors).all(axis=1)
    vectors, types, scores = vectors[keep], types[keep], scores[keep]
    _, who = np.unique(who[keep], return_inverse=True)
    readers = {}
    for reader in ("B", "W"):
        readers[reader] = {
            key: val[keep] for key, val in marks(week, source, rows, reader).items()
        }
    levels = list(NEEDS)[: list(NEEDS).index("none")]
    size = int(who.max()) + 1
    targets = writer_means(scores, who, size)
    fold_number = np.empty(size, int)
    fold_number[np.random.default_rng([23, 0]).permutation(size)] = np.arange(size) % 5
    tables, sizes = [], []
    for fold in range(5):
        check()
        train = fold_number[who] != fold
        people, local = np.unique(who[~train], return_inverse=True)
        fit_people, fit_index = np.unique(who[train], return_inverse=True)
        model, lab, _ = op._fit_fold(
            vectors[train],
            types[train],
            fit_index,
            len(fit_people),
            k,
            np.random.default_rng([23, 1, fold]),
            50,
            True,
        )
        sizes.append(model["sizes"].astype(int).tolist())
        held_labels = op._assign(vectors[~train], types[~train], model)
        shares = op._mix(held_labels, local, len(people), k)
        y = targets[people]
        prof = {
            r: profiles(lab, {q: v[train] for q, v in m.items()}, k, len(levels))
            for r, m in readers.items()
        }
        for topic in range(k):
            ties = {}
            for j, score in enumerate(names):
                ok = np.isfinite(y[:, j])
                rho = (
                    op._spear(shares[ok, topic], y[ok, j]) if ok.sum() >= 2 else np.nan
                )
                ties[score] = [int(ok.sum()), float(rho) if np.isfinite(rho) else None]
            tables.append(
                {
                    "fold": fold,
                    "topic": topic,
                    "train": sizes[-1][topic],
                    "heldTexts": int((held_labels == topic).sum()),
                    "heldWriters": len(people),
                    "profiles": {
                        r: {"marked": int(c[topic]), "balance": vals[topic].tolist()}
                        for r, (vals, c) in prof.items()
                    },
                    "scores": ties,
                }
            )
    write(
        week / "cards" / name / "result.json",
        {
            "card": name,
            "source": source,
            "topicCount": k,
            "texts": len(who),
            "writers": size,
            "parentPin": lane.pin(path),
            "operatorPin": lane.pin(Path(op.__file__)),
            "trainingSizesMatch": sizes == previous["topics"]["sizes"],
            "levels": ["acceptance" if s == "belonging" else s for s in levels],
            "scoreNames": names,
            "rows": tables,
            "profileCells": len(tables) * len(levels) * len(readers),
            "scoreCells": len(tables) * len(names),
            "finiteScoreCells": sum(
                rho is not None for row in tables for _, rho in row["scores"].values()
            ),
            "limit": "Topics are numbered within training folds. Many cells were examined and some will stand out by chance. No cell is selected.",
        },
    )
    return 0
