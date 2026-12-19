"""Joint sensitivity, fixed prior multiplier, no new selection."""

import numpy as np
from scipy.special import log_softmax
from scipy.stats import binomtest
from w39_dec18b_gpu import lane
from w39_dec18b_rank import feature_table, representation
from w39_dec18b_selector import contrast, features, key, loss, means, records, study
from w39_dec18b_trace import masks


def run(w, name, dest, check):
    alpha = lane.read(w / "cards/TP215-augment/result.json")["selected"]
    assert name == "TP215-joint" and alpha == 0.03
    rows = records(w)
    tr, _, te, u, t = masks(rows)
    y = np.array([r["y"] for r in rows])
    b = np.array([key("G72:" + s) % 5 for s in t])
    expected = lane.read(w / "jobs/G72/done.json")["byBucket"]
    g, opt, _ = features(rows)
    x = representation(feature_table(w, check), rows)[:, :, 3:]
    p = np.full((len(rows), 4, 6), np.nan)
    raw = np.full((len(rows), 5), np.nan)
    added = raw.copy()
    q = np.full((len(rows), 2), np.nan)
    sizes = []
    for j in range(5):
        check()
        fit = tr & (b != j)
        target = te & (b == j)
        assert not set(t[target]) & set(t[fit]) and not set(u[target]) & set(u[fit])
        sizes.append([j, int(fit.sum()), int(target.sum())])
        v = alpha * (x - x[fit].mean((0, 1))) / x[fit].std((0, 1)).clip(0.01)
        gates = []
        choices = []
        for d, a in [
            (g, opt),
            (np.c_[g, v.mean(1), v.std(1)], np.c_[opt, v.reshape(len(opt), -1)]),
        ]:
            design = np.stack([np.zeros_like(d), d], axis=1).reshape(len(y) * 2, -1)
            gates.append(study(design, (y > 0).astype(int), fit)[0][target])
            sel, coef = study(a, (y - 1).clip(0), fit & (y > 0))
            choices.append(sel[target])
        q[target] = gates[1]
        raw[target] = (opt @ coef[: opt.shape[1]]).reshape(-1, 5)[target]
        added[target] = v[target] @ coef[opt.shape[1] :]
        assert np.allclose(log_softmax(raw[target] + added[target], axis=1), choices[1])
        for k, (gate, choice) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)]):
            p[target, k] = np.c_[
                gates[gate][:, 0], gates[gate][:, 1, None] + choices[choice]
            ]
    assert sizes == expected and np.allclose(np.exp(p[te]).sum(2), 1)
    labels = ["ordinary", "gate only", "option only", "both"]
    losses = {s: loss(p[te, k], y[te]) for k, s in enumerate(labels)}
    a = losses["ordinary"]
    z = losses["both"]
    r = np.random.default_rng(key("joint-rotation"))
    ids, ind = np.unique(u[te], return_inverse=True)
    passes = 0
    for i in range(200):
        if i % 20 == 0:
            check()
        shift = r.integers(0, 5, len(ids))[ind]
        moved = np.take_along_axis(
            added[te], (np.arange(5) + shift[:, None]) % 5, axis=1
        )
        lp = log_softmax(raw[te] + moved, axis=1)
        L = loss(np.c_[q[te, 0], q[te, 1, None] + lp], y[te])
        v = means(a - L, u[te])
        if (
            v.mean() > 0.005
            and np.quantile(v[r.integers(len(v), size=(2000, len(v)))].mean(1), 0.025)
            > 0
        ):
            passes += 1

    def omit(groups):
        result = []
        for item in np.unique(groups):
            m = groups != item
            result.append(float(means((a - z)[m], u[te][m]).mean()))
        return [min(result), max(result)]

    out = []
    for tag, L in losses.items():
        part = contrast(a, L, u[te], t[te], "joint-" + tag)
        out.append(
            [
                tag,
                float(means(L, u[te]).mean()),
                part["gain"],
                *part["interval"],
                part["taskGain"],
                *part["taskInterval"],
                *part["halves"],
            ]
        )
    path = dest / "joint.npz"
    np.savez(path, id=np.array([r["id"] for r in rows])[te], predictions=p[te])
    return {
        "columns": [
            "added to ordinary",
            "nats",
            "writer gain",
            "lo",
            "hi",
            "task gain",
            "lo task",
            "hi task",
            "half 1",
            "half 2",
        ],
        "rows": out,
        "paired": contrast(a, z, u[te], t[te], "joint-both"),
        "omitWriter": omit(u[te]),
        "omitTask": omit(t[te]),
        "folds": sizes,
        "lossPin": lane.pin(path),
        "passes": passes,
        "void": passes >= 21,
        "shuffleInterval": list(binomtest(passes, 200).proportion_ci()),
        "limit": "Same exposed sample, training excludes the whole target bucket. Frozen .03 was chosen on previous development writers. Rotation perturbs only the option alignment, leaving the gate unchanged.",
    }
