"""TP278. Distinguish a realizable displacement from an algebraically impossible clamp."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r47_lock import seed
from scipy.linalg import eigh


def lift(matrix):
    """Return an orthonormal range and the minimum-norm lifter for attainable targets."""
    u, s, v = np.linalg.svd(matrix, full_matrices=False)
    rank = int((s > s[0] * max(matrix.shape) * np.finfo(float).eps).sum())
    if not rank:
        raise ValueError("no readout")
    basis = u[:, :rank]
    move = (basis / s[:rank]) @ v[:rank]
    ok = np.max(abs(move.T @ matrix - np.eye(matrix.shape[1])), axis=1) < 1e-10
    return basis, move, ok


def perp(x, basis):
    return x - (x @ basis) @ basis.T


def transport(matrix, x, columns, delta):
    basis, move, ok = lift(matrix)
    if not ok[columns].all():
        raise ValueError("unattainable coordinate")
    shifted = x + move[:, columns].T * delta[:, None]
    target = np.eye(matrix.shape[1])[columns] * delta[:, None]
    leak = np.max(np.abs(perp(x, basis) - perp(shifted, basis)))
    miss = np.max(abs((shifted - x) @ matrix - target))
    return float(leak), float(miss)


def audit(check):
    rng = np.random.default_rng(seed("TP278-cal:orthogonal:0"))
    w = rng.normal(size=(384, 38)) / np.sqrt(384)
    leaks = []
    for i in range(20):
        check()
        x = rng.normal(size=(500, 384))
        col = (500 * i + np.arange(500)) % 38
        leaks.append(transport(w, x, col, rng.choice([-1.0, 1.0], size=500)))
    return np.max(leaks, axis=0).tolist()


def ridge(x, y, test):
    mu = x.mean(0)
    a = x - mu
    b = np.linalg.solve(a.T @ a + 100 * np.eye(a.shape[1]), a.T @ (y - y.mean()))
    return y.mean() + (test - mu) @ b


def world(i, planted):
    rng = np.random.default_rng(
        seed(f"TP278-cal:{'rotation' if planted else 'isotropic'}:{i}")
    )
    n = 2400
    x = rng.normal(size=(n, 384))
    if planted:
        angle = np.deg2rad(rng.uniform(45, 75))
        h = rng.normal(size=(n, 38)) * 3
        x[:1600, 38:76] += h[:1600]
        x[1600:, 38:76] += h[1600:] * np.cos(angle)
        x[1600:, 76:114] += h[1600:] * np.sin(angle)
        weights = np.zeros(384)
        weights[:38] = rng.normal(size=38)
    else:
        weights = rng.normal(size=384)
    y = x @ (weights / np.linalg.norm(weights)) + rng.normal(size=n)
    fit = x[:1600] - x[:1600].mean(0)
    _, v = eigh(fit.T @ fit, subset_by_index=(346, 383))
    err = []
    for d in (x[:, :38], x @ v, x):
        estimates = ridge(d[:1600], y[:1600], d[1600:])
        err.append((y[1600:] - estimates) ** 2 / 2)
    diff = np.column_stack((err[1] - err[0], err[2] - err[0]))
    return [diff.mean(0).tolist(), (diff.std(0, ddof=1) / np.sqrt(len(diff))).tolist()]


def controls(root, check):
    west = lane.read(root / "results/TP278-bind.json")["result"]
    assert west["coordinates"] == 38 and west["pairs"] == 1714
    orth = audit(check)
    folder = root / "transfer-controls"
    folder.mkdir(exist_ok=True)
    bank = hashlib.sha256()
    store = []
    for i in range(200):
        check()
        f = folder / f"{i:04d}.json"
        if not f.exists():
            lane.write(
                f,
                {
                    "index": i,
                    "operator": lane.pin(Path(__file__)),
                    "rows": [world(i, False), world(i, True)],
                },
            )
        p = lane.read(f)
        assert p["index"] == i and p["operator"] == lane.pin(Path(__file__))
        store.append(p["rows"])
        bank.update(lane.pin(f).encode())
        if i % 10 == 0:
            lane.write(
                Path(__file__).resolve().parents[1] / "progress.json",
                {"unit": "TP278-cal", "panels": i + 1},
            )
    data = np.array(store)
    assert data.shape == (200, 2, 2, 2) and np.isfinite(data).all()
    wins = data[:, :, 0, :] > 1.96 * data[:, :, 1, :]
    null = int(wins[:, 0].all(1).sum())
    rot = int(wins[:, 1, 0].sum())
    return {
        "panels": 200,
        "jointFalse": null,
        "recovered": rot,
        "shifts": 10000,
        "maxLeak": orth[0],
        "maxTargetError": orth[1],
        "bank": bank.hexdigest(),
        "pointWins": (data[:, :, 0, :] > 0).sum(0).tolist(),
        "intervalWins": wins.sum(0).tolist(),
        "meanGains": data[:, :, 0, :].mean(0).tolist(),
        "passed": null == 0 and rot >= 190 and max(orth) < 1e-12,
    }


def evaluate(root, check):
    import r45_wiki_probe as probe
    from r46_atlas import differences, reference

    assert lane.read(root / "results/TP278-cal.json")["result"]["passed"]
    old = root.parents[1] / "r46/dec26a"
    ids, g, fold = reference(old)["main"]
    labels = old / "glass/wiki/attack-main.npz"
    with np.load(labels, allow_pickle=False) as z:
        assert np.array_equal(z["groups"], ids)
        y = z["y"].astype(float)
    g = g[:, :38]
    folder = root / "transport"
    folder.mkdir(exist_ok=True)
    results = {}
    rng = np.random.default_rng(seed("TP278-transport:pair:0"))
    weights = (
        rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), 2000).astype(float)
        - 1
    )
    all_agree = np.zeros(2000, int)
    all_total = 0
    cache = None
    for tag in probe.TAGS:
        check()
        x, order, _ = probe.states(root.parents[1] / "r45/dec23a", tag, check)
        if cache is None:
            cache = order
        assert cache == order and len(order) == 3428
        a = differences(x[:, :, -1, :])[ids]
        del x
        runs = []
        hits = np.zeros(2000, int)
        total = 0
        for j in range(5):
            check()
            t = fold != j
            m = a[t].mean(0)
            sd = g[t].std(0)
            valid = sd > 1e-10
            target = (g - g[t].mean(0)) / sd.clip(1e-10)
            h = a - m
            scale = float(np.sqrt(np.mean(h[t] ** 2)))
            assert scale > 0
            h = h / scale
            z = h[t]
            fit = target[t]
            # The readout is a training-only approximation, never the original composite.
            coef = np.linalg.solve(z.T @ z + 12 * np.eye(z.shape[1]), z.T @ fit)
            basis, _, ok = lift(coef)
            ok &= valid
            pred = h[~t] @ coef
            residual = perp(h, basis)
            error = (target[~t] - pred) ** 2
            fidelity = 1 - error.sum(0) / np.square(target[~t]).sum(0).clip(1e-12)
            supported = np.flatnonzero(ok)
            leakage = deviation = None
            if len(supported):
                n = len(supported)
                leakage, deviation = transport(coef, h[~t][:n], supported, np.ones(n))

            def weight(mat, t=t):
                use = mat[t]
                return np.linalg.solve(
                    use.T @ use + 12 * np.eye(use.shape[1]),
                    use.T @ (y[t] - y[t].mean()),
                )

            pure = weight(target)
            hybrid = weight(np.column_stack((target, residual)))
            forward = hybrid[:38]
            back = np.linalg.lstsq(fit, z, rcond=None)[0]
            oldhybrid = weight(np.column_stack((target, h - target @ back)))
            clamped = oldhybrid[:38] - back @ oldhybrid[38:]
            eligible = ok & (abs(pure) > 1e-10)

            def variation(mat, coeff, t=t):
                a = mat[t]
                jac = np.linalg.solve(
                    a.T @ a + 12 * np.eye(a.shape[1]), np.eye(a.shape[1], 38)
                )
                eps = y[t] - y[t].mean() - a @ coeff
                score = (a @ jac) * eps[:, None]
                return coeff[:38] + weights[:, t] @ score

            sim_pure = variation(target, pure)
            sim_alt = variation(np.column_stack((target, residual)), hybrid)
            hits += ((sim_pure * sim_alt > 0) & eligible).sum(1)
            total += int(eligible.sum())
            runs.append(
                {
                    "rageEligible": bool(eligible[5]),
                    "rageHits": int(np.sum(sim_pure[:, 5] * sim_alt[:, 5] > 0))
                    if eligible[5]
                    else None,
                    "singular": np.linalg.svd(coef, compute_uv=False).tolist(),
                    "rank": basis.shape[1],
                    "supported": supported.tolist(),
                    "leak": leakage,
                    "targetError": deviation,
                    "eligible": int(eligible.sum()),
                    "fidelity": fidelity.tolist(),
                    "same": int(((pure * forward > 0) & eligible).sum()),
                    "clampSame": int(((pure * clamped > 0) & eligible).sum()),
                    "slopes": np.array([pure, forward, clamped]).tolist(),
                }
            )
        f = folder / (tag + ".json")
        if not f.exists():
            lane.write(f, runs)
        assert lane.read(f) == runs
        all_agree += hits
        all_total += total
        fp = folder / (tag + "-agreement.json")
        if not fp.exists():
            lane.write(fp, hits.tolist())
        assert lane.read(fp) == hits.tolist()
        results[tag] = {
            "drawPin": lane.pin(fp),
            "interval": np.quantile(hits / total, [0.025, 0.975]).tolist()
            if total
            else None,
            "pin": lane.pin(f),
            "depth": "last",
            "ranks": [r["rank"] for r in runs],
            "supported": [len(r["supported"]) for r in runs],
            "same": sum(r["same"] for r in runs),
            "clampSame": sum(r["clampSame"] for r in runs),
            "eligible": sum(r["eligible"] for r in runs),
            "maxLeak": max(
                (r["leak"] for r in runs if r["leak"] is not None), default=None
            ),
        }
    assert len(results) == 7
    return {
        "views": results,
        "pooledInterval": np.quantile(all_agree / all_total, [0.025, 0.975]).tolist()
        if all_total
        else None,
        "readout": "linear surrogate",
        "primary": False,
        "rawAudio": False,
    }
