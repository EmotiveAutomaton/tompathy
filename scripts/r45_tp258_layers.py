"""MiniLM depth and capacity description on the existing CMV reply cache only."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_capacity import matrix, partition, positive, predict
from r45_stats import compare, interval
from r45_tp258_distill import cache
from r45_tp258_in_domain import binary, fixture, loglik

HOST = "B"
NEEDS = ("TP258-in-domain", "TP258-deep", "TP258-order")
RANKS = (8, 19, 38, 76, 152, 384)
GRID = (0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0)
REGS = (0.0001, 0.001, 0.01)


def fit(x, y, test, reg, nonlinear, key, check):
    if nonlinear:
        return predict(x, y, test, reg, key, check)
    z = np.column_stack((np.ones(len(x)), x))
    penalty = np.diag(np.r_[0.0, np.full(x.shape[1], reg)])
    coeff = binary(z, y, penalty, check)
    return test @ coeff[1:] + coeff[0]


def evaluate(fold, y, layer, arm, rank, tr, va, te, a, b, check):
    name = f"{layer}:{fold}:{arm}:{rank}"
    logits = []
    chosen = []
    for mlp in (False, True):
        grid = REGS if mlp else GRID
        losses = []
        for lam in grid:
            check()
            pred = fit(a[tr], y[tr], a[va], lam, mlp, name + ":val", check)
            losses.append(float(-loglik(y[va], pred).mean()))
        assert np.isfinite(losses).all()
        best = grid[int(np.argmin(losses))]
        chosen.append(best)
        logits.append(fit(b[~te], y[~te], b[te], best, mlp, name + ":final", check))
    return np.column_stack(logits), chosen


def readout(outer, te):
    x, _, g, r, _, _ = outer
    # Standardized training target centroids are zero. 1 minus held normalized SSE.
    # Coefficients use the same fixed penalty on all layers.
    theta = np.linalg.solve(
        x[~te].T @ x[~te] + 100 * np.eye(x.shape[1]), x[~te].T @ g[~te]
    )
    errors = (g[te] - x[te] @ theta) ** 2
    return np.column_stack(
        [
            v.sum(1)
            for v in (
                x[te] ** 2,
                r[te] ** 2,
                g[te, :10] ** 2,
                errors[:, :10],
                g[te, 10:29] ** 2,
                errors[:, 10:29],
            )
        ]
    )


def effect(outcomes, g, layer):
    names = list(outcomes)
    gains = np.column_stack([outcomes[k] for k in names])
    z, b = compare(gains, g, f"TP258:layers:{layer}")
    bounds = interval(z, b)[0].T
    return {k: [float(z[i]), *bounds[i].tolist()] for i, k in enumerate(names)}


def run(w, root, check):
    check()
    control = positive(check)
    parity, _ = fixture(check)
    # An adversarial change to the test design must not affect the training map.
    rng = np.random.default_rng(258)
    train = np.arange(300) < 240
    a = rng.normal(size=(300, 384))
    labels = rng.normal(size=(300, 38))
    b = partition(a, labels, train)
    a[~train] += 2000
    labels[~train] *= 10
    c = partition(a, labels, train)
    delta = max(
        float(np.max(abs(matrix(b, name, k)[train] - matrix(c, name, k)[train])))
        for name in ("direct", "hybrid")
        for k in RANKS
    )
    assert delta < 1.0e-10
    control["leakCheck"] = delta
    lane.write(
        root / "TP258-layers-progress.json", {"fixture": control, "completeFolds": 0}
    )
    path = root / "258-held.npz"
    prior = lane.read(root / "results/TP258-in-domain.json")["result"]
    assert lane.pin(path) == prior["predictions"]
    with np.load(path, allow_pickle=False) as z:
        idx, g, y, fold, plain = [
            z[k] for k in ("idx", "groups", "y", "fold", "logits")
        ]
    assert len(g) == 6369 and len(set(g)) == 1418 and set(fold) == set(range(5))
    source = root / "258-appraisal.npz"
    assert (
        lane.pin(source)
        == lane.read(root / "results/TP258-distill.json")["result"]["pin"]
    )
    with np.load(source, allow_pickle=False) as z:
        assert np.array_equal(idx, z["index"]) and np.array_equal(g, z["groups"])
        scores = np.column_stack(
            (
                cache(root, "base", check)[:, 384:],
                cache(root, "need", check),
                cache(root, "worry", check),
                z["scores"],
            )
        )
    assert scores.shape == (6369, 38)
    cachepaths = [root / "258-base-cmv" / f"{i:05}.npz" for i in range(0, len(g), 32)]
    enc = lane.read(root / "results/TP258-encode.json")["result"]
    assert (
        hashlib.sha256("".join(map(lane.pin, cachepaths)).encode()).hexdigest()
        == enc["pin"]
    )
    layers = []
    for i, p in enumerate(cachepaths):
        if i % 15 == 0:
            check()
        with np.load(p, allow_pickle=False) as z:
            assert np.array_equal(z["index"], idx[32 * i : 32 * i + 32])
            layers.append(z["states"])
    states = np.concatenate(layers)
    del layers
    assert states.shape == (6369, 6, 384) and np.isfinite(states).all()
    work = root / "258-depth"
    work.mkdir(exist_ok=True)
    key = hashlib.sha256(
        (
            enc["pin"]
            + prior["predictions"]
            + lane.pin(source)
            + lane.pin(Path(__file__))
            + lane.pin(Path(__file__).with_name("r45_capacity.py"))
        ).encode()
    ).hexdigest()
    specs = [("scores", 38)] + [
        (arm, rank) for arm in ["direct", "hybrid"] for rank in RANKS
    ]
    baseline = loglik(y, plain[:, 0])
    out = []
    digests = []
    maxcov = 0.0
    for layer in range(1, 7):
        x = states[:, layer - 1].astype(float)
        values = np.full((len(y), len(specs), 2), np.nan)
        diag = np.empty((len(y), 6))
        for f in range(5):
            check()
            path = work / f"L{layer}-F{f}.npz"
            te = fold == f
            va = fold == (f + 1) % 5
            tr = ~(va | te)
            assert not set(g[~te]) & set(g[te]) and not set(g[tr]) & set(g[va])
            if not path.exists():
                inner = partition(x, scores, tr)
                outer = partition(x, scores, ~te)
                coefs = []
                for j, (arm, rank) in enumerate(specs):
                    check()
                    if j == 0 and layer > 1:
                        with np.load(work / f"L1-F{f}.npz", allow_pickle=False) as old:
                            assert old["key"].item() == key
                            values[te, j] = old["pred"][:, j]
                            coefs.append(old["params"][j].tolist())
                    else:
                        values[te, j], selected = evaluate(
                            f,
                            y,
                            layer,
                            arm,
                            rank,
                            tr,
                            va,
                            te,
                            matrix(inner, arm, rank),
                            matrix(outer, arm, rank),
                            check,
                        )
                        coefs.append(selected)
                    lane.write(
                        root / "TP258-layers-progress.json",
                        {
                            "layer": layer,
                            "fold": f,
                            "arm": arm,
                            "rank": rank,
                            "completeFolds": (layer - 1) * 5 + f,
                            "totalFolds": 30,
                        },
                    )
                part = path.with_suffix(".part")
                with part.open("wb") as fd:
                    np.savez(
                        fd,
                        key=key,
                        idx=idx[te],
                        pred=values[te],
                        diag=readout(outer, te),
                        params=coefs,
                        cov=max(inner[-1], outer[-1]),
                    )
                part.replace(path)
            with np.load(path, allow_pickle=False) as d:
                assert d["key"].item() == key and np.array_equal(d["idx"], idx[te])
                values[te], diag[te] = d["pred"], d["diag"]
                maxcov = max(maxcov, float(d["cov"]))
            digests.append(lane.pin(path))
        assert np.isfinite(values).all() and np.isfinite(diag).all()
        loss = loglik(y[:, None, None], values)
        stats = {}
        for j, (arm, rank) in enumerate(specs):
            name = arm + str(rank)
            stats[name + ":mlp-linear"] = loss[:, j, 1] - loss[:, j, 0]
            for m, label in enumerate(("linear", "mlp")):
                stats[name + ":" + label + "-plain"] = loss[:, j, m] - baseline
                if arm == "hybrid":
                    stats[name + ":" + label + "-direct"] = (
                        loss[:, j, m] - loss[:, specs.index(("direct", rank)), m]
                    )
                    stats[name + ":" + label + "-scores"] = (
                        loss[:, j, m] - loss[:, 0, m]
                    )
        mu, draw = compare(diag, g, f"TP258:readouts:{layer}")
        probe = 1 - mu[1::2] / mu[::2]
        draws = 1 - draw[:, 1::2] / draw[:, ::2]
        out.append(
            {
                "layer": layer,
                "probe": np.column_stack((probe, interval(probe, draws)[0].T)).tolist(),
                "gains": effect(stats, g, layer),
            }
        )
    return {
        "eligible": True,
        "description": True,
        "control": control,
        "parity": parity,
        "maxCov": maxcov,
        "n": len(g),
        "clusters": len(set(g)),
        "ranks": RANKS,
        "folds": 5,
        "draws": 2000,
        "layers": out,
        "cache": enc["pin"],
        "binding": key,
        "foldPin": hashlib.sha256("".join(digests).encode()).hexdigest(),
    }
