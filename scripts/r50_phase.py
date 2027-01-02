"""TP297 W2. Read saved aggregate targets and held predictions on the workstation only."""

import numpy as np
import word_table_lane as lane

from r46_features import batchwrite
from r50_diagnostics import signed
from r50_lock import seed

UNIT = "TP297-limb-W2"
COLUMNS = ("prediction", "switch", "absoluteError", "kl", "missedFirst", "second", "extra")
PARENT = "97700ec3e427ba2d1b12bbcdf66d654da667e7176ad84eaf9a51a24b29e2c1d1"


def coverage(p, truth):
    """Expected captured mass, breaking top and runner-up ties uniformly."""
    if p.shape != truth.shape or p.ndim != 2 or p.shape[1] <= 2:
        raise ValueError("Invalid forecast dimensions")
    for x in (p, truth):
        if not (np.isfinite(x).all() and (x >= 0).all() and
                np.allclose(x.sum(1), 1, rtol=1e-6, atol=1e-7)):
            raise ValueError("Unnormalized direction weights")
    top = p == p.max(1, keepdims=True)
    runner = p == np.partition(p, -2, axis=1)[:, -2:-1]
    first = (top * truth).sum(1) / top.sum(1)
    second = (runner * truth).sum(1) / runner.sum(1)
    remainder = 1 - first
    return np.column_stack([remainder, second, second - remainder/(p.shape[1]-1)])


def matched(rate, group, ticks):
    rows = np.flatnonzero(ticks >= 2)
    tie = np.fromiter((seed(f"{UNIT}:rank:{i}") for i in rows), dtype=np.uint64)
    rows = rows[np.lexsort((tie, rate[rows], ticks[rows], group[rows]))]
    split = np.flatnonzero((np.diff(group[rows]) != 0) | (np.diff(ticks[rows]) != 0))
    pairs = []
    for stratum in np.split(rows, split+1):
        n = len(stratum)//2
        if not n:
            continue
        high, low = stratum[::-1][:n], stratum[:n]
        keep = rate[high] > rate[low]
        pairs.append(np.column_stack([high[keep], low[keep]]))
    if not pairs or not sum(map(len, pairs)):
        raise ValueError("No independent phase contrasts")
    a = np.vstack(pairs)
    assert np.unique(a).size == a.size
    assert (np.diff(group[a], axis=1) == 0).all() and (np.diff(ticks[a], axis=1) == 0).all()
    return a


def measure(rate, target, p, truth, kl, group, ticks, key):
    if not (np.isfinite(rate).all() and np.isfinite(target).all() and np.isfinite(kl).all()
            and np.all((rate >= 0) & (rate <= 1)) and np.all((target >= 0) & (target <= 1))):
        raise ValueError("Missing or invalid phase estimates")
    stats = np.column_stack([rate, target, abs(rate-target), kl, coverage(p, truth)])
    pairs = matched(rate, group, ticks)
    high, low = stats[pairs[:, 0]], stats[pairs[:, 1]]
    groups, ix, sizes = np.unique(group[pairs[:, 0]], return_inverse=True, return_counts=True)
    if len(groups) < 2:
        raise ValueError("Incomplete independent groups")
    delta = np.zeros((len(groups), stats.shape[1]))
    np.add.at(delta, ix, high-low)
    rng = np.random.default_rng(seed(UNIT+":"+key))
    w = rng.multinomial(len(groups), np.full(len(groups), 1/len(groups)), size=2000)
    draws = (w @ delta) / (w @ sizes)[:, None]
    ties = np.fromiter((seed(f"{UNIT}:rank:{i}") for i in range(len(rate))), dtype=np.uint64)
    rank = np.lexsort((ties, rate))
    bins = [dict(n=len(t), means=stats[t, :3].mean(0).tolist()) for t in np.array_split(rank, 5)]
    return pairs, stats, {
        "bands": bins, "mse": float(np.mean((rate-target)**2)),
        "groups": len(groups), "pairs": len(pairs), "excluded": len(rate)-pairs.size,
        "high": high.mean(0).tolist(), "low": low.mean(0).tolist(),
        "difference": (high-low).mean(0).tolist(),
        "ci": np.quantile(draws, [.025, .975], axis=0).tolist(),
    }


def run(root, out, check):
    check()
    transfer = signed(root, 16, "TP293-distill", PARENT)
    assert not transfer["exported"] and transfer["arms"] == ["constant", "Glass38", "text"]
    prior = signed(root, 14, "TP293-dual", transfer["inputs"])
    f = root/"jan01a-w14/aligned.npz"
    assert lane.pin(f) == prior["manifest"]
    with np.load(f, allow_pickle=False) as saved:
        keys, groups, folds = saved["keys"], saved["groups"], saved["folds"]
    ticks = keys[:, 3] - keys[:, 2]
    assert len(ticks) == prior["segments"] == 12444 and np.all(ticks > 0)
    assert len(np.unique(groups)) == len(set(zip(groups, folds))) == 27
    results = {}
    for k in (10, 13):
        layout = transfer["panels"][str(k)]
        path = root / f"jan01a-w16/fidelity-{k}.npz"
        assert lane.pin(path) == layout["archive"]
        with np.load(path, allow_pickle=False) as z:
            assert np.array_equal(groups, z["groups"]) and np.array_equal(folds, z["folds"])
            y, soft, phase, kl = z["truth"], z["soft"], z["phase"], z["loss"][:, :, 0]
        assert y.shape == (len(ticks), k+1) and soft.shape == (len(ticks), 3, k)
        assert np.all(y[ticks == 1, -1] == 0)
        for index, label in ((2, "MiniLM"), (1, "Glass38")):
            check()
            key = f"{k}-{label}"
            pairs, values, summary = measure(phase[:, index], y[:, -1], soft[:, index],
                                             y[:, :k], kl[:, index], groups, ticks, key)
            assert abs(layout["switchMSE"][index] - summary["mse"]) < 1e-10
            dst = out/f"phase-{key}.npz"
            assert not dst.exists()
            batchwrite(dst, source=layout["archive"], group=groups, ticks=ticks, pairs=pairs,
                       metrics=values, binding=lane.pin(out/"plan.json"))
            with np.load(dst, allow_pickle=False) as z:
                assert np.array_equal(z["pairs"], pairs) and np.array_equal(z["metrics"], values)
            results[key] = dict(**summary, pin=lane.pin(dst))
            lane.write(out/"progress.json", dict(step="phase", done=len(results), total=4))
    return dict(source=PARENT, input=prior["manifest"], encoder=prior["encoder"],
                columns=COLUMNS, segments=len(ticks), groups=27, single=int(np.sum(ticks == 1)),
                bootstrap=2000, estimates=results, exported=False, fitted=False, live=False)
