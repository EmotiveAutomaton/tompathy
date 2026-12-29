"""Private, exploratory TP275 history diagnostic. No new person fit."""

from collections import defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r47_lock import seed
from r47_multi import design, individual, load

NOTE = "7cc334228161deb53f192141722c8c559eb17a869e57b38075f37096cb45db63"


def select(x, group):
    lengths = np.linalg.norm(x, axis=1)
    q = x / np.maximum(lengths[:, None], 1.0e-12)
    cos = q @ q.T
    ok = lengths > 1.0e-12
    distance = np.where(
        (group[:, None] != group) & ok[:, None] & ok[None, :], abs(cos), -1.0
    )
    nearest = distance.argmax(1)
    return [(i, j, cos[i, j]) for i, j in enumerate(nearest) if distance[i, j] >= 0.8]


def compare(q, y, group, rank, ids, peers):
    pairs = []
    for i, j, projection in select(q[ids], group[ids]):
        a, b = ids[i], ids[j]
        if y[a] == 0 or rank[b] not in peers:
            continue
        count, total = peers[rank[b]]
        direction = y[a] * np.sign(projection)
        same = 0.5 + 0.5 * direction * y[b]
        rival = 0.5 + 0.5 * direction * (total / count)
        pairs.append((a, b, projection, same, rival))
    return pairs


def compute(data, check):
    x, y, person, g, rf, mf, rank, _ = data
    reserved = np.array(
        [seed(f"TP275-ext-near:history:{i}") % 5 for i in range(max(person) + 1)]
    )
    observations = []
    coverage = np.zeros((2, 3), int)
    for f in range(5):
        for h in range(5):
            check()
            train = (rf != f) & (mf != h)
            chosen = (rf == f) & (mf != h) & (reserved[person] == h)
            _, q = design(x, train)
            judges = defaultdict(lambda: [0, 0.0])
            for r, v in zip(rank[train], y[train], strict=True):
                judges[r][0] += 1
                judges[r][1] += v
            histories = individual(rank, person, np.where(chosen)[0])
            for u, history in histories.items():
                for j, m in enumerate((8, 16)):
                    if len(history) < m:
                        continue
                    a = history[:m]
                    hits = compare(q, y, g, rank, a, judges)
                    coverage[j] += [1, np.count_nonzero(y[a]), len(hits)]
                    observations.extend((m, u, h, *hit) for hit in hits)
    return np.asarray(observations, float).reshape(-1, 8), coverage


def result(observations, coverage, m):
    z = observations[observations[:, 0] == m]
    persons, u = np.unique(z[:, 1], return_inverse=True)
    n = len(persons)
    assert len(z) == coverage[2] and n <= coverage[0]
    a = {
        "length": m,
        "people": n,
        "available": int(coverage[0]),
        "queries": int(coverage[1]),
        "matched": len(z),
    }
    if n:
        means = np.stack(
            [np.bincount(u, weights=v) / np.bincount(u) for v in z[:, -2:].T]
        )
        delta = means[0] - means[1]
        a.update(
            same=float(means[0].mean()),
            other=float(means[1].mean()),
            gap=float(delta.mean()),
        )
        if n >= 11:
            rng = np.random.default_rng(seed(f"TP275-ext-near:person:{m}"))
            draws = rng.choice(delta, (2000, n)).mean(1)
            a["interval"] = np.quantile(draws, [0.025, 0.975]).tolist()
    return a


def run(root, check):
    assert lane.pin(Path("docs/exchange/r47/dec28a/NEAR_ADDENDUM.md")) == NOTE
    note = lane.read(root / "dec28a-w12-panel-audit.json")
    assert lane.pin(root / "results/TP275-panels.json") == note["source"]
    assert lane.pin(root / "multi-forecast.npz") == note["forecasts"]
    data, bank = load(root, check)
    with np.load(root / "multi-forecast.npz", allow_pickle=False) as z:
        assert z["inputs"].item() == bank
        assert all(
            np.array_equal(z[k], a)
            for k, a in zip(
                ["answer", "person", "group", "rf", "mf", "rank"],
                data[1:7],
                strict=True,
            )
        )
    dest = root / "multi-near.npz"
    if not dest.exists():
        pairs, coverage = compute(data, check)
        batchwrite(
            dest, pairs=pairs, coverage=coverage, parent=note["source"], protocol=NOTE
        )
    with np.load(dest, allow_pickle=False) as z:
        assert z["parent"].item() == note["source"] and z["protocol"].item() == NOTE
        rows = [
            result(z["pairs"], c, m)
            for c, m in zip(z["coverage"], (8, 16), strict=True)
        ]
    return {
        "parent": note["source"],
        "saved": lane.pin(dest),
        "protocol": NOTE,
        "rows": rows,
        "private": True,
        "changesGate": False,
    }
