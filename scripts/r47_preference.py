"""Matched conditional choice logits and the gated rater model."""

from collections import defaultdict
from itertools import combinations

import numpy as np
from r47_consistency import normalized, partition
from scipy.special import logsumexp, softmax


def fit(x, y, valid, offset, penalty):
    """Multinomial ridge, with alternatives centered and padding excluded."""
    n, k, d = x.shape
    a = x.reshape(n * k, d)
    base = np.where(valid, offset, -np.inf)
    w = np.zeros(d)

    def loss(t):
        logits = (a @ t).reshape(n, k) + base
        return (
            logsumexp(logits, axis=1).sum()
            - np.sum(np.where(valid, logits, 0) * y)
            + 0.5 * penalty * (t @ t)
        )

    for _ in range(40):
        p = softmax((a @ w).reshape(n, k) + base, axis=1)
        grad = a.T @ (p - y).ravel() + penalty * w
        if abs(grad).max() < 1.0e-6:
            break
        avg = np.einsum("ij,ijd->id", p, x)
        hessian = (a.T * p.ravel()) @ a - avg.T @ avg + penalty * np.eye(d)
        delta = np.linalg.solve(hessian, grad)
        slope = grad @ delta
        if slope <= 1e-11:
            break
        current = loss(w)
        for _ in range(32):
            if loss(w - delta) <= current - 1.0e-4 * slope + 1.0e-10:
                w -= delta
                break
            delta *= 0.5
            slope *= 0.5
        else:
            raise ArithmeticError("no descent")
    else:
        raise ArithmeticError("incomplete conditional fit")
    assert np.isfinite(w).all()
    return w


def grouped(d, keep):
    who = d["who"]
    ids = np.flatnonzero(keep)
    z = ids[np.lexsort((d["rank"][ids], who[ids]))]
    return {
        int(who[x[0]]): x
        for x in np.split(z, np.flatnonzero(np.diff(who[z])) + 1)
        if len(x)
    }


def evidence(d, idx):
    """Count only independently elicited choices. Duplicate presentations remain one check."""
    if d["name"] == "dices":
        # Unique item-rater cells and binary labels, no reply tournament.
        return 0, 0, 0
    seen = {}
    repeats = {}
    pairs = defaultdict(dict)
    for i in idx:
        prompt, options = d["keys"][i]
        win = np.flatnonzero(d["y"][i])
        if len(win) != 1:
            continue
        answer = options[win[0]]
        if len(set(options)) != len(options):
            continue
        key = (prompt, tuple(sorted(options)))
        if d["repeat"][i] >= 0:
            repeats.setdefault(key, int(d["repeat"][i]))
        if key in seen:
            repeats.setdefault(key, int(answer == seen[key]))
        else:
            seen[key] = answer
        if len(options) == 2:
            a, b = sorted(options)
            pairs[prompt].setdefault((a, b), set()).add(answer == a)
    tri = ok = 0
    for rows in pairs.values():
        edges = {k: next(iter(v)) for k, v in rows.items() if len(v) == 1}
        if len(edges) < 3:
            continue
        for a, b, c in combinations(sorted({t for key in edges for t in key}), 3):
            if (a, b) in edges and (a, c) in edges and (b, c) in edges:
                tri += 1
                ok += int(not (edges[a, b] == edges[b, c] != edges[a, c]))
    return len(repeats), tri, int(sum(repeats.values()) + ok)


def direction(d, q, idx, near=False):
    rep, tri, ok = evidence(d, idx)
    checks = rep + tri
    votes = d["y"][idx]
    signals = np.einsum("ij,ijd->id", votes, q[idx])
    groups = d["group"][idx]
    nonzero = np.linalg.norm(signals, axis=1) > 1.0e-9
    signals = signals[nonzero]
    groups = groups[nonzero]
    x = q[idx][nonzero]
    # Winner relative to menu mean. The Gram matrix uses every offered choice.
    comparisons = 0
    agreement = 0.0
    if near and len(signals) > 1:
        # Compare the predicted direction of two contrasts; choose by options only.
        # The first candidate is fixed by presentation order, never the winning score.
        oriented = x[:, 0]
        polarity = votes[nonzero, 0] - 1 / d["valid"][idx][nonzero].sum(1)
        sim = normalized(oriented) @ normalized(oriented).T
        sim[groups[:, None] == groups[None, :]] = 0
        which = np.abs(sim).argmax(1)
        strength = sim[np.arange(len(which)), which]
        keep = (
            (abs(strength) >= 0.80)
            & (abs(polarity) > 1.0e-9)
            & (abs(polarity[which]) > 1.0e-9)
        )
        comparisons = int(keep.sum())
        agreement = float(
            (strength[keep] * polarity[keep] * polarity[which[keep]] > 0).sum()
        )
    if not checks or not len(signals):
        return None, (rep, tri, comparisons, agreement)
    gram = x.transpose(0, 2, 1) @ x
    norm = d["valid"][idx][nonzero].sum(1)
    gram = gram / norm[:, None, None]
    full = gram.sum(0) + 6 * np.eye(5)
    vec = signals.sum(0)
    output = np.empty(len(x))
    for group in np.unique(groups):
        hold = groups == group
        beta = np.linalg.solve(full - gram[hold].sum(0), vec - signals[hold].sum(0))
        output[hold] = signals[hold] @ beta
    reliable = (
        np.mean(0.5 + 0.5 * np.sign(output)) > 0.55
        and ok / checks >= 0.6
        and np.linalg.norm(vec) > 1.0e-9
    )
    return normalized(np.linalg.solve(full, vec)) if reliable else None, (
        rep,
        tri,
        comparisons,
        agreement,
    )


def transform(d, train, groups):
    valid = d["valid"]

    def rescale(a):
        t = np.einsum("ijd,ijd->id", a[train], a[train]) / valid[train].sum(1)[:, None]
        return a / np.maximum(np.sqrt(t.mean(axis=0)), 1.0e-7)

    x = rescale(d["x"])
    q = rescale(
        np.stack([*[x[:, :, ix].mean(2) for ix in groups], x[:, :, 29]], axis=2)
    )
    k = valid.shape[1]
    positions = np.eye(k)[:, :-1] * valid[:, :, None]
    positions = (
        positions
        - valid[:, :, None] * (positions.sum(1) / valid.sum(1)[:, None])[:, None, :]
    )
    return x, q, positions


def predict(d, rf, mf, groups, shots, check):
    fixed = d["rf"] == rf
    train = ~fixed & d["free"][:, mf]
    test = fixed & (d["mf"] == mf)
    history = fixed & d["free"][:, mf]
    assert train.any() and test.any() and not (test & (history | train)).any()
    u = d["who"]
    assert not set(u[train]) & set(u[test])
    assert not set(d["group"][test]) & set(d["group"][train | history])
    x, q, bias = transform(d, train, groups)
    valid = d["valid"]
    y = d["y"]
    xx = np.concatenate((x, bias), axis=2)
    pooled = fit(xx[train], y[train], valid[train], 0.0, 12.0)
    z = xx @ pooled
    del xx
    latent = []
    profiles = []
    for j, idx in enumerate(grouped(d, train).values()):
        if j % 80 == 0:
            check()
        latent.append(fit(x[idx], y[idx], valid[idx], z[idx], 12.0))
        vec, _ = direction(d, q, idx)
        if vec is not None:
            profiles.append(vec)
    modes = None
    sizes = np.zeros(8, int)
    minimum = max(3, int(np.ceil(0.02 * d["info"]["raters"])))
    if len(profiles) >= minimum:
        modes, members = partition(np.stack(profiles), minimum)
        sizes = np.bincount(members, minlength=8)
    vt = np.linalg.svd(np.stack(latent), full_matrices=False)[2]
    assert len(vt) >= 4
    rank = x @ vt[:4].T
    tr = grouped(d, history)
    ix = np.where(test)[0]
    rev = np.full(len(u), -1)
    rev[ix] = np.arange(len(ix))
    logits = np.full((len(ix), len(shots), 4, valid.shape[1]), np.nan)
    support = np.zeros((len(ix), len(shots), 6), int)
    for i, (person, target) in enumerate(grouped(d, test).items()):
        if i % 50 == 0:
            check()
        available = tr.get(person, np.empty(0, int))
        assert np.all(d["capacity"][target] == len(available))
        for j, m in enumerate(shots):
            if m > len(available):
                continue
            predicted = np.repeat(z[target, None, :], 4, axis=1)
            if m:
                ids = available[:m]
                a = np.concatenate((bias[ids], z[ids, :, None]), axis=2)
                beta = fit(a, y[ids], valid[ids], z[ids], 4.0)
                predicted[:, 1] += bias[target] @ beta[:-1] + beta[-1] * z[target]
                b = fit(rank[ids], y[ids], valid[ids], z[ids], 4.0)
                predicted[:, 2] += rank[target] @ b
                held, tests = direction(d, q, ids, near=True)
                minority = False
                if held is not None and modes is not None:
                    position = int((modes @ held).argmax())
                    direction0 = normalized(held + 4 * modes[position])
                    pred = q[ids] @ direction0
                    slope = fit(pred[:, :, None], y[ids], valid[ids], 0.0, 1.0)[0]
                    predicted[:, 3] = max(0.0, slope) * (q[target] @ direction0)
                    minority = sizes[position] < sizes.max()
                support[rev[target], j] = [*tests, held is not None, minority]
            assert np.isfinite(predicted).all()
            logits[rev[target], j] = np.clip(predicted, -12, 12)
    return {"ix": ix, "logits": logits, "support": support, "modes": sizes}
