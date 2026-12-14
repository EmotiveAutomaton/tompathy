"""Apply the locked TP168 split to the TP176 count, preserving topic and fold identity."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_blocks import writer_halves
from w39_week42_topup_lag import operator
from w39_week42_topup_writer import RATINGS, panel, topic_reading

SPEC = Path(__file__).with_name("w39_week42_count_halves_registration.json")


def count(cells):
    if set(cells) != set(RATINGS):
        raise ValueError("Incomplete paired rating set")
    kept = {arm: sum(c[arm]["word"]["word"] == "kept" for c in cells.values())
            for arm in ("writer", "readers")}
    return dict(kept, difference=kept["writer"] - kept["readers"])


def measure(week, check):
    from w39_week41 import use_operators

    use_operators(week, ("bundle43", "bundle42", "bundle41", "bundle40", "bundle"))
    spec = lane.read(SPEC)
    root = week / "cards"
    dest = root / spec["unit"]
    parent = root / "TP176-readers/result.json"
    require_pin(parent, spec["parentPin"])
    prior = lane.read(parent)
    require_pin(root / "TP176-writer/result.json", prior["writerReceiptPin"])
    writers, vectors, tags, feelings, plain, own, human, pins, cal = panel(week, check)
    if any(prior["pins"][k] != value for k, value in pins.items()):
        raise ValueError("TP176 event panel changed")
    pins = dict(prior["pins"])
    require_pin(root / "TP176-writer/event-folds.npz", pins.pop("sharedFolds"))
    blocks, folds, void, _, _ = topic_reading(week, writers, vectors, feelings, pins, check)
    if void or own.shape != (1200, 22) or human.shape != own.shape:
        raise ValueError("Unexpected event panel")
    op = operator(week)
    require_pin(Path(op.__file__), pins["leadOperator"])
    factor = op._factor

    def valid(*args):
        value = factor(*args)
        if not np.isfinite(value):
            raise ValueError("Undefined TP176 correction")
        return value

    op._factor = valid
    m = prior["margins"]
    provenance = {"source": prior["pins"], "registration": lane.pin(SPEC),
                  "parent": spec["parentPin"], "code": lane.pin(Path(__file__))}
    half = writer_halves(writers)
    splits = {}
    done = 0
    for h in (0, 1):
        ix = half == h
        if ix.sum() != 600 or set(folds[ix]) != set(range(5)):
            raise ValueError("Incomplete locked half")
        features = {"topics": [b[ix] for b in blocks], "tags": tags[ix]}
        cells = {}
        for j, key in enumerate(RATINGS):
            cells[key] = {}
            for arm, targets in (("writer", own), ("readers", human)):
                check()
                token = f"{h}-{arm}-{key}"
                p = dest / (token + ".json")
                if not p.exists():
                    fit = op.run(targets[ix, j], features, plain[ix], folds=folds[ix],
                                 group=writers[ix], rel_b=[1., cal["readerAgreement"]],
                                 score_names=[key], B=2000, n_shuffle=200, seed=0)
                    word = op.word(fit, m["lead"], m["corrected"], key)
                    cell = {"word": word, "estimates": fit["scores"][key],
                            "shuffles": fit["shuffles_by_score"][key]}
                    lane.write(p, {"arm": token, "pins": provenance, "cell": cell})
                value = lane.read(p)
                if value["arm"] != token or value["pins"] != provenance:
                    raise ValueError("Changed half-study checkpoint")
                cells[key][arm] = value["cell"]
                done += 1
                lane.write(dest / "progress.json", {"rows": done, "total": 88})
        splits[str(h)] = {"writers": 600, "counts": count(cells), "cells": cells}
    return {"splits": splits, "margins": m, "status": "stability check", "pins": provenance,
            "originalCounts": prior["kept"], "countSignsDiffer":
            bool(np.sign(splits["0"]["counts"]["difference"]) != np.sign(splits["1"]["counts"]["difference"]))}
