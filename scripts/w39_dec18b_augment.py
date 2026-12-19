"""Follow-up comparisons registered in AUGMENT.md after the exposed replay."""

import numpy as np
from scipy.special import expit, log_softmax
from scipy.stats import binomtest
from w39_dec18b_world import RidgeChoice, rng


def summarize(v):
    v = np.asarray(v)
    dist = rng(("world resample", len(v))).choice(v, (2000, len(v))).mean(1)
    return [
        len(v),
        float(v.mean()),
        *np.quantile(dist, [0.025, 0.975]).tolist(),
        int((v > 0).sum()),
    ]


def repeat(check):
    gains = {"original": [], "linear": []}
    for i in range(60):
        check()
        r = rng(("fresh distance", i))
        x = r.normal(size=(6000, 8))
        a = x[:, :4] + 0.45 * np.roll(x[:, 4:], 1, axis=1)
        interaction = x[:, 4:] * x[:, :4]
        g = r.gumbel(size=a.shape)
        perm = r.random(2800)
        train = np.arange(800)
        pool = np.arange(800, 3600)
        for law, e in [("original", 0.85), ("linear", 0)]:
            y = (a + e * np.tanh(interaction) + g).argmax(1)
            q = RidgeChoice().fit(x[train], y[train]).predict_log_proba(x[pool])
            centres = np.stack([x[train][y[train] == j].mean(0) for j in range(4)])
            d = np.linalg.norm(x[pool, None, :] - centres[None, :, :], axis=2)
            d[np.arange(len(pool)), q.argmax(1)] = np.inf
            design = np.c_[x, interaction]
            L = []
            for order in [perm, d.min(1)]:
                ix = np.r_[train, pool[np.argpartition(order, -400)[-400:]]]
                assert len(set(ix)) == 1200 and ix.max() < 3600
                p = (
                    RidgeChoice()
                    .fit(design[ix], y[ix])
                    .predict_log_proba(design[3600:])
                )
                L.append(-p[np.arange(2400), y[3600:]].mean())
            gains[law].append(L[0] - L[1])
    return {
        "columns": ["law", "worlds", "distance gain", "low", "high", "positive worlds"],
        "rows": [[k, *summarize(v)] for k, v in gains.items()],
        "pairedLaw": summarize(np.subtract(gains["original"], gains["linear"])),
        "limit": "Independent generated world resampling. The 400 labels come from development. No selection worlds enter this interval.",
    }


def interaction(check):
    gains = {
        (a, b): []
        for a in ["additive", "crossed"]
        for b in ["all", "observed", "absent"]
    }
    for i in range(20):
        check()
        r = rng(("fresh exchange", i))
        who = np.repeat(np.arange(1200), 10)
        t = np.tile(np.arange(10), 1200)
        tr = (who < 700) & (t < 6)
        te = (who >= 900) & (t >= 6)
        x = r.normal(size=(len(t), 2))
        context = r.normal(size=(len(t), 2))
        missing = (who % 4 + t) % 4 == 0
        role = np.where(t >= 6, 1, t % 3 == 0).astype(int)
        side = 1 - 2 * role
        signals = x * (~missing)[:, None]
        d = signals[:, 0] - signals[:, 1]
        base = np.c_[context, signals, role, missing]
        y = r.binomial(
            1,
            expit(
                context[:, 0] * 0.7 + context[:, 1] * 0.3 + side * (x[:, 0] - x[:, 1])
            ),
        )
        assert not set(who[tr]) & set(who[te]) and np.allclose(
            d - 2 * role * d, side * d
        )
        losses = {}
        for name, z in [
            ("additive", base),
            ("crossed", np.c_[base, role[:, None] * signals]),
            ("aligned", np.c_[base, side * d]),
        ]:
            m = RidgeChoice().fit(z[tr], y[tr])
            losses[name] = -m.predict_log_proba(z[te])[np.arange(te.sum()), y[te]]
        for (rival, subset), ls in gains.items():
            take = {"all": te[te], "observed": ~missing[te], "absent": missing[te]}[
                subset
            ]
            ls.append((losses[rival][take] - losses["aligned"][take]).mean())
    return {
        "columns": [
            "rival",
            "swapped trials",
            "worlds",
            "alignment gain",
            "low",
            "high",
            "positive worlds",
        ],
        "rows": [[a, b, *summarize(v)] for (a, b), v in gains.items()],
        "limit": "Generated worlds only. The ordinary crossed model can express the same alignment. World intervals do not measure human uncertainty.",
    }


def augment(w, dest, check):
    from w39_dec18b_gpu import lane
    from w39_dec18b_rank import feature_table, representation
    from w39_dec18b_selector import contrast, features, loss, means, records, study
    from w39_dec18b_trace import masks

    rows = records(w)
    tr, dv, te, u, t = masks(rows)
    y = np.array([r["y"] for r in rows])
    old = w / "cards/TP215-six/paired.npz"
    assert lane.pin(old) == lane.read(old.with_name("result.json"))["vectorsPin"]
    with np.load(old, allow_pickle=False) as z:
        assert z["id"].tolist() == [r["id"] for r in rows if r["fold"] == "test"]
        ref = z["rows_twoPart"]
    g, opts, _ = features(rows)
    extra = representation(feature_table(w, check), rows)[:, :, 3:]
    assert extra.shape[2] == 100
    s = (extra - extra[tr].mean((0, 1))) / extra[tr].std((0, 1)).clip(0.01)
    c = np.c_[s.mean(1), s.std(1)]
    fits = []
    results = []
    for alpha in [0.03, 0.1, 0.3, 1.0]:
        check()
        a = np.c_[g, alpha * c]
        gate, _ = study(
            np.stack([np.zeros_like(a), a], 1).reshape(len(y) * 2, -1),
            (y > 0).astype(int),
            tr,
        )
        v = np.c_[opts, alpha * s.reshape(len(opts), -1)]
        cond, beta = study(v, (y - 1).clip(0), tr & (y > 0))
        pred = np.c_[gate[:, 0], gate[:, 1, None] + cond]
        L = loss(pred, y)
        score = float(means(L[dv], u[dv]).mean())
        fixed = (opts @ beta[: opts.shape[1]]).reshape(-1, 5)
        focal = alpha * (s @ beta[opts.shape[1] :])
        assert np.allclose(log_softmax(fixed + focal, axis=1), cond)
        fits.append((score, alpha, L[te], gate[te], fixed[te], focal[te]))
    best = min(fits, key=lambda f: f[0])
    for score, alpha, L, gate, _, _ in fits:
        take = y[te] > 0
        gateLoss = loss(gate, take.astype(int))
        results.append(
            [
                alpha,
                score,
                float(means(L, u[te]).mean()),
                float(means(gateLoss, u[te]).mean()),
                float(means((L - gateLoss)[take], u[te][take]).mean()),
            ]
        )
    _, alpha, L, gate, fixed, focal = best
    U, inv = np.unique(u[te], return_inverse=True)
    r = rng("matched-menu-rotate")
    passes = 0
    for i in range(200):
        if i % 20 == 0:
            check()
        shift = r.integers(0, 5, len(U))[inv]
        moved = np.take_along_axis(focal, (np.arange(5) + shift[:, None]) % 5, axis=1)
        lp = log_softmax(fixed + moved, axis=1)
        v = means(ref - loss(np.c_[gate[:, 0], gate[:, 1, None] + lp], y[te]), u[te])
        if (
            v.mean() > 0.005
            and np.quantile(v[r.integers(len(v), size=(2000, len(v)))].mean(1), 0.025)
            > 0
        ):
            passes += 1
    p = dest / "comparison.npz"
    np.savez(p, id=np.array([r["id"] for r in rows])[te], loss=L, baseline=ref)
    return {
        "columns": ["multiplier", "dev nats", "test nats", "uptake", "option if taken"],
        "rows": results,
        "selected": alpha,
        "paired": contrast(ref, L, u[te], t[te], "augment"),
        "lossPin": lane.pin(p),
        "passes": passes,
        "void": passes >= 21,
        "shuffleInterval": list(binomtest(passes, 200).proportion_ci()),
        "limit": "Exposed, descriptive. The same candidate rotation per person applies only to the extra option logits. Gate and ordinary terms are fixed.",
    }


def run(w, name, dest, check):
    if name == "TP215-augment":
        return augment(w, dest, check)
    return {"TP216-replication": repeat, "TP216-interaction": interaction}[name](check)
