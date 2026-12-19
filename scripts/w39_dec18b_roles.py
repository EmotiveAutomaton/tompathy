"""Generated tests of sampling choices, changes of role and responses to rule removal."""

import numpy as np
from scipy.special import expit
from scipy.stats import binomtest
from w39_dec18b_world import RidgeChoice, rng


def observed(p, y):
    return -p[np.arange(len(y)), y]


def paired(delta, seed):
    # Rows are complete generated people and columns are tasks.
    r = rng(seed)

    def estimate(a):
        means = a[r.integers(0, len(a), (2000, len(a)))].mean(1)
        return [float(a.mean()), *np.quantile(means, [0.025, 0.975]).tolist()]

    return {
        "person": estimate(delta.mean(1)),
        "task": estimate(delta.mean(0)),
        "halves": [float(delta[j::2].mean()) for j in [0, 1]],
    }


def corner(check):
    lines = []
    scores = {}
    for rep in range(6):
        check()
        r = rng(("corners", rep))
        n = 6000
        x = r.normal(size=(n, 8))
        strength = x[:, :4] + 0.45 * np.roll(x[:, 4:], 1, axis=1)
        utility = strength + 0.85 * np.tanh(x[:, 4:] * x[:, :4])
        y = (utility + r.gumbel(size=utility.shape)).argmax(1)
        # 800 labelled reference, 2800 development candidates, 2400 held people.
        a = slice(0, 800)
        b = slice(800, 3600)
        c = slice(3600, None)
        base = RidgeChoice().fit(x[a], y[a])
        p = base.predict_log_proba(x[b])
        expanded = np.c_[x, x[:, 4:] * x[:, :4]]
        alt = RidgeChoice().fit(expanded[a], y[a]).predict_log_proba(expanded[b])
        centres = np.stack([x[a][y[a] == j].mean(0) for j in range(4)])
        d = np.linalg.norm(x[b, None, :] - centres[None, :, :], axis=2)
        d[np.arange(len(d)), p.argmax(1)] = np.inf

        def gap(z):
            q = np.sort(z, axis=1)
            return q[:, -1] - q[:, -2]

        rules = {
            "winning margin": gap(p),
            "terminal tie": -gap(alt),
            "other centre": d.min(1),
            "intensity": np.linalg.norm(x[b], axis=1),
            "random": r.random(len(d)),
            "disagreement": np.abs(np.exp(p) - np.exp(alt)).sum(1),
        }
        for k, v in rules.items():
            chosen = np.argpartition(v, -400)[-400:] + 800
            assert (
                len(set(chosen)) == 400 and 800 <= chosen.min() <= chosen.max() < 3600
            )
            ix = np.r_[np.arange(800), chosen]
            fit = RidgeChoice().fit(expanded[ix], y[ix])
            val = observed(fit.predict_log_proba(expanded[c]), y[c])
            scores.setdefault(k, []).append(val)
    for k, vs in scores.items():
        L = np.asarray(vs)
        gain = np.asarray(scores["random"]) - L
        lines.append(
            [
                k,
                6,
                400,
                2400,
                float(L.mean()),
                float(gain.mean()),
                float(gain.mean(1).min()),
                float(gain.mean(1).max()),
            ]
        )
    return {
        "columns": [
            "selection",
            "worlds",
            "additional labels",
            "test per world",
            "nats",
            "gain vs random",
            "worst world",
            "best world",
        ],
        "rows": lines,
        "scope": "Generated sampling pilot. Scores use labelled reference predictions, never held outcomes. Independent worlds are descriptive.",
    }


def transfer(check):
    r = rng("TP216-roles")
    people = 1200
    tasks = 10
    who = np.repeat(np.arange(people), tasks)
    t = np.tile(np.arange(tasks), people)
    tr = (who < 700) & (t < 6)
    dev = (who >= 700) & (who < 900) & (t < 6)
    te = (who >= 900) & (t >= 6)
    assert not set(who[tr]) & set(who[te]) and not set(t[tr]) & set(t[te])
    x = r.normal(size=(len(t), 2))
    context = r.normal(size=(len(t), 2))
    # Shared availability strata allow intact exchange of the four task blocks.
    missing = (who % 4 + t) % 4 == 0
    role = np.where(t >= 6, 1, t % 3 == 0).astype(int)
    side = 1 - 2 * role
    signals = x * np.where(missing, 0, 1)[:, None]
    d = signals[:, 0] - signals[:, 1]
    base = np.c_[context, signals, role, missing]
    y = r.binomial(
        1, expit(context[:, 0] * 0.7 + context[:, 1] * 0.3 + side * (x[:, 0] - x[:, 1]))
    )
    models = {}
    lines = []
    values = {}
    devloss = {}
    for name, z in [
        ("direct", base),
        ("scrambled", np.c_[base, d * r.choice([-1, 1], len(d))]),
        ("aligned", np.c_[base, side * d]),
    ]:
        check()
        m = RidgeChoice().fit(z[tr], y[tr])
        models[name] = m
        L = observed(m.predict_log_proba(z), y)
        devloss[name] = float(L[dev].mean())
        values[name] = L[te].reshape(-1, 4)
        for tag, sel in [
            ("all", te),
            ("absent", te & missing),
            ("observed", te & ~missing),
        ]:
            lines.append(
                [name, tag, int(sel.sum()), devloss[name], float(L[sel].mean())]
            )
    rival = min(["direct", "scrambled"], key=devloss.get)
    compare = paired(values[rival] - values["aligned"], "TP216-role-primary")
    m = models["aligned"]
    focal = (side * d)[te].reshape(-1, 4)
    fixed = m.decision_function(np.c_[base[te], np.zeros(te.sum())])
    truth = y[te].reshape(-1, 4)
    hits = 0
    for rep in range(200):
        if rep % 10 == 0:
            check()
        perm = np.arange(300)
        for g in range(4):
            perm[g::4] = r.permutation(perm[g::4])
        assert np.array_equal(
            missing[te].reshape(-1, 4)[perm], missing[te].reshape(-1, 4)
        )
        z = fixed.reshape(-1, 4) + m.w[-2, 0] * focal[perm]
        v = (values[rival] - (np.logaddexp(0, z) - truth * z)).mean(1)
        if (
            v.mean() > 0.005
            and np.quantile(v[r.integers(len(v), size=(2000, len(v)))].mean(1), 0.025)
            > 0
        ):
            hits += 1
    return {
        "columns": [
            "model",
            "availability",
            "held trials",
            "development nats",
            "test nats",
        ],
        "rows": lines,
        "rival": rival,
        "contrast": compare,
        "passed": hits,
        "void": hits >= 21,
        "shuffleInterval": list(binomtest(hits, 200).proportion_ci()),
        "scope": "Generated, role mapping supplied. Add one cue interaction. Hold each rival forecast and direct inputs fixed during intact within-availability person shuffles.",
    }


def removal(check):
    r = rng("TP219-removal")
    n = 1500
    steps = 12
    motive = np.repeat(np.arange(6), n // 6)
    r.shuffle(motive)
    force = r.binomial(1, 0.75, (n, steps))
    skill = r.random(n)
    vigil = r.normal(size=n)
    value = np.take([0.0, 1.0, 0.7, -0.8, 0.9, 1.0], motive)
    observed_practice = value[:, None] * np.where(
        motive[:, None] == 4, np.linspace(0, 1, steps), 1
    )
    uptake = r.binomial(
        1,
        expit(
            1.4 * force
            + observed_practice
            + 0.4 * vigil[:, None]
            + 0.4 * skill[:, None]
            - 1
        ),
    )
    # Same person, same logged path, same cost and innovations in each twin.
    removed = np.tile([0, 1], n)
    idx = np.repeat(np.arange(n), 2)
    t = r.integers(0, 15, n)
    risk, resolve, place = r.binomial(1, 0.5, (3, n))
    price, delay = r.random((2, n))
    risk = risk * (1 - resolve)
    own = value * np.where(motive == 5, -1, 1)
    pressure = 1 - removed
    noise = r.gumbel(size=(n, 4))
    logits = np.c_[
        2 * pressure + own[idx] - 0.5 * price[idx],
        1.6 * risk[idx] - 0.4 * delay[idx],
        0.5 * vigil[idx] + 0.5 * place[idx],
        price[idx] + delay[idx] - 0.4 * skill[idx],
    ]
    action = (logits + noise[idx]).argmax(1)
    # New task with no sanction. Its outcome is independently drawn.
    rework = r.binomial(1, expit(own + 0.8 * risk - 0.8 * price + 0.4 * vigil))[idx]
    train = (idx < 900) & (t[idx] < 10)
    test = (idx >= 900) & (t[idx] >= 10)
    ordinary = np.c_[price, delay, place, resolve][idx]
    hist = np.c_[uptake.mean(1), uptake[:, -1], uptake[:, :6].mean(1), skill, vigil][
        idx
    ]
    residual = (uptake[:, 6:].mean(1) - uptake[:, :6].mean(1))[idx]
    plan = np.c_[ordinary, pressure, risk[idx], hist]
    predictors = {
        "raw": hist[:, :1],
        "last": hist[:, 1:2],
        "earlier": hist[:, 2:3],
        "expertise": hist[:, 3:4],
        "vigilance": hist[:, 4:],
        "enforcement": np.c_[ordinary, pressure],
        "planning": plan,
        "history interaction": np.c_[
            plan, residual, hist[:, 0] * removed, residual * removed
        ],
    }
    output = []
    pairs = {}
    for name, y in [("next check", action), ("voluntary rework", rework)]:
        check()
        trainmask = train if name == "next check" else train & (removed == 1)
        held = test if name == "next check" else test & (removed == 1)
        values = {}
        for k, x in predictors.items():
            fit = RidgeChoice().fit(x[trainmask], y[trainmask])
            L = observed(fit.predict_log_proba(x[held]), y[held])
            values[k] = L
            output.append(
                [name, k, len(np.unique(idx[held])), int(held.sum()), float(L.mean())]
            )
        delta = values["planning"] - values["history interaction"]
        pairs[name] = paired(
            delta.reshape(-1, 2 if name == "next check" else 1), "paired-" + name
        )
        # Arms are interventions, not tasks. Cluster by held template instead.
        task = t[idx[held]]
        gains = np.array([delta[task == k].mean() for k in np.unique(task)])
        res = rng("templates-" + name)
        means = gains[res.integers(len(gains), size=(2000, len(gains)))].mean(1)
        pairs[name]["task"] = [
            float(gains.mean()),
            *np.quantile(means, [0.025, 0.975]).tolist(),
        ]
    held = test[::2]
    control = action[::2][held]
    treatment = action[1::2][held]

    # The hidden ownership bit changes between twins. It must not reach the design.
    def predict(twin):
        return fit.predict_log_proba(twin[:, :-1])

    x = predictors["history interaction"][test]
    alias_gap = float(
        np.abs(
            predict(np.c_[x, own[idx[test]]]) - predict(np.c_[x, -own[idx[test]]])
        ).max()
    )
    assert alias_gap == 0
    return {
        "columns": ["outcome", "model", "people", "rows", "nats"],
        "rows": output,
        "paired": pairs,
        "keptCheck": float((control == 0).mean()),
        "removedCheck": float((treatment == 0).mean()),
        "switches": int((control != treatment).sum()),
        "aliasGap": alias_gap,
        "alias": "Identical visible paths assigned opposite private ownership have equal predictions. Ownership is unidentified.",
        "limit": "Matched generated histories. The direction of the true motivation is not a predictor. No real author, preparation or correction target.",
    }


def run(w, name, dest, check):
    return {
        "TP216-corner": corner,
        "TP216-transfer": transfer,
        "TP219-removal": removal,
    }[name](check)
