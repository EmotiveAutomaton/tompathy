"""Grouped binary branch. Prediction differences are paired within a thread."""

import re

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_sources import cmv
from r45_stats import compare, interval
from r45_tp258_distill import INTAKE, cache
from scipy.optimize import minimize
from scipy.special import expit

HOST = "B"
NEEDS = ("TP258-distill", "TP258-heads")
GRID = (1.0, 10.0, 100.0)
ARMS = ("plain", "scores", "hybrid", "rank38", "full")
PATHS = (
    "hybrid-full",
    "scores-plain",
    "hybrid-plain",
    "rank38-plain",
    "full-plain",
    "hybrid-scores",
    "scores-full",
)
# Q21 added PRIDE after the original nine. Use the source index, not a sentiment proxy.
RAGE_INDEX = 5  # day_story_independent.outputs, also the original TP247 support rule


def binary(x, y, penalty, guard):
    assert np.all(np.isfinite(x)) and set(y) == {0, 1}

    def evaluate(b):
        s = x @ b
        return np.logaddexp(0, s).sum() - y @ s + 0.5 * b @ penalty @ b, x.T @ (
            expit(s) - y
        ) + penalty @ b

    it = 0

    def step(_):
        nonlocal it
        it += 1
        if it % 25 == 0:
            guard()

    # Cholesky preconditioner uses only training features and the training class fraction.
    p = float(y.mean())
    h = x.T @ x * (p * (1 - p)) + penalty
    transform = np.linalg.solve(np.linalg.cholesky(h).T, np.eye(len(h)))

    def pre(c):
        val, g = evaluate(transform @ c)
        return val, transform.T @ g

    out = minimize(
        pre,
        np.zeros(x.shape[1]),
        jac=True,
        method="L-BFGS-B",
        callback=step,
        options={"ftol": 1.0e-14, "gtol": 1.0e-9, "maxiter": 400},
    )
    if (
        not out.success
        or not np.isfinite(out.x).all()
        or np.max(np.abs(out.jac)) > 2.0e-5
    ):
        raise ArithmeticError("Unconverged train likelihood")
    return transform @ out.x


def fixture(guard):
    rng = np.random.default_rng(seed("TP258-logit-fixture"))
    x = np.column_stack([np.ones(600), rng.normal(size=(600, 8))])
    y = (x[:, 1] + rng.normal(size=600) > 0).astype(float)
    reg = np.diag([0.0] + [10.0] * 8)
    c = binary(x, y, reg, guard)
    b = np.zeros_like(c)
    for _ in range(14):
        p = expit(x @ b)
        h = (x.T * (p * (1 - p))) @ x + reg
        b -= np.linalg.solve(h, x.T @ (p - y) + reg @ b)
    delta = float(np.max(np.abs(b - c)))
    groups = np.repeat(np.arange(60), 10)
    held = groups % 5 == 0
    pred = binary(x[~held], y[~held], reg, guard)
    improvement = np.mean(loglik(y[held], x[held] @ pred) + np.log(2))
    assert delta < 1e-6 and improvement > 0.005 and pred[1] > 0
    return delta, float(improvement)


def loglik(y, logit):
    return y * logit - np.logaddexp(0, logit)


def standard(x, tr):
    mean = x[tr].mean(0)
    return (x - mean) / np.maximum(x[tr].std(0), 1.0e-8)


def features(raw, tr):
    x, g, plain = (standard(m, tr) for m in raw)
    assert g.shape[1] == 38 and np.all(g[tr].std(0) > 1e-6)
    projection = np.linalg.lstsq(g[tr], x[tr], rcond=None)[0]
    residual = x - g @ projection
    cov = float(np.max(abs(g[tr].T @ residual[tr])) / sum(tr))
    assert cov < 1.0e-7
    _, _, v = np.linalg.svd(x[tr], full_matrices=False)
    rank = standard(x @ v[:38].T, tr)
    a = {
        "plain": plain,
        "scores": g,
        "hybrid": np.column_stack((g, residual)),
        "rank38": rank,
        "full": x,
    }
    design = {k: np.column_stack((np.ones(len(x)), z)) for k, z in a.items()}
    return design, projection, g[tr].T @ g[tr] / sum(tr), cov


def penalty(arm, n, lam, other, variance):
    p = np.diag([0.0] + [lam] * (n - 1))
    if arm in ("scores", "hybrid"):
        p[1:39, 1:39] += lam * variance
    if arm == "hybrid":
        p[39:, 39:] = np.eye(n - 39) * other
    return p


def tournament(root, raw, y, groups, rage, check):
    fold = np.array([seed("TP258:fold:" + str(g)) % 5 for g in groups])
    assert set(fold) == set(range(5))
    logits = np.full((len(y), len(ARMS)), np.nan)
    shifted = np.full((len(y), 2), np.nan)
    audits = []
    for f in range(5):
        tr, va, te = (fold != f) & (fold != (f + 1) % 5), fold == (f + 1) % 5, fold == f
        assert not set(groups[tr]) & set(groups[te])
        a, _, s, cov = features(raw, tr)
        hp = {}
        for arm in ARMS:
            losses = []
            x = a[arm]
            for lam in GRID:
                for other in GRID if arm == "hybrid" else (0.0,):
                    check()
                    c = binary(
                        x[tr], y[tr], penalty(arm, x.shape[1], lam, other, s), check
                    )
                    losses.append((float(-loglik(y[va], x[va] @ c).mean()), lam, other))
            hp[arm] = min(losses)[1:]
        tr = ~te
        design, proj, s, cov2 = features(raw, tr)
        for j, arm in enumerate(ARMS):
            check()
            x = design[arm]
            c = binary(x[tr], y[tr], penalty(arm, x.shape[1], *hp[arm], s), check)
            logits[te, j] = x[te] @ c
            if arm == "hybrid":
                perturb = x[te].copy()
                perturb[:, 1 + rage] += 1
                base = logits[te, j]
                val = perturb @ c
                error = float(np.max(abs(val - base - c[1 + rage])))
                assert error < 1.0e-8
                shifted[te, 0] = expit(val) - expit(base)
                perturb[:, 39:] -= proj[rage]
                shifted[te, 1] = expit(perturb @ c) - expit(base)
        audits.append({"hp": hp, "cov": max(cov, cov2), "error": error})
        lane.write(root / "TP258-in-domain-progress.json", {"folds": f + 1, "total": 5})
    assert np.isfinite(logits).all() and np.isfinite(shifted).all()
    return logits, shifted, fold, audits


def run(w, root, check):
    parity, plant = fixture(check)
    result = lane.read(root / "results/TP258-distill.json")["result"]
    path = root / "258-appraisal.npz"
    assert lane.pin(path) == result["pin"]
    with np.load(path, allow_pickle=False) as d:
        idx, g, scores = d["index"], d["groups"], d["scores"]
    base, need, worry = [cache(root, k, check) for k in ("base", "need", "worry")]
    hidden = base[:, :384]
    theory = np.column_stack((base[:, 384:], need, worry, scores))
    assert hidden.shape == (6369, 384) and theory.shape == (6369, 38)
    # Build the plain arm without outcomes and prove the awarded rows have the same order.
    lookup = set(zip(idx, g))
    cues = [
        (
            i,
            thread,
            int(
                bool(
                    re.search(
                        r"\b(?:please|thanks?|sorry|happy|appreciate|understand|respect)\b",
                        text,
                        re.IGNORECASE,
                    )
                )
            ),
        )
        for i, thread, text, _ in cmv(w, check)
        if (i, thread) in lookup
    ]
    assert np.array_equal(np.array(cues)[:, :2], np.column_stack([idx, g]))
    p = w / "cards/TP137-intake/rows.npz"
    assert lane.pin(p) == INTAKE
    with np.load(p, allow_pickle=False) as d:
        assert np.array_equal(d["thread"][idx], g)
        writer = d["author"][idx]
        x = np.column_stack(
            [np.log1p(d["words"][idx]), np.log1p(d["rank"][idx]), np.array(cues)[:, 2]]
        )
        y = d["award"][idx].astype(float)
    if min(len(set(writer[y == k])) for k in (0, 1)) < 11:
        return {"eligible": False, "reason": "contributor floor"}
    logits, change, fold, audits = tournament(
        root, (hidden, theory, x), y, g, RAGE_INDEX, check
    )
    ll = {k: loglik(y, logits[:, j]) for j, k in enumerate(ARMS)}
    a = np.column_stack(
        [ll[u] - ll[v] for u, v in (k.split("-") for k in PATHS)] + [change]
    )
    m, samples = compare(a, g, "TP258:CMV:bootstrap")
    bounds = interval(m, samples)[0].T
    dest = root / "258-held.npz"
    with dest.open("xb") as f:
        np.savez(f, idx=idx, groups=g, fold=fold, logits=logits, y=y, change=change)
    return {
        "eligible": True,
        "description": True,
        "n": len(idx),
        "clusters": len(set(g)),
        "writers": len(set(writer)),
        "fields": PATHS + ("fixed", "reprojected"),
        "estimates": m.tolist(),
        "intervals": bounds.tolist(),
        "covariance": max(t["cov"] for t in audits),
        "error": max(t["error"] for t in audits),
        "predictions": lane.pin(dest),
        "binaryParity": parity,
        "plantedGain": plant,
        "draws": len(samples),
        "meanLogLoss": {k: float(-v.mean()) for k, v in ll.items()},
        "audit": audits,
    }
