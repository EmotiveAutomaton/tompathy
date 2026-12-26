"""Grouped out-of-sample TP271 room audit. Reference directions have no primary credit."""

import numpy as np
from r46_glass import GRID, ORTHO, calibration_error, loss, norm, project
from r46_lock import seed
from r46_panels import ci
from scipy.special import expit

TEMP = np.array([0.125, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 16.0])
# Compatibility with CARE, RAGE, RAGE, SEEKING and PLAY. Do not tune mappings on outcomes.
INTERACT = np.array([3, 5, 5, 0, 1])
ARMS = ("plain", "solo", "roomOnly", "room", "svd43", "full", "hybrid")


def ridge(x, y, tr, grid=GRID, rank=None):
    a = x[tr]
    d, v = np.linalg.eigh(a.T @ a)
    if rank:
        d, v = d[-rank:], v[:, -rank:]
    return v @ ((v.T @ (a.T @ y))[:, None] / (np.maximum(d, 0)[:, None] + grid))


def inputs(plain, solo, door):
    if solo.ndim == 3:
        # A matched pair is an ordered comparison of two full exchanges.
        # Multiplying two differences instead would be even under reversal.
        assert solo.shape[1:] == (2, 76) and door.shape == (len(solo), 2, 5)
        interaction = door * solo[:, :, 38 + INTERACT]
        both = np.concatenate((solo, door, interaction), axis=2)
        return np.column_stack((plain, both[:, 0] - both[:, 1]))
    return np.column_stack((plain, solo, door, door * solo[:, 38 + INTERACT]))


def paired(parts):
    """Keep the two uncombined room and reply readings for each pair."""
    plain, solo, d, hidden = parts
    assert all(x.ndim == 2 and len(x) == len(plain) for x in parts)
    assert len(plain) % 2 == 0
    return (
        plain[::2] - plain[1::2],
        solo.reshape(-1, 2, 76),
        d.reshape(-1, 2, 5),
        hidden[::2] - hidden[1::2],
    )


def reverse_pair(parts):
    plain, solo, d, hidden = parts
    return -plain, solo[:, ::-1], d[:, ::-1], -hidden


def path(features, y, tr, te, clamp=False):
    plain, solo, d, hidden = features
    if solo.ndim == 3:
        assert not np.any(tr & te)
        # Give both orientations the same weight in training only. The held
        # roster, its resampling unit and the number of scored pairs stay fixed.
        n = int(tr.sum())
        flipped = reverse_pair(tuple(v[tr] for v in features))
        plain, solo, d, hidden = (
            np.concatenate((a, b)) for a, b in zip(features, flipped, strict=True)
        )
        y = np.r_[y, 1 - y[tr]]
        tr = np.r_[tr, np.ones(n, bool)]
        te = np.r_[te, np.zeros(n, bool)]
    target = y[tr]
    mu = target.mean().clip(0.001, 0.999)
    assert target.shape == (tr.sum(),)
    offset = np.log(mu / (1 - mu))
    y0 = (target - mu) / (mu * (1 - mu))
    full = inputs(plain, solo, d)
    g = norm(full, tr)
    h = norm(hidden, tr)
    # Projection is fitted anew in each training split, including each inner split.
    resid, coef, cov = project(g, h, tr)
    rr = ridge(resid, y0, tr, ORTHO)
    gr = ridge(g, y0, tr)
    assert np.count_nonzero(rr[:, -1]) == 0
    p = g[te] @ gr
    other = resid[te] @ rr

    def sub(x, rank=None):
        return x[te] @ ridge(x, y0, tr, rank=rank)

    preds = [sub(g[:, :n]) for n in [plain.shape[1], -10, -5]]
    preds += [
        p,
        sub(h, 43),
        sub(h),
        (p[:, :, None] + other[:, None, :]).reshape(te.sum(), -1),
    ]
    logits = [offset + (x[:, :, None] / TEMP).reshape(te.sum(), -1) for x in preds]
    if not clamp:
        return logits
    std = full[tr].std(0)

    def shifts(pick):
        a, b, c = (
            pick // len(TEMP) // len(ORTHO),
            pick // len(TEMP) % len(ORTHO),
            pick % len(TEMP),
        )
        beta = gr[:, a]
        audit = []
        for var in [5, 3, 1, -1]:
            s = solo[te].copy()
            r = d[te].copy()
            if s.ndim == 3:
                if var >= 0:
                    s[:, 0, 38 + var] += solo[tr, :, 38 + var].std()
                else:
                    r[:, 0, 2] += d[tr, :, 2].std()
            elif var >= 0:
                s[:, 38 + var] += solo[tr, 38 + var].std()
            else:
                r[:, 2] += d[tr, 2].std()
            shift = (inputs(plain[te], s, r) - full[te]) / np.maximum(std, 1.0e-8)
            fixed = (shift @ beta) / TEMP[c]
            moved = (shift @ (beta - coef[1:] @ rr[:, b])) / TEMP[c]
            if solo.ndim == 3:
                # Check both derivatives against direct forecasts, including
                # projection of the unmodified base vectors on the changed room.
                new = (inputs(plain[te], s, r) - full[tr].mean(0)) / np.maximum(
                    std, 1.0e-8
                )
                frozen = new @ beta - p[:, a]
                changed = h[te] - coef[0] - new @ coef[1:]
                direct = frozen + changed @ rr[:, b] - other[:, b]
                np.testing.assert_allclose(fixed, frozen / TEMP[c], atol=1e-7)
                np.testing.assert_allclose(moved, direct / TEMP[c], atol=1e-7)
            ok = (
                (np.sign(fixed) == np.sign(moved))
                & (np.abs(fixed) > 1e-12)
                & (np.abs(moved) > 1e-12)
            )
            audit.append((float(fixed.sum()), float(moved.sum()), int(ok.sum())))
        return audit, b

    return logits, cov, shifts


def fit(features, y, fold, groups, tag, check):
    assert set(np.unique(fold)) == set(range(5)) and np.all((y >= 0) & (y <= 1))
    assert len(set(zip(groups, fold))) == len(set(groups))
    assert all(np.isfinite(x).all() for x in features)
    taps = np.zeros((4, 3))
    best = []
    cov = 0.0
    logits = np.full((len(y), len(ARMS)), np.nan)
    for i in range(5):
        te = fold == i
        tr = ~te
        scores = []
        for j in range(5):
            if j == i:
                continue
            check()
            v = fold == j
            a = path(features, y, tr & ~v, v)
            scores.append([loss(y[v, None], x).sum(0) for x in a])
        choices = [int(np.argmin(sum(block))) for block in zip(*scores)]
        check()
        pred, c, intervention = path(features, y, tr, te, True)
        cov = max(cov, float(c))
        logits[te] = np.column_stack([m[:, k] for m, k in zip(pred, choices)])
        shift, pen = intervention(choices[-1])
        taps += np.asarray(shift)
        best.append({"lambdaPerp": str(ORTHO[pen]), "indices": choices})
    assert np.isfinite(logits).all()
    ll = loss(y[:, None], logits)
    contrasts = ll - ll[:, [3]]
    prob = expit(logits)
    est = ci(contrasts, groups, "glass:" + tag)
    return {
        "n": len(y),
        "groups": len(np.unique(groups)),
        "folds": np.bincount(fold).tolist(),
        "arms": list(ARMS),
        "nats": ll.mean(0).tolist(),
        "gain": est,
        "ece": [float(calibration_error(y, p)) for p in prob.T],
        "cov": cov,
        "clamps": ["RAGE", "CARE", "PLAY", "D3"],
        "shift": (taps / len(y)).tolist(),
        "allSameSign": bool(np.all(taps[:, 2] == len(y))),
        "selection": best,
    }, logits


def fixture():
    r = np.random.default_rng(seed("Glass43-boundary"))
    n = 350
    x = [r.normal(size=(n, j)) for j in (5, 76, 5, 99)]
    y = r.integers(0, 2, n).astype(float)
    group = np.arange(n) // 2
    fold = group % 5
    h = fold == 4
    y2 = y.copy()
    y2[h] = 1 - y[h]
    a = path(x, y, ~h, h)
    b = path(x, y2, ~h, h)
    assert all(np.array_equal(m, k) for m, k in zip(a, b))
    assert np.allclose(
        a[-1]
        .reshape(h.sum(), len(GRID), len(ORTHO), -1)[:, :, -1]
        .reshape(h.sum(), -1),
        a[3],
    )
    s, z = fit(x, y, fold, group, "fixture", lambda: None)
    assert z.shape == (n, 7) and s["cov"] < 1e-7
    return "held target invariance, exact infinity limit, seven complete arms, projection and four clamps passed"
