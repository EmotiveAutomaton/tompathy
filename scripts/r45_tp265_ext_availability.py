"""Role availability sensitivity, evaluated locally with fixed forecasts."""

import json
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r45_archive25 import SOT, projection
from r45_lock import seed
from r45_tp251 import save
from r45_tp265_ext_prefix import prefix

HOST = "W"
UNIT = "TP265-ext-availability"
NEEDS = ("TP265-ext-prefix",)


def aggregate(diff, groups, keep):
    pieces = []
    for g in np.unique(groups):
        vals = diff[(groups == g) & keep]
        assert len(vals) > 0
        pieces.append(vals.mean())
    return np.array(pieces)


def run(w, root, check):
    ids = np.array([0, 0, 1])
    keep = np.array([True, False, True])
    d = np.array([1.0, -8.0, 1.0])
    assert (
        aggregate(d, ids, keep).mean() == 1
        and aggregate(d, ids, ~np.zeros_like(keep)).mean() < 0
    )
    assert not aggregate(d * 0, ids, keep).any()
    f = root / "results" / (NEEDS[0] + ".json")
    assert (
        lane.pin(f)
        == lane.read(root / "dec23a-w23-audit.json")["units"][NEEDS[0]]["source"]
    )
    a = lane.read(f)["result"]
    preds = root / NEEDS[0] / "held.npz"
    assert lane.pin(preds) == a["heldPin"]
    raw = projection(SOT, check)
    links = defaultdict(list)
    with (raw / "task_episode_join.jsonl").open("rb") as h:
        for r in map(json.loads, h):
            links[r["episode"], r["combination"], r["environment"]].append(r["role"])
    env = []
    y = []
    keep = []
    with (raw / "hard_panel.jsonl").open("rb") as h:
        for i, r in enumerate(map(json.loads, h)):
            if not i % 80:
                check()
            for side in links.pop((r["episode"], r["combination"], r["environment"])):
                reply, _ = prefix(r["actions"], side, "")
                keep.append(bool(reply))
                env.append(r["environment"])
                y.append(r["scores_" + side]["goal"])
    assert not links and keep.count(False) == a["empty"]
    keep = np.asarray(keep)
    with np.load(preds, allow_pickle=False) as pred:
        groups = pred["groups"]
        assert np.array_equal(np.unique(env, return_inverse=True)[1].ravel(), groups)
        assert np.array_equal(y, pred["y"])
        diff = (pred["y"] - pred["plain"]) ** 2 - (pred["y"] - pred["augmented"]) ** 2
    original = aggregate(diff, groups, np.ones_like(keep))
    assert abs(original.mean() - a["gain"]) < 1.0e-11
    reduced = aggregate(diff, groups, keep)
    draws = (
        np.random.default_rng(seed(UNIT))
        .choice(reduced, size=(2000, len(reduced)))
        .mean(1)
    )
    sensitivity = (reduced.sum() - reduced) / (len(reduced) - 1)
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    file = dest / "check.npz"
    save(file, diff=reduced, draws=draws, keep=keep, sensitivity=sensitivity)
    return {
        "eligible": True,
        "counts": [int(keep.sum()), len(reduced)],
        "point": float(reduced.mean()),
        "bounds": np.quantile(draws, [0.025, 0.975]).tolist(),
        "deletion": [float(sensitivity.min()), float(sensitivity.max())],
        "pin": lane.pin(file),
        "parent": a["heldPin"],
    }
