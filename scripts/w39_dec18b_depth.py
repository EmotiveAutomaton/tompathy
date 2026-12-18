"""A depth-matched descriptive comparison from the exposed TP215 menus."""

import hashlib
import json
from collections import defaultdict

import numpy as np
from scipy.special import log_softmax
from scipy.stats import binomtest
from w39_dec18b_selector import (
    ci,
    contrast,
    features,
    gate,
    history_matrix,
    key,
    loss,
    matched,
    means,
    records,
    study,
)


def run(w, name, dest, check):
    rows = records(w)
    parent = json.loads((w / "cards/TP215-six/result.json").read_bytes())
    assert parent["rival"] == "twoPart"
    users = np.array([r["user"] for r in rows])
    tasks = np.array([r["task"] for r in rows])
    tr, te = [np.array([r["fold"] == fold for r in rows]) for fold in ("train", "test")]
    y = np.array([r["y"] for r in rows])
    seq = defaultdict(list)
    for r in rows:
        seq[r["user"]].append(r)
    h = {}
    ok = np.zeros(len(rows), bool)
    for k, events in seq.items():
        events.sort(key=lambda x: (x["open"], x["id"]))
        if len(events) < 8:
            continue
        batch = events[:8]
        end = max(r["end"] for r in batch)
        at = [r["start"] for r in events if r["start"] > end]
        if not at:
            continue
        h[k] = (batch[0]["genre"], end, [r["y"] for r in batch], min(at))
    ok = np.array([r["user"] in h and r["start"] > h[r["user"]][1] for r in rows])
    test = te & ok
    train = tr & ok
    assert len(set(users[test])) >= 2 and train.sum() > 100
    g, x, _ = features(rows)
    base = gate(g, x, y, tr)
    H = np.array([h[k][2] if k in h else [0] * 8 for k in users])
    pool = sorted(set(users[test]))
    u = users[test]
    t = tasks[test]
    a = y[test]
    b = base[test]
    pred = {"ordinary": b}
    for depth in (1, 8):
        blocks = np.eye(6)[H[:, :depth]].mean(1)
        own, theta = study(history_matrix(blocks), y, train, base)
        pred[str(depth)] = own[test]

    def move(mapping):
        v = np.array([np.bincount(h[mapping[k]][2], minlength=6) / 8 for k in pool])
        return log_softmax(
            b + v[np.searchsorted(pool, u)] @ theta.reshape(6, 6), axis=1
        )

    assert np.allclose(pred["8"], move({k: k for k in pool}))
    assigned = matched(h, pool, np.random.default_rng(key("depth donor")))
    pred["donor"] = move(assigned)
    out = []
    full = {}
    for label, z in pred.items():
        joint = loss(z, a)
        q = -np.where(a == 0, z[:, 0], np.logaddexp.reduce(z[:, 1:], axis=1))
        chosen = a > 0
        full[label] = joint
        out.append(
            [
                label,
                len(pool),
                len(a),
                int(chosen.sum()),
                float(means(joint, u).mean()),
                float(means(q, u).mean()),
                float(means((joint - q)[chosen], u[chosen]).mean()),
            ]
        )
    path = dest / "losses.npz"
    np.savez(
        path,
        **full,
        people=u,
        task=t,
        **{"per_" + k: means(v, u) for k, v in full.items()},
    )
    with np.load(path, allow_pickle=False) as f:
        comparisons = {
            k: contrast(f[k], f["8"], u, t, "depth" + k)
            for k in ["ordinary", "1", "donor"]
        }
    swaps = []
    clear = 0
    distinct = set()
    for j in range(200):
        if j % 20 == 0:
            check()
        mapping = matched(h, pool, np.random.default_rng(key("depth" + str(j))))
        swaps.append(sum(k != v for k, v in mapping.items()))
        distinct.add(tuple(mapping[k] for k in pool))
        gain = means(full["ordinary"] - loss(move(mapping), a), u)
        if gain.mean() >= 0.005 and ci(gain, "depth ci" + str(j))[0] > 0:
            clear += 1
    return {
        "columns": ["history", "people", "menus", "chosen", "joint", "gate", "option"],
        "rows": out,
        "comparisons": comparisons,
        "shuffledClear": clear,
        "void": clear >= 21,
        "swapRange": [min(swaps), max(swaps)],
        "uniqueMappings": len(distinct),
        "donorChanges": sum(k != v for k, v in assigned.items()),
        "rateInterval": list(binomtest(clear, 200).proportion_ci()),
        "vectorsPin": hashlib.sha256(path.read_bytes()).hexdigest(),
        "parent": parent["vectorsPin"],
    }
