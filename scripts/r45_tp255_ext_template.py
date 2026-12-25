"""Repair sensitivity to grouping identical first assistant replies on Spark."""

import hashlib
import json
import re
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_sources import checked, project
from r45_stats import interval, oof

HOST = "B"
# The parent reports a Study 3 estimate but has no eligible joint contrast.
# Require the qualifying calibration and exact recorded Study 3 support below.
NEEDS = ("TP255-support", "TP255-cal")
PARENTS = {
    "TP255-v11-repair": "204c409a9e278115cc3ac64e9eddef53c79b0f0631e3e54f984c891debef409f",
    "TP255-coverage": "945b4fdf92fe1d4caf46210e7a215687625bd5a9a3d488a19c50504f15f29d96",
}


def kind(text):
    tokens = " ".join(re.findall(r"\w+", text.casefold()))
    return hashlib.sha256(tokens.encode()).hexdigest() if tokens else None


def partitions(keys, ordinary, strata):
    by = defaultdict(set)
    buckets = defaultdict(set)
    for group, f, s in zip(keys, ordinary, strata, strict=True):
        by[group].add(int(f))
        buckets[group].add(s)
    f = np.array([seed("255:template:" + k) % 5 for k in keys])
    return (
        f,
        sum(len(v) > 1 for v in by.values()),
        all(len(v) == 1 for v in buckets.values()),
    )


def support(x, groups, fold):
    return set(fold) == set(range(5)) and all(
        min(len(set(groups[m == v])) for v in (0, 1)) >= 11
        and all(set(m[fold != j]) == {0, 1} for j in range(5))
        for m in x[:, 3:].T
    )


def resample(gains, keys, strata, check):
    groups, ix = np.unique(keys, return_inverse=True)
    agg = np.zeros((len(groups), gains.shape[1]))
    np.add.at(agg, ix, gains)
    counts = np.bincount(ix)
    sets = [np.unique(ix[strata == s]) for s in sorted(set(strata))]
    assert sum(map(len, sets)) == len(groups)
    rng = np.random.default_rng(seed("255:ext-template:paired"))
    draws = []
    for _ in range(40):
        check()
        which = np.column_stack([rng.choice(a, size=(50, len(a))) for a in sets])
        draws.extend(agg[which].sum(1) / counts[which].sum(1)[:, None])
    return np.array(draws)


def fixture():
    keys = [kind(t) for t in ["To be fair!", "TO BE fair", "To be fair 2"]]
    a, b, c = partitions(keys, [0, 1, 1], ["one", "two", "one"])
    assert keys[0] == keys[1] != keys[2] and a[0] == a[1] and b == 1 and not c
    val = np.arange(24.0)
    z = resample(
        np.column_stack((val, val, np.zeros(24))), np.arange(24), val % 2, lambda: None
    )
    assert (
        z.shape == (2000, 3)
        and np.array_equal(z[:, 0], z[:, 1])
        and not np.any(z[:, 2])
    )


def run(w, root, check):
    fixture()
    for unit, pin in PARENTS.items():
        path = root / "results" / (unit + ".json")
        assert lane.pin(path) == pin
        receipt = lane.read(path)
        assert receipt["unit"] == unit and receipt["identity"] == "r45/dec23a"
        assert receipt["result"]["eligible"] is False
    study3 = lane.read(root / "results/TP255-v11-repair.json")["result"]["sources"][
        "Cheng3"
    ]
    assert study3["repair_score"]["clusters"] == study3["repair_score"]["n"] == 800
    source = lane.read(root / "results/TP255-coverage.json")["result"]["sources"]
    assert not source["Cheng2"]["eligible"] and source["Cheng3"]["eligible"]
    f = root / "support255-Cheng3.json"
    assert lane.pin(f) == source["Cheng3"]["pin"]
    bound = lane.read(f)
    study = next(
        path for path in checked("cheng-sycophancy-2026") if "study3" in path.name
    )
    lookup = {}
    for ident, log, outcome in project(
        study, ["study_row", "LUCIDStructuredLog", "repair_score"]
    ):
        entries = [
            it["content"]
            for it in json.loads(log)
            if it["type"] == "assistant_response"
        ]
        assert ident not in lookup
        lookup[ident] = (kind(entries[0]) if entries else None, outcome.strip())
    rows = bound["rows"]
    assert len({r[0] for r in rows}) == len(rows) == 800
    ordinary = np.asarray(bound["folds"])
    keys = np.array([lookup[r[0]][0] for r in rows])
    strata = np.array([r[2] for r in rows])
    x = np.array([r[3] for r in rows], float)
    parent = lane.read(root / "results/TP255-v11-repair.json")["result"]["sources"][
        "Cheng3"
    ]["repair_score"]
    if not all(keys.tolist()) or parent["n"] != len(rows):
        return {"eligible": False, "reason": "incomplete matched coverage"}
    folds, n, stratify = partitions(keys, ordinary, strata)
    if n < 11 or not support(x, keys, folds):
        return {"eligible": False, "reason": "independent template or training support"}
    y = np.array([float(lookup[r[0]][1]) for r in rows])
    assert np.isfinite(y).all() and y.std() > 0
    y = (y - y.mean()) / y.std()
    check()
    old, _ = oof(x, y, ordinary)
    delta = abs(float(old.mean()) - parent["gain"])
    assert delta < 1e-10
    other, _ = oof(x, y, folds)
    gains = np.column_stack((old, other, other - old))
    draws = resample(gains, keys, strata if stratify else np.zeros(len(y)), check)
    m = gains.mean(0)
    return {
        "eligible": True,
        "n": len(y),
        "groups": len(set(keys)),
        "stratified": stratify,
        "parentReplay": delta,
        "draws": len(draws),
        "arms": ["ordinary", "template", "difference"],
        "means": m.tolist(),
        "bounds": interval(m, draws)[0].T.tolist(),
    }
