"""Shuffle only the held residual's logit contribution, keeping each thread intact."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_stats import compare, interval
from r45_tp258_distill import cache
from r45_tp258_in_domain import ARMS, binary, features, loglik, penalty

HOST = "B"
NEEDS = ("TP258-in-domain", "TP258-layers")


def blocks(g, fold):
    parts = defaultdict(list)
    for i, thread in enumerate(g):
        parts[thread].append(i)
    buckets = defaultdict(list)
    for rows in parts.values():
        assert len(set(fold[rows])) == 1
        buckets[fold[rows[0]], len(rows)].append(rows)
    return [np.array(v) for v in buckets.values() if len(v) > 1]


def move(n, groups, rng):
    ix = np.arange(n)
    for group in groups:
        order = rng.permutation(len(group))
        ix[group[order]] = group[np.roll(order, 1)]
    return ix


def fixture():
    g = np.array([0, 1, 0, 1, 2, 3, 4, 5, 6, 7])
    f = np.array([0, 0, 0, 0, 0, 1, 1, 2, 2, 2])
    ix = move(len(g), blocks(g, f), np.random.default_rng(808))
    assert sorted(ix) == list(range(len(g))) and np.array_equal(f[ix], f)
    assert ix[:7].tolist() == [1, 0, 3, 2, 4, 6, 5]
    assert np.all(g[ix[7:]] != g[7:])
    own = np.asarray([-2.0, 2.0, -1.0, 1.0])
    y = (own > 0).astype(float)
    assert np.mean(loglik(y, own) - loglik(y, own[ix[:4]])) > 1


def run(w, root, check):
    fixture()
    parent = lane.read(root / "results/TP258-in-domain.json")["result"]
    held = root / "258-held.npz"
    assert parent["eligible"] and lane.pin(held) == parent["predictions"]
    with np.load(held, allow_pickle=False) as z:
        idx, g, y, fold, logits = (
            z[k] for k in ("idx", "groups", "y", "fold", "logits")
        )
    assert (len(g), len(set(g)), len(set(idx))) == (6369, 1418, 6369)
    assert set(fold) == set(range(5)) and logits.shape == (6369, len(ARMS))
    assert np.array_equal(
        np.column_stack([idx, g]), lane.read(root / "cmv-support.json")
    )
    src = root / "258-appraisal.npz"
    assert (
        lane.pin(src) == lane.read(root / "results/TP258-distill.json")["result"]["pin"]
    )
    base = cache(root, "base", check)
    with np.load(src, allow_pickle=False) as z:
        assert np.array_equal(idx, z["index"]) and np.array_equal(g, z["groups"])
        scores = np.column_stack(
            [
                base[:, 384:],
                cache(root, "need", check),
                cache(root, "worry", check),
                z["scores"],
            ]
        )
    assert base.shape == (6369, 394) and scores.shape == (6369, 38)
    # The nuisance comparator was fit separately and is never reconstructed or selected.
    raw = base[:, :384], scores, np.zeros((len(g), 1))
    full = logits[:, ARMS.index("hybrid")]
    ref = logits[:, ARMS.index("scores")]
    part = np.full(len(g), np.nan)
    delta = 0.0
    for j in range(5):
        check()
        te = fold == j
        assert not set(g[te]) & set(g[~te])
        hp = parent["audit"][j]["hp"]["hybrid"]
        design, _, variance, _ = features(raw, ~te)
        x = design["hybrid"]
        c = binary(x[~te], y[~te], penalty("hybrid", x.shape[1], *hp, variance), check)
        delta = max(delta, float(np.max(abs(x[te] @ c - full[te]))))
        part[te] = x[te, 39:] @ c[39:]
    assert delta <= 1e-6 and np.isfinite(part).all()
    groups = blocks(g, fold)
    n = sum(a.size for a in groups)
    if sum(len(a) for a in groups) < 11:
        return {"eligible": False, "reason": "insufficient donors"}
    rng = np.random.default_rng(seed("TP258:ext-negative:rotations"))
    masked = np.zeros(len(g))
    for i in range(200):
        if i % 20 == 0:
            check()
        ix = move(len(g), groups, rng)
        assert np.count_nonzero(g != g[ix]) == n and np.array_equal(fold, fold[ix])
        masked += loglik(y, full - part + part[ix]) / 200
    obs, control = loglik(y, full), loglik(y, ref)
    m, samples = compare(
        np.column_stack([obs - control, masked - control, obs - masked]),
        g,
        "TP258:ext-negative:bootstrap",
    )
    assert (
        abs(m[0] - parent["estimates"][parent["fields"].index("hybrid-scores")]) < 1e-10
    )
    return {
        "eligible": True,
        "n": len(g),
        "clusters": len(set(g)),
        "moved": n,
        "rotations": 200,
        "draws": len(samples),
        "maxLogitError": delta,
        "fields": ["original-scores", "random-scores", "original-random"],
        "estimate": m.tolist(),
        "interval": interval(m, samples)[0].T.tolist(),
        "parentPin": parent["predictions"],
    }
