"""Cached, pair-disjoint Wikipedia layer grid. Score only one model at a time."""

import gc
import hashlib
from pathlib import Path

import numpy as np
import r45_wiki_probe as probe
import word_table_lane as lane
from r45_capacity import positive
from r45_stats import compare, interval
from r45_tp258_in_domain import loglik
from r45_tp258_layers import solver_check

HOST = "W"
NEEDS = ("TP258-wiki-audit", "TP258-motive-layers", "TP260-deep")


def bind(*parts):
    return hashlib.sha256("".join(parts).encode()).hexdigest()


def fixture(check):
    rng = np.random.default_rng(2719)
    a = rng.normal(size=(215, 165))
    tr = np.arange(len(a)) < 190
    future = a.copy()
    future[~tr] *= 1.0e5
    x = probe.transform(a, tr)
    z = probe.transform(future, tr)
    delta = max(abs(p[tr] - q[tr]).max() for p, q in zip(x, z))
    assert delta < 1.0e-10
    small = rng.normal(size=(90, 5))
    small = np.vstack((small, -small))
    y = (small[:, 0] + small[:, 2] > 0).astype(float)
    train = np.tile(np.arange(90) < 60, 2)
    revisions = []
    for nonlinear in (False, True):
        score = probe.train_score(
            small,
            y,
            train,
            ~train,
            0.001 if nonlinear else 1.0,
            nonlinear,
            "wiki-swap",
            check,
            revisions,
        )
        assert np.max(abs(score[:30] + score[30:])) < 1.0e-10
        assert np.mean((score > 0) == y[~train]) > 0.75
    return {
        "trainDelta": float(delta),
        "solverDelta": solver_check(check),
        "positive": positive(check),
    }


def save(p, **a):
    assert not p.exists()
    part = p.with_suffix(".part")
    with part.open("xb") as fd:
        np.savez(fd, **a)
    part.replace(p)


def masks(fold, i):
    te = fold == i
    va = fold == (i + 1) % 5
    return ~(te | va), va, te


def meter(x, y, fold, check):
    out = np.full(len(y), np.nan)
    repairs = []
    for i in range(5):
        tr, va, te = masks(fold, i)

        def std(mask):
            return x / np.maximum(np.sqrt(np.mean(x[mask] ** 2, axis=0)), 1e-8)

        out[te], _ = probe.held(
            std(tr), std(~te), y, tr, va, te, False, f"wiki:meter:{i}", check, repairs
        )
    assert np.isfinite(out).all()
    return out, repairs


def study(root, dest, model, states, target, ix, fold, y, base, pin, check):
    ranks = probe.RANKS + (2 * states.shape[-1],)
    reports = []
    files = []
    for k in range(states.shape[2]):
        x = probe.pair(states[:, :, k], ix)
        pred = np.full((len(y), len(ranks), 2), np.nan)
        scale = np.full((len(y), 4), np.nan)
        repair_count = 0
        for i in range(5):
            check()
            name = f"{model}:L{k + 1}:F{i}"
            path = dest / f"{model}-{k + 1}-{i}.npz"
            key = bind(pin, name)
            tr, va, te = masks(fold, i)
            if not path.is_file():
                inner = probe.transform(x, tr)
                outer = probe.transform(x, ~te)
                scale[te] = np.column_stack(
                    [probe.readout(outer[0], t, ~te, te) for t in target]
                )
                hp = []
                revisions = []
                for j, rank in enumerate(ranks):
                    sub = inner[0] if rank == x.shape[1] else inner[1][:, :rank]
                    full = outer[0] if rank == x.shape[1] else outer[1][:, :rank]
                    for m in range(2):
                        pred[te, j, m], lam = probe.held(
                            sub,
                            full,
                            y,
                            tr,
                            va,
                            te,
                            bool(m),
                            f"{name}:r{rank}",
                            check,
                            revisions,
                        )
                        hp.append(lam)
                check()
                save(
                    path,
                    key=key,
                    idx=ix[te],
                    prediction=pred[te],
                    decoders=scale[te],
                    params=hp,
                    refinements=len(revisions),
                )
            with np.load(path, allow_pickle=False) as f:
                assert f["key"].item() == key and np.array_equal(f["idx"], ix[te])
                assert f["params"].shape == (2 * len(ranks),)
                pred[te] = f["prediction"]
                scale[te] = f["decoders"]
                repair_count += int(f["refinements"])
            files.append(lane.pin(path))
            lane.write(
                root / "TP258-wiki-layers-progress.json",
                {
                    "model": model,
                    "layer": k + 1,
                    "fold": i + 1,
                    "depth": states.shape[2],
                    "files": len(files),
                },
            )
        assert np.isfinite(pred).all() and np.isfinite(scale).all()
        ll = loglik(y[:, None, None], pred)
        matrix = np.column_stack(
            (
                ll[:, :, 0] - base[:, None],
                ll[:, :, 1] - base[:, None],
                ll[:, :, 1] - ll[:, :, 0],
                scale,
            )
        )
        point, draws = compare(matrix, ix, "wiki:capacity:paired")

        def summarize(v):
            return np.concatenate(
                (v[..., :-4], 1 - v[..., -3::2] / v[..., -4::2]), axis=-1
            )

        score = summarize(point)
        summary = np.column_stack((score, interval(score, summarize(draws))[0].T))
        assert np.isfinite(summary).all()
        reports.append(
            {
                "layer": k + 1,
                "statistics": summary.tolist(),
                "refinements": repair_count,
            }
        )
    return {
        "layers": reports,
        "ranks": ranks,
        "input": pin,
        "folds": len(files),
        "output": bind(*files),
    }


def run(w, root, check):
    checks = fixture(check)
    receipt = probe.read(root, "TP258-wiki-audit")
    labels = root / "wiki-pair-keys.npz"
    assert lane.pin(labels) == receipt["pin"] and receipt["speakerMin"] >= 11
    with np.load(labels, allow_pickle=False) as f:
        ix, y, fold, plain = [f[k] for k in ["indices", "y", "fold", "plain"]]
        assert f["order"].item() == probe.read(root, "TP258-wiki")["order"]
    assert (
        np.array_equal(ix, 2 * np.arange(1714))
        and set(y) == {0, 1}
        and set(fold) == set(range(5))
    )
    assert np.bincount(fold).tolist() == receipt["foldSizes"]
    dest = root / "wiki-probes"
    dest.mkdir(exist_ok=True)
    shared = bind(
        receipt["pin"],
        probe.REG,
        probe.PRIDE,
        *[
            lane.pin(Path(__file__).with_name(n))
            for n in (
                "r45_tp258_wiki_layers.py",
                "r45_wiki_probe.py",
                "r45_capacity.py",
                "r45_tp258_in_domain.py",
                "r45_tp258_layers.py",
                "r45_stats.py",
            )
        ],
    )
    path = dest / "plain.npz"
    if not path.exists():
        values, repairs = meter(plain, y, fold, check)
        save(path, values=values, key=shared, refinements=len(repairs))
    with np.load(path, allow_pickle=False) as f:
        assert f["key"].item() == shared
        base = loglik(y, f["values"])
    reports = {}
    for model in probe.TAGS:
        check()
        z, ids, p = probe.states(root, model, check)
        if model == "minilm":
            roster = ids
            targets = [probe.pair(t, ix) for t in probe.targets(w, root, z[:, :, -1])]
        assert ids == roster
        reports[model] = study(
            root, dest, model, z, targets, ix, fold, y, base, bind(shared, p), check
        )
        del z
        gc.collect()
    assert sum(v["folds"] for v in reports.values()) == 730
    return {
        "eligible": True,
        "description": True,
        "controls": checks,
        "draws": 2000,
        "pairs": len(y),
        "plainLoss": -float(base.mean()),
        "metrics": [
            "linear vs plain",
            "nonlinear vs plain",
            "nonlinear vs linear",
            "channel R2",
            "need R2",
        ],
        "models": reports,
    }
