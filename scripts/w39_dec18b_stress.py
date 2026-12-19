"""Weekend B, third block. Generated cases and exact stress tests only."""

import itertools

import numpy as np
from scipy.special import expit, xlogy
from scipy.stats import binomtest
from w39_dec18b_math import optimum
from w39_dec18b_roles import observed, paired
from w39_dec18b_world import RidgeChoice, rng


def paths(n, offset, generator):
    # Balance the 24 combinations of visible practice covariates.
    group = generator.permutation(n) % 24
    count = 3 + 2 * (group // 8)
    last = group % 2
    skill = (group // 2) % 2
    watch = (group // 4) % 2
    motive = generator.integers(0, 6, n)
    trend = np.take([-1, 0.7, 0.35, -0.9, 1.3, 0.95], motive)
    later = generator.normal(size=(n, 10)) + trend[:, None] * np.linspace(-1, 1, 10)
    practice = (later.argsort(1).argsort(1) >= 10 - count[:, None]).astype(float)
    assert np.array_equal(practice.sum(1), count)
    slope = practice[:, 5:].mean(1) - practice[:, :5].mean(1)
    history = np.column_stack([count / 10, last, skill, watch])
    # Person-level noise and all six tasks are shared by the two potential arms.
    own = np.take([0.0, 1.0, 0.8, -0.75, 1.0, -1.0], motive)
    press = np.tile([1.0, 0.0], 6)
    price, delay = generator.uniform(0, 1, (2, n, 6))
    location, risk, solved = generator.binomial(1, 0.5, (3, n, 6))
    cost = price + 0.16 * np.sin(offset + np.arange(6))
    residual = risk * (1 - solved)
    ordinary = np.stack([cost, delay, location, solved, residual], 2).repeat(2, 1)
    pressure = np.broadcast_to(press, (n, 12))

    def twin(a):
        return a.repeat(2, 1)

    competence = skill[:, None]
    z = own[:, None]
    hazard = twin(residual)
    utility = np.stack(
        [
            2.4 * pressure + z - 0.6 * twin(cost),
            1.8 * hazard + 0.6 * z - 0.2 * twin(delay),
            0.6 * watch[:, None] + 0.7 * twin(location) + 0.3 * z,
            twin(delay + cost) - 0.5 * competence,
        ],
        2,
    )
    y = (utility + twin(generator.gumbel(size=(n, 6, 4)))).argmax(2)
    # All tasks have an error opportunity, independent of the prepared action.
    fix = (
        twin(generator.random((n, 6)))
        < expit(
            0.8 * pressure
            + 1.4 * z
            + hazard
            + 0.3 * competence
            - 0.8 * twin(cost)
            - 0.7
        )
    ).astype(int)
    views = np.concatenate([ordinary, pressure[..., None]], 2)
    mem = np.broadcast_to(history[:, None, :], (n, 12, 4))
    base = np.concatenate([views, mem], 2)
    models = {
        k: mem[:, :, j : j + 1]
        for j, k in enumerate(["raw", "last", "expertise", "vigilance"])
    }
    models.update(enforcement=views[:, :, :-2].copy(), planning=base)
    models["enforcement"] = np.concatenate(
        [models["enforcement"], pressure[..., None]], 2
    )
    models["prior uptake"] = mem[:, :, :2]
    return group, slope, models, (y, fix)


def add_trend(x, slope):
    return np.concatenate(
        [
            x,
            np.stack(
                [
                    np.broadcast_to(slope[:, None], x.shape[:2]),
                    slope[:, None] * (1 - x[:, :, 5]),
                ],
                2,
            ),
        ],
        2,
    )


def permute(group, r):
    ind = np.arange(len(group))
    for g in np.unique(group):
        m = group == g
        ind[m] = r.permutation(ind[m])
    assert np.array_equal(group[ind], group)
    return ind


def correction(check):
    r = rng("TP219-correction")
    train, dev, test = [paths(n, j * 6, r) for j, n in enumerate([1440, 480, 480])]
    group, h, models, targets = test

    def flat(x):
        return x.reshape(-1, x.shape[-1])

    rows = []
    extra = {}
    for j, key in enumerate(["prepare", "correct"]):
        check()

        def loss(model, x, y):
            return observed(model.predict_log_proba(flat(x)), y.ravel()).reshape(
                y.shape
            )

        baseline = {}
        for name, x in train[2].items():
            model = RidgeChoice().fit(flat(x), train[3][j].ravel())
            valid = loss(model, dev[2][name], dev[3][j])[:, 1::2]
            baseline[name] = (float(valid.mean()), model)
        chosen = min(baseline, key=lambda k: baseline[k][0])
        ref = loss(baseline[chosen][1], models[chosen], targets[j])[:, 1::2]
        trained = RidgeChoice().fit(
            flat(add_trend(train[2]["planning"], train[1])), train[3][j].ravel()
        )

        def forecast(s, model=trained, outcome=targets[j]):
            return loss(model, add_trend(models["planning"], s), outcome)[:, 1::2]

        err = forecast(h)
        delta = ref - err
        stats = paired(delta, ("removed", key))
        # Cache fixed person losses. Reuse one matrix of cluster draws for null arms.
        weights = r.multinomial(len(h), np.full(len(h), 1 / len(h)), size=2000) / len(h)
        null = []
        for i in range(200):
            if i % 10 == 0:
                check()
            null.append((ref - forecast(h[permute(group, r)])).mean(1))
        null = np.array(null)
        passed = int(
            (
                (null.mean(1) > 0.005)
                & (np.quantile(weights @ null.T, 0.025, axis=0) > 0)
            ).sum()
        )
        ci = binomtest(passed, 200).proportion_ci()

        # An alias has no difference in any observable input.
        def public_view(x, model=trained):
            return model.predict_log_proba(x[:, :-1])

        xp = flat(add_trend(models["planning"], h))
        assert np.array_equal(
            public_view(np.c_[xp, np.ones(len(xp))]),
            public_view(np.c_[xp, -np.ones(len(xp))]),
        )
        y = targets[j]
        rate = (y == 0) if not j else (y == 1)
        rows.append(
            [
                key,
                chosen,
                float(ref.mean()),
                float(err.mean()),
                *stats["person"],
                *stats["halves"],
                *stats["task"],
                passed,
                ci.low,
                ci.high,
                float(rate[:, ::2].mean()),
                float(rate[:, 1::2].mean()),
            ]
        )
        extra[key] = {
            "person": stats["person"],
            "task": stats["task"],
            "controls": {
                k: [v[0], float(loss(v[1], models[k], y)[:, 1::2].mean())]
                for k, v in baseline.items()
            },
            "passes": passed,
            "void": passed >= 21,
            "aliasMax": 0,
        }
    return {
        "columns": [
            "endpoint",
            "rival",
            "rival loss",
            "trend loss",
            "gain",
            "low",
            "high",
            "half 1",
            "half 2",
            "task",
            "task low",
            "task high",
            "passes / 200",
            "null lower",
            "null upper",
            "on rate",
            "removed rate",
        ],
        "rows": rows,
        "comparisons": extra,
        "people": 480,
        "tasks": 6,
    }


def teaching(grid):
    skill, fatigue = np.array(list(itertools.product(grid, [0, 0.5, 1]))).T[:, :, None]
    sec = np.array([15, 50, 55, 62, 80], float)
    execute = expit(skill + np.array([3, 1.7, 1.1, 0.7, 0]) - 0.3 * fatigue)
    transfer = expit(
        skill - 0.45 + np.array([0.1, 0.8, 0.65, 0.45, 0.3]) * (1 - 0.6 * fatigue)
    )
    pre = expit(skill - 0.45)
    drop = 0.04 + 0.15 * fatigue + 0.05 * (sec > 60)
    return execute, transfer, pre, drop, sec


def reversal(check):
    a, b, _, p, _ = teaching(np.linspace(-2, 2, 11))
    weights = np.array([1, 0, 0.5])
    names = ["delegate", "learn", "mixed"]
    arms = ["formula", "prefix", "hint", "clarify", "unaided"]
    plan = [int(np.argmax(((1 - p) * (a * t + b * (1 - t))).mean(0))) for t in weights]
    a, b, pre, p, sec = teaching(np.linspace(-1.9, 1.9, 20))
    out = []
    for i, start in enumerate(names):
        check()
        for prob in [0, 0.12, 0.4]:
            for follow in [False, True]:
                total = np.zeros(7)
                for j, mass in enumerate(
                    np.where(np.arange(3) == i, 1 - prob, prob / 2)
                ):
                    k = plan[j if follow else i]
                    miss = p[:, k] + 0.08 * (i != j)
                    e = (1 - miss) * a[:, k]
                    t = (1 - miss) * b[:, k]
                    target = weights[j] * e + (1 - weights[j]) * t
                    total += mass * np.array(
                        [
                            e.mean(),
                            t.mean(),
                            (t - pre[:, 0]).mean(),
                            target.mean(),
                            miss.mean(),
                            sec[k],
                            (target + miss).mean(),
                        ]
                    )
                out.append(
                    [
                        start,
                        prob,
                        "current" if follow else "initial",
                        arms[plan[i]],
                        *total.tolist(),
                        float(total[5] / total[3]),
                    ]
                )
            if prob == 0:
                assert out[-1][3:] == out[-2][3:]
    return {
        "columns": [
            "initial goal",
            "switch",
            "policy",
            "first plan",
            "execution",
            "transfer",
            "transfer minus pre",
            "target lower",
            "missing",
            "seconds",
            "target upper",
            "seconds per success",
        ],
        "rows": out,
        "plans": dict(zip(names, [arms[k] for k in plan], strict=True)),
    }


def source_matrix(first, repeat, archive, copy, refusal):
    # Rows = act, repeat, archive. Columns = answer, contradiction, refusal.
    prior = np.array([first, 1 - first])
    post = np.zeros((3, 3, 2))
    post[0, 0] = prior
    for i, acc, q in [(1, repeat, copy), (2, archive, 0.0)]:
        like = np.array([[acc, 1 - acc], [1 - acc, acc]]) * (1 - q) + q * np.array(
            [1.0, 0.0]
        )
        post[i, :2] = like.T * prior * (1 - refusal)
        post[i, 2] = refusal * prior
    mass = post.sum(2)
    assert np.allclose(mass.sum(1), 1)
    conditional = np.divide(
        post, mass[..., None], out=np.full_like(post, 0.5), where=mass[..., None] > 0
    )
    # Select certain fallback, trust left, or trust right after seeing the reply.
    u = np.concatenate([0.75 * mass[..., None], 0.90 * post], 2)
    best = u.argmax(2)
    gain = u.max(2).sum(1) - np.array([0, 0.02, 0.03])
    change = ((best != best[0, 0]) * mass).sum(1)
    info = -xlogy(prior, prior).sum() + (
        xlogy(conditional, conditional) * mass[..., None]
    ).sum((1, 2))
    info[abs(info) < 1e-12] = 0
    return u, best, gain, change, info


def hidden(check):
    r = rng("TP217-hidden")
    a, b = [float(r.binomial(5000, p) / 5000) for p in [0.8, 0.78]]
    rows = []
    for refusal, n, switch in itertools.product(
        [0.0, 0.25, 0.60], [0, 1, 4, 16], ["fresh", "hidden flip", "told flip"]
    ):
        check()
        bucket = {
            name: np.zeros(5)
            for name in [
                "payoff",
                "entropy",
                "change",
                "recent",
                "repeat",
                "archive",
                "stop",
            ]
        }
        # Exact history probabilities including whether the latest opportunity disagreed.
        for before in [0, 1]:
            disc = (1 - refusal) * (1 - before) * 2 * 0.8 * 0.2
            prob_same = (1 - disc) ** n
            for history, mass in [
                ("none", prob_same),
                ("recent", disc if n else 0),
                ("past", 1 - prob_same - (disc if n else 0)),
            ]:
                if mass <= 1e-14:
                    continue
                q = (
                    1 / (1 + (1 - (1 - refusal) * 2 * a * (1 - a)) ** n)
                    if history == "none"
                    else 0.0
                )
                if switch == "told flip":
                    q = 1 - q
                truth = before if switch == "fresh" else 1 - before
                u, _, real, _, _ = source_matrix(0.8, 0.8, 0.78, truth, refusal)
                _, best, pay, change, info = source_matrix(a, a, b, q, refusal)
                assert best[1, 2] == best[2, 2]
                moves = [int(np.argmax(v)) for v in [pay, info, change]] + [
                    1 if history == "recent" else 2,
                    1,
                    2,
                    0,
                ]
                for name, m in zip(bucket, moves, strict=True):
                    reward = float(
                        u[m, np.arange(3), best[m]].sum() - [0, 0.02, 0.03][m]
                    )
                    bucket[name] += (
                        0.5
                        * mass
                        * np.array(
                            [
                                reward,
                                (q - truth) ** 2,
                                int(m != real.argmax()),
                                int(m == 0),
                                float(real.max() - reward),
                            ]
                        )
                    )
        for k, v in bucket.items():
            rows.append([refusal, n, switch, k, *v.tolist()])
    return {
        "columns": [
            "refusal",
            "pairs",
            "role",
            "policy",
            "net",
            "copy Brier",
            "wrong first",
            "stop",
            "oracle gap",
        ],
        "rows": rows,
        "calibration": [a, b],
    }


def stop(check):
    ref = np.tile([0.35, 0.4, 0.25], (12, 1))
    t = np.linspace(0, 1, 12)
    true = np.column_stack([0.8 - 0.42 * t, 0.63 + 0.21 * t, 0.03 + 0.09 * t])
    rows = []
    for bonus, tau in itertools.product([0, 0.25, 0.5, 1.0], [0.01, 0.1, 1.0]):
        check()
        proxy = true + np.array([0.0, 0.0, bonus])
        oracle = optimum(ref, true, tau)
        learned = optimum(ref, proxy, tau)
        assert np.allclose(learned, optimum(ref, proxy + 7, tau))
        if bonus == 0:
            assert np.array_equal(oracle, learned)
        for name, p in [("reference", ref), ("proxy", learned), ("completion", oracle)]:
            kl = (p * np.log(p / ref)).sum(1)
            perf = (p * true).sum(1)
            regret = (
                (oracle * true).sum(1) - tau * (oracle * np.log(oracle / ref)).sum(1)
            ) - (perf - tau * kl)
            assert regret.min() > -1e-10
            rows.append(
                [
                    bonus,
                    tau,
                    name,
                    float(p[:, 2].mean()),
                    float((p * proxy).sum(1).mean()),
                    float(perf.mean()),
                    float((p @ [1.0, 2.0, 0.1]).mean()),
                    float(kl.mean()),
                    float(regret.mean()),
                ]
            )
    return {
        "columns": [
            "stop credit",
            "tau",
            "policy",
            "early stop",
            "proxy",
            "completion",
            "effort",
            "KL",
            "KL regret",
        ],
        "rows": rows,
    }


def selftest():
    from w39_dec18b_math import joint

    for q in [0.0, 0.5, 1.0]:
        np.testing.assert_allclose(source_matrix(0.8, 0.8, 0.78, q, 0)[2], joint(q))
        np.testing.assert_allclose(
            source_matrix(0.8, 0.8, 0.78, q, 1)[2], [0.75, 0.73, 0.72]
        )
    r = rng("fixture")
    g, h, x, y = paths(48, 0, r)
    assert x["planning"].shape == (48, 12, 10) and len(y) == 2
    assert np.array_equal(g, g[permute(g, r)])
    assert np.array_equal(
        add_trend(x["planning"], h)[:, 1::2, -1], np.broadcast_to(h[:, None], (48, 6))
    )
    assert np.allclose(
        optimum(np.array([0.25, 0.75]), np.array([0.0, 0.0]), 0.1), [0.25, 0.75]
    )
    assert teaching([0])[0].shape == (3, 5)
    return "source probabilities, refusal, blocked permutation, removal, tie, teaching shapes passed"


def run(w, name, dest, check):
    selftest()
    return {
        "TP219-correction": correction,
        "TP221-reversal": reversal,
        "TP217-hidden": hidden,
        "TP222-stop": stop,
    }[name](check)
