"""Conditional forum comparison. Paired sources with no target selection or tuning."""

import numpy as np
from r45_lock import seed
from r45_tp258_in_domain import ARMS, GRID, RAGE_INDEX, features, penalty
from r45_tp258_in_domain import binary as original_binary
from r45_tp258_layers import newton
from scipy.special import expit


def score(train_panel, target_panel, check):
    # Only features cross the training boundary, across forums or across folds.
    x, g, m, y, fold = train_panel
    assert set(np.unique(fold)) in (set(range(4)), set(range(5))) and g.shape[1] == 38
    assert set(np.unique(y)) == {0, 1}
    raw = tuple(
        np.vstack((a, -a, b, -b)) for a, b in zip((x, g, m), target_panel, strict=True)
    )
    src = np.arange(len(raw[0])) < 2 * len(y)
    labels = np.r_[y, 1 - y]
    va = np.r_[fold == 0, fold == 0, np.zeros((~src).sum(), bool)]
    tr = src & ~va
    design, _, scale, cov = features(raw, tr)
    choices = {}
    refinements = []

    def binary(x, target, reg, guard):
        try:
            return original_binary(x, target, reg, guard)
        except ArithmeticError as exc:
            if str(exc) != "Unconverged train likelihood":
                raise
        solution, steps, error = newton(x, target, reg, guard)
        assert error < 1.0e-8
        refinements.append((int(steps), float(error)))
        return solution

    for arm in ARMS:
        trials = []
        for lam in GRID:
            for other in GRID if arm == "hybrid" else [0.0]:
                check()
                a = design[arm]
                coeff = binary(
                    a[tr],
                    labels[tr[src]],
                    penalty(arm, a.shape[1], lam, other, scale),
                    check,
                )
                z = a[va] @ coeff
                err = np.mean(np.logaddexp(0, z) - z * labels[va[src]])
                trials.append((float(err), float(lam), float(other)))
        choices[arm] = min(trials)[1:]
    choices["refinements"] = refinements
    design, proj, scale, cross = features(raw, src)
    held = {}
    swap = 0.0
    for arm in ARMS:
        check()
        a = design[arm]
        coef = binary(
            a[src], labels, penalty(arm, a.shape[1], *choices[arm], scale), check
        )
        pos, neg = np.split(a[~src] @ coef, 2)
        swap = max(swap, float(np.max(abs(pos + neg))))
        held[arm] = (pos - neg) / 2
        if arm == "hybrid":
            v = a[~src][: len(pos)].copy()
            v[:, 1 + RAGE_INDEX] += 1
            fixed = v @ coef
            err = float(np.max(abs(fixed - pos - coef[1 + RAGE_INDEX])))
            v[:, 39:] -= proj[RAGE_INDEX]
            shift = np.column_stack(
                (expit(fixed) - expit(pos), expit(v @ coef) - expit(pos))
            )
    assert swap < 1.0e-6 and err < 1.0e-8 and np.isfinite(shift).all()
    return (
        np.stack([held[k] for k in ARMS], 1),
        shift,
        {
            "covariance": max(cov, cross),
            "swap": swap,
            "clampError": err,
            "penalties": choices,
        },
    )


def gain(logits, y, tag, check):
    loss = np.logaddexp(0, logits) - y[:, None] * logits
    diff = loss[:, [ARMS.index("full")]] - loss
    rng = np.random.default_rng(seed("TP258-ext-awry:" + tag))
    # One draw per matched *pair*. Shared authors are a limitation of this estimand.
    reps = []
    for i in range(40):
        check()
        reps.append(diff[rng.integers(0, len(y), size=(50, len(y)))].mean(1))
    draws = np.vstack(reps)
    lo, hi = np.quantile(draws, [0.025, 0.975], axis=0)
    assert draws.shape == (2000, len(ARMS)) and np.isfinite(draws).all()
    table = {
        arm: [
            float(loss[:, j].mean()),
            float(diff[:, j].mean()),
            float(lo[j]),
            float(hi[j]),
        ]
        for j, arm in enumerate(ARMS)
    }
    return table, draws


def fixture(check):
    rng = np.random.default_rng(seed("TP258-ext-awry:recovery"))
    g = rng.normal(size=(480, 38))
    x = rng.normal(size=(480, 55))
    m = rng.normal(size=(480, 5))
    y = (x[:, 0] + g[:, 5] + rng.normal(0, 0.3, 480) > 0).astype(float)
    train = (x[:320], g[:320], m[:320], y[:320], np.arange(320) % 5)
    test = (x[320:], g[320:], m[320:])
    logits, shift, a = score(train, test, check)
    changed = score(
        train, tuple(np.concatenate((v[:80], 1000 * v[80:])) for v in test), check
    )
    assert a["penalties"] == changed[2]["penalties"]
    assert np.allclose(logits[:80], changed[0][:80], atol=1e-7)
    acc = float(np.mean((logits[:, ARMS.index("hybrid")] > 0) == y[320:]))
    assert acc > 0.80 and (shift[:, 0] > 0).all()
    table, _ = gain(np.zeros_like(logits), y[320:], "null", check)
    assert all(row[1:] == [0.0, 0.0, 0.0] for row in table.values())
    return {
        "plant": acc,
        "flat": 0.0,
        "swap": a["swap"],
        "fixed": a["clampError"],
        "targetInvariant": True,
    }
