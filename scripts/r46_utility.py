"""Leave out connected groups. Tune each ridge inside each training split only."""

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r46_glass import GRID
from r46_lock import seed
from r46_panels import ci


def means(v, group):
    unique, inverse = np.unique(group, return_inverse=True)
    return unique, np.bincount(inverse, weights=v) / np.bincount(inverse)


def candidates(x, y, g):
    # Each independent cluster has total weight one. Return parameters in original units.
    _, ix, count = np.unique(g, return_inverse=True, return_counts=True)
    w = 1.0 / count[ix]
    mu = np.average(x, axis=0, weights=w)
    center = np.average(y, weights=w)
    a = x - mu
    scale = np.maximum(1e-8, np.sqrt(np.average(a * a, axis=0, weights=w)))
    a /= scale
    d, v = np.linalg.eigh(a.T @ (w[:, None] * a))
    b = v.T @ (a.T @ (w * (y - center)))
    coef = (v @ (b[:, None] / (np.maximum(0, d)[:, None] + GRID))) / scale[:, None]
    return np.vstack((center - mu @ coef, coef))


def predict(x, coef):
    return coef[0] + x @ coef[1:]


def choose(x, y, g, f, held, check):
    totals = np.zeros(len(GRID))
    for j in sorted(set(f) - {held}):
        check()
        train = (f != j) & (f != held)
        test = f == j
        b = candidates(x[train], y[train], g[train])
        errors = (y[test, None] - predict(x[test], b)) ** 2
        totals += [means(col, g[test])[1].sum() for col in errors.T]
    pick = int(totals.argmin())
    tr = f != held
    return candidates(x[tr], y[tr], g[tr])[:, pick], pick


def nested(x, y, group, fold, width, check):
    assert x.ndim == 2 and len(y) == len(group) == len(x) == len(fold)
    assert 0 < width < x.shape[1] and np.isfinite(x).all() and np.isfinite(y).all()
    assert set(fold) == set(range(5))
    assert len(set(zip(group, fold))) == len(set(group))
    pred = np.full((len(y), 2), np.nan)
    coeffs = np.zeros((5, x.shape[1] + 1, 2))
    penalties = np.zeros((5, 2), int)
    stats = np.zeros((5, 2))
    for i in range(5):
        tr = fold != i
        _, ix, counts = np.unique(group[tr], return_inverse=True, return_counts=True)
        weights = 1.0 / counts[ix]
        y0 = np.average(y[tr], weights=weights)
        sd = np.sqrt(np.average((y[tr] - y0) ** 2, weights=weights))
        if sd <= 1e-8:
            raise ValueError("No training outcome variation")
        stats[i] = y0, sd
        for j, stop in enumerate((width, x.shape[1])):
            check()
            b, penalties[i, j] = choose(x[:, :stop], y, group, fold, i, check)
            coeffs[i, : stop + 1, j] = b
            pred[~tr, j] = predict(x[~tr, :stop], b)
    assert np.isfinite(pred).all()
    return {
        "predictions": pred,
        "weights": coeffs,
        "penalties": penalties,
        "scaling": stats,
    }


def description(y, group, fold, stats, pred, tag):
    assert np.isfinite(pred).all() and np.isfinite(y).all() and np.all(stats[:, 1] > 0)
    error = ((y[:, None] - pred) / stats[fold, 1, None]) ** 2
    ids, baseline = means(error[:, 0], group)
    _, full = means(error[:, 1], group)
    ci_gain = ci(baseline - full, ids, "natural/" + tag)[0]
    return {
        "rows": len(y),
        "clusters": len(ids),
        "baselineMse": float(baseline.mean()),
        "responseMse": float(full.mean()),
        "gain": ci_gain,
    }


def fit_targets(x, y, groups, fields, name, links, folder, check):
    assert y.shape == (len(x), len(fields)) and x.shape[1] == 770
    tables = {}
    for j, label in enumerate(fields):
        check()
        f = folder / (label + ".npz")
        valid = np.isfinite(y[:, j])
        g = groups[valid]
        observed = y[valid, j]
        keys = sorted(set(g), key=lambda v: seed("natural/" + name + "/" + str(v)))
        if len(keys) < 11:
            tables[label] = {"held": "insufficient independent target groups"}
            continue
        mapping = {v: i % 5 for i, v in enumerate(keys)}
        folds = np.array([mapping[vi] for vi in g])
        if any(np.std(observed[folds != i]) <= 1e-8 for i in range(5)):
            tables[label] = {"held": "no training variation"}
            continue
        targets = sorted(k for k, v in links.items() if v in mapping)
        target_groups = np.array([links[t] for t in targets], dtype=int)
        if not f.exists():
            a = nested(x[valid], observed, g, folds, 386, check)
            batchwrite(
                f,
                **a,
                y=observed,
                groups=g,
                fold=folds,
                valid=valid,
                ids=np.asarray(targets, dtype="U64"),
                target_groups=target_groups,
            )
        with np.load(f, allow_pickle=False) as data:
            for k, expected in (
                ("y", observed),
                ("groups", g),
                ("fold", folds),
                ("valid", valid),
                ("ids", np.asarray(targets, dtype="U64")),
                ("target_groups", target_groups),
            ):
                assert np.array_equal(data[k], expected)
            desc = description(
                observed,
                g,
                folds,
                data["scaling"],
                data["predictions"],
                name + "/" + label,
            )
        tables[label] = dict(desc, pin=lane.pin(f))
    return tables


def fixture(check):
    rng = np.random.default_rng(seed("natural/fixture"))
    x = rng.normal(size=(320, 12))
    groups = np.arange(len(x)) // 2
    fold = groups % 5
    y = 0.3 * x[:, 1] + x[:, 8] + rng.normal(size=len(x)) * 0.2
    result = nested(x, y, groups, fold, 5, check)
    changed = y.copy()
    changed[fold == 0] += 100
    after, choice = choose(x, changed, groups, fold, 0, check)
    np.testing.assert_allclose(after, result["weights"][0, :, 1], rtol=0, atol=1e-10)
    assert result["penalties"][0, 1] == choice
    gain = description(
        y, groups, fold, result["scaling"], result["predictions"], "known"
    )["gain"]
    assert gain[1] > 0.50
    x[:, 5:] = 0
    flat = nested(x, y, groups, fold, 5, check)["predictions"]
    np.testing.assert_allclose(flat[:, 0], flat[:, 1], rtol=0, atol=1e-9)
    return {"knownGain": gain, "equalForecasts": True, "heldTargetInvariant": True}
