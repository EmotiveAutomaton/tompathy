"""Exploratory TP10 audit restricted to writers unseen in training and development."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup_audit_features import panel
from w39_week42_topup_lag import operator

SPEC = Path(__file__).with_name("w39_week42_unseen_registration.json")


def select(split, lookup, ordered):
    groups = {s: [lookup[lane.string_pin("R37:23:envent:" + str(i))] for i in split[s]]
              for s in ("train", "development", "test")}
    if groups["test"] != list(ordered) or len(set(ordered)) != len(ordered):
        raise ValueError("Held-out writer order differs")
    training, dev = set(groups["train"]), set(groups["development"])
    if training & dev:
        raise ValueError("Training and development writers overlap")
    return (np.array([p not in training and p not in dev for p in ordered]),
            len(set(ordered) & training), len(set(ordered) & dev))


def measure(week, check):
    spec = lane.read(SPEC)
    source = week / "cards" / spec["parent"] / "result.json"
    require_pin(source, spec["parentPin"])
    base = lane.read(source)
    y, pred, plain, group, names, _, _, pins = panel(week)
    if any(base["pins"][k] != pin for k, pin in pins.items()):
        raise ValueError("Original TP10 audit inputs differ")
    with np.load(week / "copies/events.npz", allow_pickle=False) as events:
        lookup = dict(zip(events["id"], events["writer"], strict=True))
    split = lane.read(week.parent / "readers/tp10-l0-l2-b/split.json")
    use, train, dev = select(split, lookup, group)
    count = int(use.sum())
    if (train, dev, count) != (567, 61, 572):
        raise ValueError("Changed TP10 writer partition")
    op = operator(week)
    require_pin(Path(op.__file__), base["pins"]["operator"])
    factor = op._factor

    def valid(*args):
        value = factor(*args)
        if not np.isfinite(value):
            raise ValueError("Undefined reliability correction")
        return value

    op._factor = valid
    check()
    fit = op.run(y[use], None, plain[use], reading_pred=pred[use], group=group[use],
                 score_names=names, rel_b=[1., base["agreement"]["pearson"]],
                 ridge=1., n_folds=5, B=2000, n_shuffle=200, seed=0)
    return {"status": "exploratory", "result": fit, "writers": count, "excludedTraining": train,
            "excludedDevelopment": dev, "rmse": float(np.sqrt(np.mean((pred[use]-y[use])**2))),
            "margin": None, "agreement": base["agreement"], "pins": {
                "inputs": base["pins"], "registration": lane.pin(SPEC), "parent": lane.pin(source)}}
