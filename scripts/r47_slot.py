"""Column-only controls on the frozen TP275 held folds. No source text."""

import numpy as np
from r47_lock import seed
from scipy.sparse import csr_matrix
from scipy.special import logsumexp


def baseline(y, valid, train):
    size = valid.sum(1)
    out = np.zeros_like(y, dtype=float)
    for k in np.unique(size):
        counts = y[(size == k) & train, :k].sum(0) + 1
        out[size == k, :k] = counts / counts.sum()
    return out


def adapt(parent, y, valid, history, target, *, sizes=None):
    k = valid.sum(axis=1) if sizes is None else sizes
    out = 4 * parent[target]
    for n in np.unique(k[target]):
        out[k[target] == n] += y[history[k[history] == n]].sum(0)
    return out / out.sum(1, keepdims=True)


def evaluate(name, panel, dest, check):
    import word_table_lane as lane
    from r46_features import batchwrite
    from r47_preference import grouped

    p = dest / name
    assert lane.pin(p / "held.npz") == panel["labels"]
    with np.load(p / "held.npz", allow_pickle=False) as fp:
        data = {k: fp[k] for k in fp.files}
    y, valid, r, g, free, capacity = [
        data[k] for k in ("y", "valid", "rf", "mf", "free", "capacity")
    ]
    n = len(y)
    sizes = valid.sum(axis=1)
    scores = np.full((n, 2, 4), np.nan)
    denominator = np.zeros((n, 2), int)
    for i, hsh in enumerate(panel["forecasts"]):
        check()
        f, h = divmod(i, 5)
        path = p / f"fold-{f}-{h}.npz"
        assert lane.pin(path) == hsh
        with np.load(path, allow_pickle=False) as z:
            ix = z["ix"]
            logs = z["logits"]
        assert np.array_equal(ix, np.flatnonzero((r == f) & (g == h)))
        pop = baseline(y, valid, (r != f) & free[:, h])
        pool = grouped(data, (r == f) & free[:, h])
        targets = grouped(data, (r == f) & (g == h))
        for j, m in enumerate((8, 16)):
            check()
            keep = capacity[ix] >= m
            held = ix[keep]
            personal = np.zeros_like(y, dtype=float)
            for person, idx in targets.items():
                if person not in pool or len(pool[person]) < m:
                    continue
                source = pool[person][:m]
                assert np.all(free[source, h]) and np.all(g[source] != h)
                personal[idx] = adapt(pop, y, valid, source, idx, sizes=sizes)
            for a, probs in enumerate([pop[held], personal[held]]):
                assert np.allclose(probs.sum(1), 1) and np.all(probs[valid[held]] > 0)
                scores[held, j, a] = -(
                    np.log(np.where(valid[held], probs, 1)) * y[held]
                ).sum(1)
            raw = logs[keep, j + 1, :2]
            scores[held, j, 2:] = logsumexp(
                np.where(valid[held, None, :], raw, -np.inf), axis=2
            ) - (y[held, None, :] * raw).sum(2)
            denominator[held, j] += 1
    assert np.array_equal(
        denominator, (capacity[:, None] >= np.array([8, 16])).astype(int)
    )
    assert (
        np.isnan(scores[denominator == 0]).all()
        and np.isfinite(scores[denominator > 0]).all()
    )
    private = dest / f"{name}-slot.npz"
    if not private.exists():
        batchwrite(private, loss=scores)
    with np.load(private, allow_pickle=False) as fp:
        assert np.array_equal(fp["loss"], scores, equal_nan=True)
    results = []
    for j, m in enumerate((8, 16)):
        mask = denominator[:, j].astype(bool)
        amounts = scores[mask, j]
        ref = panel["scores"][j + 1]
        assert len(amounts) == ref["rows"] and np.allclose(
            amounts[:, 2:].mean(0), ref["loss"][:2]
        )
        a, b, c, d = amounts.T
        delta = np.stack([a - b, c - d, (c - d) - (a - b), b - d], axis=1)
        people, ri = np.unique(data["who"][mask], return_inverse=True)
        groups, gi = np.unique(data["group"][mask], return_inverse=True)
        u, k = len(people), len(groups)
        rng = np.random.default_rng(seed(f"TP275-ext-slot:{name}:{m}"))
        cells = [
            csr_matrix((s, (ri, gi)), shape=(u, k))
            for s in [np.ones(len(ri)), *delta.T]
        ]
        sample = []
        for _ in range(40):
            check()
            left = rng.multinomial(u, np.full(u, 1 / u), 50)
            right = rng.multinomial(k, np.full(k, 1 / k), 50)
            sums = np.column_stack(
                [np.sum((mat @ right.T).T * left, axis=1) for mat in cells]
            )
            assert np.all(sums[:, 0] > 0)
            sample.append(sums[:, 1:] / sums[:, 0, None])
        results.append(
            {
                "history": m,
                "rows": len(amounts),
                "people": u,
                "groups": k,
                "loss": amounts.mean(0).tolist(),
                "gains": delta.mean(0).tolist(),
                "interval": np.quantile(
                    np.vstack(sample), [0.025, 0.975], axis=0
                ).tolist(),
            }
        )
    return {"lossPin": lane.pin(private), "rows": results}


def run(root, plan, check):
    import word_table_lane as lane

    receipt = root / "results/TP275-panels.json"
    assert lane.pin(receipt) == plan["parents"]["TP275-panels"]
    rec = lane.read(receipt)
    assert rec["owner"] == lane.read(root / rec["block"] / "released.json")["owner"]
    assert rec["result"]["layout"] == lane.pin(root / "panel47/layout.json")
    return {
        "exploratory": True,
        "primary": False,
        "parent": lane.pin(receipt),
        "protocol": plan["audit"],
        "panels": {
            name: evaluate(name, panel, root / "panel47", check)
            for name, panel in rec["result"]["panels"].items()
        },
    }
