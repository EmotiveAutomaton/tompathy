"""Carried TP105(b) sensitivity using TP80's original author-held K=100 topic correction."""

import hashlib
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_leg40_blog_features import lines
from w39_leg40_blog_slopes import CHANNELS, frozen_inputs


def measure(week, name, check):
    from day_topic import residuals

    out = week / "cards" / name
    src = week.parent / "rapid-20261127"
    old = week.parent / "day-20261128/TP80-spark-a"
    require_pin(
        old / "receipt.json",
        "088fe4bf748bc79c1ba1ca3572a56d5056636431196047716f7b9ebcbbfa606d",
    )
    files = lane.read(old / "receipt.json")["result"]["files"]
    order = src / "inputs/TP61-author-order.jsonl.gz"
    require_pin(
        order, "325e50a56fd4d84da7d58321c39a88567e5907770bdaaa1b7ba064442710eff2"
    )
    parent = week / "cards/TP128-blog-plain/result.json"
    require_pin(
        parent, "abbb2b78c632749986999e9d3c58826f8f083571550953bda239784b0c5d6711"
    )
    obs = lane.read(parent)
    matrix, indices, directions, event, people, halves, proof = frozen_inputs(
        week, check
    )
    if any(obs[k] != v for k, v in proof.items()):
        raise ValueError("Original blog inputs differ")
    operator = week / "bundle40/ops/op_person_slopes.py"
    require_pin(operator, obs["operatorPin"])
    spec = spec_from_file_location("original_tp105b_slopes", operator)
    op = module_from_spec(spec)
    spec.loader.exec_module(op)
    keys = np.load(src / "TP61-vectors-b/opening-ids.npy", allow_pickle=False)
    ix = {key.decode("ascii"): i for i, key in enumerate(keys)}
    groups = iter(lines(week.parent / "week-20261122/Q24-roster-a.jsonl.gz"))
    folds, authors, rows = [], [], []
    for author, sides in lines(order):
        check()
        contents = [entry[0] for side in sides for entry in side]
        if not contents:
            continue
        group = next(groups)
        if Counter(contents) != Counter(row[1] for row in group):
            raise ValueError("Q24 author and original TP80 occurrence roster differ")
        authors.extend([len(folds)] * len(contents))
        folds.append(hashlib.sha256(("TP80:fold:" + author).encode()).digest()[0] % 2)
        rows.extend(ix[key] for key in contents)
    if next(groups, None) is not None or len(rows) != 372842 or len(folds) != 5426:
        raise ValueError("Original occurrence roster incomplete")
    folds, authors, rows = map(np.asarray, (folds, authors, rows))
    scores = np.full((len(indices), len(CHANNELS)), np.nan)
    for fold in (0, 1):
        mask = folds[authors] == fold
        held, sizes, assigned, steps = residuals(
            matrix[rows[~mask]],
            matrix[rows[mask]],
            100,
            fold,
            check,
            lambda step, fold=fold: write(
                out / "progress.json", {"fold": fold, "kmeansPass": step}
            ),
        )
        filename = f"k100-held-{fold}.npz"
        require_pin(old / "export" / filename, files[filename])
        with np.load(old / "export" / filename, allow_pickle=False) as f:
            for field, value in (
                ("trainSizes", sizes),
                ("heldSizes", assigned),
                ("passes", steps),
            ):
                if not np.array_equal(f[field], value):
                    raise ValueError("K=100 replay differs from the saved TP80 fold")
        # Identical wording in one fold has the same embedding and topic correction.
        first = {int(idx): i for i, idx in enumerate(rows[mask])}
        take = np.flatnonzero(folds[people] == fold)
        for start in range(0, len(take), 4096):
            check()
            subset = take[start : start + 4096]
            scores[subset] = (
                held[[first[int(idx)] for idx in indices[subset]]] @ directions.T
            )
        del held
    sd = scores.std(axis=0)
    if not np.all(np.isfinite(sd) & (sd > 0)):
        raise ValueError("Incomplete corrected channel scores")
    scores = (scores - scores.mean(axis=0)) / sd
    tables = {}
    for j, ch in enumerate(CHANNELS):
        check()
        d = op.run(scores[:, j], event[:, None], people, halves, B=2000, seed=23)
        tables[ch] = {
            "counts": d["counts"],
            "pooled": d["heldout"]["pooled_minus_group_slopes"],
            "dial": d["repeat"]["dial"],
            "pooledVerdict": op.verdict(d, None, "pooled_slopes_beat_group"),
            "dialVerdict": op.verdict(d, "dial", "repeats", bar=0.5),
        }
    return {
        "parentPin": lane.pin(parent),
        "tp80Pin": lane.pin(old / "receipt.json"),
        "operatorPin": obs["operatorPin"],
        "rows": len(indices),
        "authors": obs["authors"],
        "tables": tables,
        "limit": "TP80 subtracts each held opening's topic mean fitted on other authors. The original reader-marked event is fixed. Topic-specific writing by a single writer cannot be separated from that writer.",
    }
