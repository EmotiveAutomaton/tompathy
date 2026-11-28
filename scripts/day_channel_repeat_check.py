"""TP90 independent correlations from direct held-half projections and weighted raw moments."""

import hashlib

import numpy as np


def describe(point, draws, controls, names):
    from day_topic_verify import rank_rows

    rows = {}
    for i, name in enumerate([*names, "median"]):

        def select(table, index=i):
            if index == len(names):
                return np.median(table, axis=-1)
            return table[..., index]

        val = float(select(point))
        series = select(draws)
        if not all(
            np.isfinite(select(v)).all() for v in [point, draws, *controls.values()]
        ):
            raise ValueError("Nonfinite repeat estimate")
        rows[name] = {
            "r": val,
            "writerInterval": np.percentile(series, [2.5, 97.5]).tolist(),
            **{family: rank_rows(select(v), val) for family, v in controls.items()},
        }
    return {
        "readings": rows,
        "verdict": rows["median"]["rot"]["position"],
        "setsPerFamily": len(controls["rot"]),
        "writerDraws": len(draws),
    }


def corr(x, y, weight):
    n = weight.sum()
    xa = weight @ x / n
    ya = weight @ y / n
    x = x - xa
    y = y - ya
    return (weight @ (x * y)) / np.sqrt((weight @ (x * x)) * (weight @ (y * y)))


def rebuild(out, check, left, right, w, sets, draws):
    n = len(left)
    ones = np.ones(n)
    x, y = left @ w.T, right @ w.T
    point = corr(x, y, ones)
    rng = np.random.default_rng(23)
    samples = []
    for j in range(draws):
        if j % 25 == 0:
            check()
        weights = np.bincount(rng.integers(0, n, n), minlength=n)
        samples.append(corr(x, y, weights))
    refs = {}
    for kind in ("iso", "rot"):
        rows = []
        for j in range(sets):
            check()
            seed = int.from_bytes(
                hashlib.sha256(f"TP90:{kind}:{j}".encode()).digest()[:8], "big"
            )
            random = np.random.default_rng(seed)
            if kind == "iso":
                h = random.standard_normal(w.shape)
                h = h / np.sqrt((h * h).sum(1))[:, None]
            else:
                q, r = np.linalg.qr(random.standard_normal((w.shape[1], w.shape[1])))
                h = w @ (q * np.sign(r.diagonal()))
            rows.append(corr(left @ h.T, right @ h.T, ones))
            if (j + 1) % 25 == 0 or j + 1 == sets:
                start = (j // 25) * 25
                with (out / f"b-{kind}-{start:04d}.npz").open("xb") as f:
                    np.savez_compressed(f, rows=rows[start:])
        refs[kind] = np.asarray(rows)
    return point, np.asarray(samples), refs
