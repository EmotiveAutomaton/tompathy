"""TP156, compare fixed negotiation forecasts with log word count on identical folds."""

import gzip
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week41_dyads import topic_inputs
from w39_week41_topics import writer_means


def negotiation(week, check):
    import op_topics_extra as op

    parent = week / "cards/TP141-negotiation/result.json"
    prior = lane.read(parent)
    require_pin(Path(op.__file__), prior["operatorPin"])
    saved = prior["tables"]["32"]["combined"]
    data, who, scores, _ = topic_inputs(week, check)
    manifest = week / "leg40/inputs/q62-turns.json"
    meta = lane.read(manifest)
    path = manifest.parent / meta["file"]
    require_pin(path, meta["sha256"])
    with gzip.open(path, "rt", encoding="utf8") as f:
        lengths = []
        for person, (dialogue, role, text) in zip(who, map(json.loads, f), strict=True):
            if 2 * dialogue + role != person or not text.split():
                raise ValueError("Length feature differs from original Q62 order")
            lengths.append(np.log(len(text.split())))
    keep = np.ones(len(who), dtype=bool)
    plain = writer_means(np.array(lengths)[:, None], who, keep)
    rows = comparison(
        data,
        who,
        scores,
        np.zeros(len(who), int),
        plain,
        32,
        prior["scoreNames"],
        saved,
        check,
    )
    return {
        "parentPin": lane.pin(parent),
        "turnPin": meta["sha256"],
        "operatorPin": prior["operatorPin"],
        "roles": len(plain),
        "dialogues": 1030,
        "turns": len(who),
        "draws": 2000,
        "rows": rows,
        "baseline": "Role mean of log word count per ordinary turn. The saved negotiation passes supply no paired B pleasantness and unpleasantness ratings.",
        "limit": "Original five dialogue-role folds and role bootstrap. Repeat speakers across bargains cannot be identified, and a partner can appear in another fold.",
    }


def comparison(data, who, scores, text_type, plain, k, names, saved, check):
    import op_topics_extra as op

    tags = writer_means(data["tags"], who, np.ones(len(who), dtype=bool))
    # Use the parent's aggregation even for repeated ratings. Taking a writer's
    # first row can change exact ties in the resulting Spearman ranks.
    y = np.column_stack(
        [
            writer_means(col[:, None], who, np.isfinite(col))[:, 0]
            for col in np.asarray(scores, dtype=float).T
        ]
    )
    pf = op.prepare(data["x"], who, text_type, k=k, seed=41)
    if pf["void"] or len(pf["folds"]) != 5 or not np.array_equal(pf["wid"], who):
        raise ValueError("Original topic folds unavailable")
    predictions = {
        k: np.full_like(y, np.nan) for k in ("topics", "extra", "both", "plain")
    }
    for fold in pf["folds"]:
        check()
        train, test = fold["wtr"], fold["wte"]
        blocks = {
            "topics": [fold["Mall"]],
            "extra": [tags],
            "both": [fold["Mall"], tags],
            "plain": [plain],
        }
        for key, values in blocks.items():
            for j in range(y.shape[1]):
                available = train[np.isfinite(y[train, j])]
                predictions[key][test, j] = op._fit_predict(
                    [v[available] for v in values],
                    [[v[test] for v in values]],
                    y[available, j : j + 1],
                    1.0,
                )[0].ravel()
    n = len(y)
    draws = np.random.default_rng([41, 2]).integers(0, n, (2000, n))
    counts = np.bincount(
        (draws + n * np.arange(2000)[:, None]).ravel(), minlength=n * 2000
    ).reshape(2000, n)
    rows = []
    for j, target in enumerate(names):
        mask = np.isfinite(y[:, j])
        actual = y[mask, j]
        simple = predictions["plain"][mask, j]
        simple_skill = op._spear(simple, actual)
        boot = op._boot_spear(simple, actual, counts[:, mask])
        for key in ("topics", "extra", "both"):
            check()
            pred = predictions[key][mask, j]
            skill = op._spear(pred, actual)
            if not np.isfinite(pred).all() or not np.isclose(
                skill, saved[target][key], rtol=0, atol=1e-10
            ):
                raise ValueError(
                    f"Held-out {target}/{key} skill {skill!r} differs from "
                    f"the parent {saved[target][key]!r}"
                )
            delta = op._boot_spear(pred, actual, counts[:, mask]) - boot
            interval = np.quantile(delta, [0.025, 0.975]).tolist()
            rows.append(
                {
                    "target": target,
                    "reading": key,
                    "original": float(skill),
                    "plain": float(simple_skill),
                    "gain": float(skill - simple_skill),
                    "interval": interval,
                }
            )
    return rows


def events(week, check):
    import op_topics_extra as op
    from w39_event import FEATURES
    from w39_week41_topics import event_panel

    parent = week / "cards/TP141-events/result.json"
    prior = lane.read(parent)
    require_pin(Path(op.__file__), prior["operatorPin"])
    data, who, scores, text_type, names, ids, _ = event_panel(week, check)
    raw = week.parent / "rapid-20261127"
    require_pin(
        raw / "registration.json",
        "2aaa9e0fc722a48e40e854b61dddc9b9c2a03828233e2c0fc3175afdcffa7f6a",
    )
    registry = raw / "inputs/inputs.json"
    require_pin(registry, lane.read(raw / "registration.json")["inputManifest"])
    src = registry.parent / "envent.jsonl.gz"
    require_pin(src, lane.read(registry)["files"][src.name])
    lengths = {}
    with gzip.open(src, "rt", encoding="utf8") as f:
        for r in map(json.loads, f):
            if r["id"] in lengths or not r["text"].split():
                raise ValueError("Duplicate or empty event")
            lengths[r["id"]] = np.log(len(r["text"].split()))
    if set(lengths) != set(ids):
        raise ValueError("Length inputs differ from TP141")
    with np.load(week / "copies/events.npz", allow_pickle=False) as readings:
        values = readings["B"]
        valence = dict(
            zip(
                readings["id"].tolist(),
                values[:, FEATURES.index("pleasantness")]
                - values[:, FEATURES.index("unpleasantness")],
                strict=True,
            )
        )
    if set(valence) != set(ids):
        raise ValueError("Reader B roster differs from TP141")
    row_values = np.array([[lengths[i], valence[i]] for i in ids])
    plain = np.column_stack(
        [
            writer_means(col[:, None], who, np.isfinite(col))[:, 0]
            for col in row_values.T
        ]
    )
    rows = comparison(
        data,
        who,
        scores,
        text_type,
        plain,
        16,
        names,
        prior["tables"]["16"]["combined"],
        check,
    )
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": prior["operatorPin"],
        "sourcePin": lane.pin(src),
        "people": len(plain),
        "texts": len(who),
        "validValence": int(np.isfinite(row_values[:, 1]).sum()),
        "rows": rows,
        "draws": 2000,
        "baseline": "Writer means of log words per event and available reader-B pleasantness minus unpleasantness, using the parent training folds.",
        "limit": "One source and a mixed-length roster. The parent had no registered primary topic count. These estimates are descriptive.",
    }
