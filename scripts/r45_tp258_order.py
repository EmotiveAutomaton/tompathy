"""Exploratory matched-covariate analysis. Never replace the original contrast."""

import re

import numpy as np
import word_table_lane as lane
from r45_sources import cmv
from r45_stats import compare, interval
from r45_tp258_distill import INTAKE, cache
from r45_tp258_in_domain import binary, features, fixture, loglik

HOST = "B"
NEEDS = ("TP258-in-domain",)
GRID = (1.0, 10.0, 100.0, 1000.0, 10000.0)


def design(f, mask):
    for k in f:
        if k != "plain":
            f[k] = np.column_stack((f["plain"], f[k][:, 1:]))
    return f


def predict(mats, s, y, tr, test, arm, base, a, b, check):
    d = mats[arm]
    p = np.eye(d.shape[1]) * a
    p[:4, :4] = np.diag([0, base, base, base])
    if arm in ("scores", "hybrid"):
        p[4:42, 4:42] += s * a
    if arm == "hybrid":
        p[42:, 42:] = np.eye(d.shape[1] - 42) * b
    coef = binary(d[tr], y[tr], p, check)
    return d[test] @ coef


def run(w, root, check):
    parity, _ = fixture(check)
    source = lane.read(root / "results/TP258-in-domain.json")["result"]
    path = root / "258-held.npz"
    assert lane.pin(path) == source["predictions"]
    with np.load(path, allow_pickle=False) as z:
        idx, g, y, fold, base = [z[k] for k in ["idx", "groups", "y", "fold", "logits"]]
    assert len(idx) == 6369 and len(set(g)) == 1418
    sp = root / "258-appraisal.npz"
    assert (
        lane.pin(sp) == lane.read(root / "results/TP258-distill.json")["result"]["pin"]
    )
    with np.load(sp) as z:
        assert np.array_equal(idx, z["index"]) and np.array_equal(g, z["groups"])
        extra = z["scores"]
    vectors = cache(root, "base", check)
    scores = np.column_stack(
        (
            vectors[:, 384:],
            cache(root, "need", check),
            cache(root, "worry", check),
            extra,
        )
    )
    ids = set(zip(idx, g))
    cues = [
        (
            i,
            k,
            bool(
                re.search(
                    r"\b(?:please|thanks?|sorry|happy|appreciate|understand|respect)\b",
                    t,
                    re.IGNORECASE,
                )
            ),
        )
        for i, k, t, _ in cmv(w, check)
        if (i, k) in ids
    ]
    assert np.array_equal(np.array(cues)[:, :2], np.column_stack((idx, g)))
    path = w / "cards/TP137-intake/rows.npz"
    assert lane.pin(path) == INTAKE
    with np.load(path) as d:
        x = np.column_stack(
            (np.log1p(d["words"][idx]), np.log1p(d["rank"][idx]), np.array(cues)[:, 2])
        )
    raw = (vectors[:, :384], scores, x)
    arms = ("scores", "hybrid", "rank38", "full")
    predictions = np.full((len(g), 4), np.nan)
    checks = []
    for j in range(5):
        te = fold == j
        va = fold == (j + 1) % 5
        tr = ~(te | va)
        a, _, s, _ = features(raw, tr)
        a = design(a, tr)
        pick = source["audit"][j]["hp"]["plain"][0]
        val = loglik(
            y[va], predict(a, s, y, tr, va, "plain", pick, 0.0, 0.0, check)
        ).mean()
        options = {}
        for arm in ("scores", "rank38", "full", "hybrid"):
            best = options["scores"] if arm == "hybrid" else (val, "plain", 0.0, 0.0)
            for lam in GRID:
                for other in GRID[1:] if arm == "hybrid" else (0.0,):
                    check()
                    score = predict(a, s, y, tr, va, arm, pick, lam, other, check)
                    value = loglik(y[va], score).mean()
                    if value > best[0] + 1e-12:
                        best = (value, arm, lam, other)
            options[arm] = best
        z, _, t, _ = features(raw, ~te)
        z = design(z, ~te)
        b = predict(z, t, y, ~te, te, "plain", pick, 0.0, 0.0, check)
        error = float(np.max(abs(b - base[te, 0])))
        assert error < 1e-6
        fitted = {("plain", 0.0, 0.0): b}
        for i, key in enumerate(arms):
            spec = options[key][1:]
            if spec not in fitted:
                fitted[spec] = predict(
                    z, t, y, ~te, te, spec[0], pick, *spec[1:], check
                )
            predictions[te, i] = fitted[spec]
        checks.append(
            {"error": error, "selected": {k: v[1:] for k, v in options.items()}}
        )
        lane.write(root / "TP258-order-progress.json", {"folds": j + 1, "total": 5})
    ll = loglik(y[:, None], predictions)
    diff = ll - loglik(y, base[:, 0])[:, None]
    mean, boot = compare(
        np.column_stack((diff, ll[:, 1] - ll[:, 0])), g, "TP258:order:resample"
    )
    dest = root / "258-order.npz"
    with dest.open("xb") as fp:
        np.savez(fp, idx=idx, logits=predictions)
    return {
        "eligible": True,
        "fields": arms + ("hybrid-scores",),
        "estimates": mean.tolist(),
        "intervals": interval(mean, boot)[0].T.tolist(),
        "audit": checks,
        "n": len(y),
        "threads": len(set(g)),
        "source": source["predictions"],
        "pin": lane.pin(dest),
        "binaryParity": parity,
        "draws": len(boot),
    }
