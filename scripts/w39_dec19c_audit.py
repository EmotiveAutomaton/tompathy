"""Predeclared calibration and between-training-split checks on B-local TP228."""

import time

import numpy as np
import word_table_lane as lane
from scipy import sparse as sp
from scipy.special import expit
from w39_dec19c import artifact, digest
from w39_dec19c_policy import STYLE, WIDTH, design, loss, paired, splits, train


def fit(data, tr, dev, te, y, g, check):
    results = []
    for x in data:
        trials = []
        for lam in [1.0, 10.0, 100.0]:
            c = train(x, tr, y, lam, check)
            z = x @ c
            for scale in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]:
                trials.append(
                    (float(loss(y[dev], scale * z[dev]).mean()), lam, scale, z)
                )
        value, lam, scale, z = min(trials, key=lambda r: r[0])
        results.append((value, lam, scale, loss(y[te], z[te] * scale)))
    rival = int(results[1][0] < results[0][0])
    old = results[rival][3]
    new = results[2][3]
    point, lo, hi = paired(old - new, g[te])
    return [
        int(te.sum()),
        rival,
        float(old.mean()),
        float(new.mean()),
        point,
        lo,
        hi,
        int(point >= 0.005 and lo > 0),
        [list(r[:3]) for r in results],
    ]


def run(w, name, dest, check):
    import resource

    null = name == "TP228-null"
    p = w / "cards/TP228-votes/weights.npz"
    parent = lane.read(p.with_name("result.json"))
    assert lane.pin(p) == parent["weights"]
    x, m = design(w, check)
    y, n, same, g, _, _ = m.T
    ok = (n > 0) & (same == 0) & (y >= 0)
    with np.load(p, allow_pickle=False) as src:
        prob = expit(src["drawscores"][:, 1])
    data = [
        x[:, :STYLE],
        sp.hstack((x[:, :STYLE], x[:, 50 : 50 + WIDTH * 2]), format="csr"),
        x,
    ]
    _, tr0, dev0, te0 = next(splits(m))
    seed = 1922900 if null else 1922810
    n = 200 if null else 16
    group, index = np.unique(g, return_inverse=True)

    def procedure(j):
        tic = time.monotonic()
        rng = np.random.default_rng(seed + j)
        if null:
            yy = (rng.random(len(y)) < prob).astype(int)
            tr, dev, te = tr0, dev0, te0
        else:
            yy = y
            bucket = rng.permutation(len(group))[index] % 10
            tr, dev, te = (
                ok & (bucket < 6),
                ok & (bucket >= 6) & (bucket < 8),
                ok & (bucket >= 8),
            )
            assert not set(g[tr | dev]) & set(g[te])
        values = fit(data, tr, dev, te, yy, g, check)
        return {"values": values, "seconds": time.monotonic() - tic}

    results = []
    pilot = []
    for j in range(-3, n):
        check()
        tic = time.monotonic()
        path = dest / f"shard-{j}.json"
        rec = artifact(
            path,
            digest([name, parent["weights"], seed + j, 1]),
            lambda j=j: procedure(j),
        )
        if j < 0:
            pilot.append(time.monotonic() - tic)
        else:
            results.append([j, *rec["values"][:8], rec["seconds"]])
        lane.write(
            dest / "progress.json",
            {
                "saved": len(results),
                "total": n,
                "at": lane.now(),
                "pilot": pilot,
                "wall": sum(r[-1] for r in results),
                "peakKiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            },
        )
    gains = np.array([r[5] for r in results])
    passes = sum(r[8] for r in results)
    target = parent["paired"][0][4]
    return {
        "assay": name,
        "draws": n,
        "passes": passes,
        "void": bool(null and passes >= 21),
        "pilot": pilot,
        "tail": float((1 + sum(gains >= target)) / (1 + n)) if null else None,
        "quantiles": np.quantile(gains, [0, 0.025, 0.5, 0.975, 1]).tolist(),
        "rows": results,
        "columns": [
            "seed index",
            "test",
            "rival",
            "ordinary",
            "context",
            "gain",
            "lo",
            "hi",
            "pass",
            "fit s",
        ],
        "generator": "pooled reward conditional simulation"
        if null
        else "observed votes, overlapping refits",
    }
