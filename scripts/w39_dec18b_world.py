"""Made-only pilots for weekend B. No source files or fitted weights cross hosts."""

import hashlib
import itertools
import math

import numpy as np
from scipy.special import expit, logit, softmax
from scipy.stats import norm
from w39_dec18b_math import clipped_step, objective, optimum


def rng(name):
    return np.random.default_rng(
        int(hashlib.sha256(("0:weekendB:" + str(name)).encode()).hexdigest()[:16], 16)
    )


def run(w, name, dest, check):
    return {
        "TP216-made": made,
        "TP219-practice": practice,
        "TP221-tasks": tasks,
        "TP221-transfer": transfer,
        "TP222-factorial": factorial,
        "TP222-expand": lambda guard: factorial(guard, range(3, 8)),
        "TP222-power": power,
    }[name](check)


class RidgeChoice:
    """Binary or multinomial penalized logits. The intercept is unpenalized."""

    def fit(self, x, y):
        from scipy.optimize import minimize
        from scipy.special import log_softmax

        k = int(y.max()) + 1
        self.binary = k == 2
        design = np.column_stack([x, np.ones(len(x))])
        target = np.eye(k)[y]

        def objective(b):
            w = b.reshape(design.shape[1], -1)
            logits = design @ w
            if self.binary:
                logits = np.column_stack([np.zeros(len(x)), logits])
            lp = log_softmax(logits, axis=1)
            grad = design.T @ (np.exp(lp) - target)
            if self.binary:
                grad = grad[:, 1:]
            grad[:-1] += w[:-1]
            return -(target * lp).sum() + 0.5 * (w[:-1] ** 2).sum(), grad.flatten()

        init = np.zeros(design.shape[1] * (1 if self.binary else k))
        fit = minimize(
            objective,
            init,
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": 300, "ftol": 1e-11},
        )
        if not fit.success:
            raise RuntimeError(fit.message)
        self.w = fit.x.reshape(design.shape[1], -1)
        return self

    def decision_function(self, x):
        a = np.column_stack([x, np.ones(len(x))]) @ self.w
        return a[:, 0] if self.binary else a

    def predict_log_proba(self, x):
        from scipy.special import log_softmax

        z = self.decision_function(x)
        if self.binary:
            z = np.column_stack([np.zeros(len(x)), z])
        return log_softmax(z, axis=1)


def made(check):

    out = []
    for mode in [0, 1, 4, 13, 24, "overlap", "continuous", "scalar", "alias"]:
        check()
        n = 4800
        k = mode if isinstance(mode, int) else 13
        r = rng(("made", mode if mode != "alias" else "scalar"))
        skill = r.normal(size=n)
        style = r.normal(size=n)
        time = r.integers(0, 6, n)
        a = r.normal(size=(n, 24))
        drive = np.zeros_like(a)
        if k:
            z = a[:, :k]
            if mode == "continuous":
                drive[:, :k] = z
            elif mode in ("scalar", "alias"):
                drive[:, :k] = style[:, None]
            elif mode == "overlap":
                drive[:, :k] = np.maximum(z - 0.4, 0)
            elif k == 1:
                drive[:, 0] = z[:, 0] > 0
            else:
                drive[np.arange(n), z.argmax(1)] = 1.0
        obs = drive + 0.3 * style[:, None] + 0.45 * r.normal(size=a.shape)
        mask = r.random(obs.shape) > expit(-2 + style[:, None])
        x = np.column_stack([skill, style, time, np.mean(mask, 1)])
        readings = np.column_stack([obs * mask, mask])
        signal = drive @ np.cos(np.arange(24))
        # Visibility is observed. Hidden searches are omitted from the target.
        shown = r.random(n) < 0.85
        train = (np.arange(n) < 3200) & shown
        test = (np.arange(n) >= 3200) & shown
        for target, weight in [("inspect", 1), ("cease", -0.7)]:
            prob = expit(0.25 * skill + 0.35 * style - 0.08 * time + weight * signal)
            y = (r.random(n) < prob).astype(int)

            def fit(v, train=train, y=y, test=test):
                fit = RidgeChoice().fit(v[train], y[train])
                z = fit.decision_function(v[test])
                return float(np.mean(np.logaddexp(0, z) - y[test] * z))

            full = np.column_stack([x, readings])
            _u, _s, v = np.linalg.svd(
                readings[train] - readings[train].mean(0), full_matrices=False
            )
            direct = fit(full)
            low = fit(np.column_stack([x, readings @ v[:4].T]))
            rand = fit(
                np.column_stack([x, readings @ np.linalg.qr(r.normal(size=(48, 4)))[0]])
            )
            out.append(
                [
                    str(mode),
                    target,
                    int(test.sum()),
                    int((~shown).sum()),
                    fit(x),
                    direct,
                    low,
                    rand,
                    fit(np.column_stack([x, signal])),
                ]
            )
    assert [z[1:] for z in out[-4:-2]] == [z[1:] for z in out[-2:]]
    return {
        "columns": [
            "latent",
            "action",
            "test",
            "unseen",
            "ordinary",
            "direct",
            "four components",
            "random four",
            "latent supplied",
        ],
        "rows": out,
        "aliasIdentical": True,
    }


def practice(check):

    out = []
    for name in [
        "enforcement",
        "commitment",
        "agreement",
        "conflict",
        "internalized",
        "changed",
        "ambiguous",
    ]:
        check()
        r = rng(("practice", name))
        n = 4800
        pressure, risk, removed, resolved, place, changed = [
            r.integers(0, 2, n) for _ in range(6)
        ]
        duration, cost, skill, habit = r.random((4, n))
        own = {
            "enforcement": 0,
            "commitment": 1,
            "agreement": 1,
            "conflict": -1,
            "internalized": 0.7,
            "changed": 1,
            "ambiguous": 0,
        }[name]
        credibility = np.zeros(n) if name == "commitment" else pressure * (1 - removed)
        target = own * (1 - 2 * changed) if name == "changed" else np.full(n, own)
        if name == "ambiguous":
            target = r.choice([-1.0, 1.0], n)
        old = r.binomial(8, expit(pressure + 0.7 * skill + habit + own - 1.3))
        last = r.binomial(1, (old + 1) / 10)
        private = risk * (1 - resolved)
        payoff = np.column_stack(
            [
                1.6 * credibility,
                1.8 * private + target,
                0.6 * target + changed * (name == "changed"),
                0.6 + cost + duration * 0.5,
            ]
        )
        action = (payoff + r.gumbel(size=payoff.shape)).argmax(1)
        train = np.arange(n) < 3200
        for label, y in [
            ("next check", action),
            (
                "voluntary correction",
                r.binomial(1, expit(target + private + skill - cost - 0.6)),
            ),
        ]:
            cols = [
                old,
                last,
                skill,
                habit,
                credibility,
                private,
                duration,
                cost,
                place,
                changed,
                pressure,
            ]
            x = np.column_stack(cols)
            scores = []
            for indices in [
                [0],
                [1],
                [0, 1],
                [2],
                [3],
                [4],
                [4, 5, 6, 7],
                [*range(11)],
            ]:
                a = x[:, indices]
                f = RidgeChoice().fit(a[train], y[train])
                ll = -f.predict_log_proba(a[~train])[
                    np.arange((~train).sum()), y[~train]
                ]
                scores.append(float(ll.mean()))
            out.append([name, label, int((~train).sum()), *scores])
    return {
        "columns": [
            "regime",
            "target",
            "new paths",
            "count",
            "last",
            "uptake",
            "skill",
            "vigilance",
            "rule",
            "instrumental",
            "all visible",
        ],
        "rows": out,
    }


def problems():
    import statistics

    fn = {
        "sum": (sum, lambda a: np.add.reduce(a)),
        "mean": (statistics.mean, lambda a: sum(a) / len(a)),
        "minimum": (min, lambda a: np.minimum.reduce(a)),
        "maximum": (max, lambda a: np.maximum.reduce(a)),
        "positive": (
            lambda a: sum(x > 0 for x in a),
            lambda a: np.count_nonzero(np.array(a) > 0),
        ),
        "range": (lambda a: max(a) - min(a), lambda a: np.ptp(a)),
    }
    for i, (op, (target, verify)) in enumerate(fn.items()):
        for j in range(10):
            src = rng(("case", i, j))
            tests = [src.integers(-20, 21, size=6 + j % 4).tolist() for _ in range(5)]
            yield (
                op,
                j,
                "operation holdout"
                if i >= 4
                else ("template holdout" if j >= 8 else "practice"),
                tests,
                target,
                verify,
            )


def tasks(check):
    groups = {}
    for op, j, part, tests, target, verify in problems():
        check()
        a = groups.setdefault((op, part), [0, 0, 0])
        a[0] += 1
        for t in tests:
            assert math.isclose(target(t), verify(t), abs_tol=1e-10)
            a[1] += 1
            a[2] += int(target(t) != target(t[:-1]))
    assert sum(v[0] for v in groups.values()) == 60
    return {
        "columns": ["operation", "split", "variants", "checks", "truncation detected"],
        "rows": [[*k, *v] for k, v in groups.items()],
    }


def transfer(check):
    out = []
    for goal in ["learn", "delegate", "mixed"]:
        r = rng(("assignment", goal))
        n = 6000
        # Assign a single plan per simulated person before exposure.
        plan = r.permutation(n) % 5
        skill = r.normal(size=n)
        tired = r.random(n)
        switch = r.random(n) < 0.12
        pre = r.random(n) < expit(skill - 0.45)
        practice = np.take([0.1, 0.8, 0.65, 0.45, 0.3], plan)
        delay = r.random(n) < expit(skill - 0.45 + practice * (1 - 0.6 * tired))
        correct = r.random(n) < expit(
            skill + np.take([3, 1.7, 1.1, 0.7, 0], plan) - tired * 0.3
        )
        cost = np.take([15, 50, 55, 62, 80], plan)
        drop = r.random(n) < (0.04 + tired * 0.15 + 0.08 * switch + 0.05 * (cost > 60))
        for k, arm in enumerate(["formula", "prefix", "hint", "clarify", "unaided"]):
            check()
            m = plan == k
            done = m & ~drop
            out.append(
                [
                    goal,
                    arm,
                    int(m.sum()),
                    int((m & switch).sum()),
                    int((m & drop).sum()),
                    float(correct[done].sum() / m.sum()),
                    float(pre[m].mean()),
                    float(delay[done].sum() / m.sum()),
                    float(delay[done].mean() - pre[done].mean()),
                    float(cost[m].sum() / correct[done].sum()),
                    float(cost[m].sum() / delay[done].sum()),
                ]
            )
    return {
        "columns": [
            "goal",
            "plan",
            "assigned",
            "reversed",
            "lost",
            "execution / assigned",
            "pre",
            "delay / assigned",
            "paired retained gain",
            "sec / execution",
            "sec / transfer",
        ],
        "rows": out,
    }


def mock(goal, ids):
    if len(set(ids)) != len(ids):
        raise ValueError("repeat enrolment")
    out = {}
    for g in sorted(set(goal)):
        group = sorted(i for i, t in zip(ids, goal, strict=True) if t == g)
        a = rng(("mock", g)).permutation(len(group)) % 4
        for i, k in zip(group, a, strict=True):
            out[i] = (int(k), 0.25)
    return out


def power(check):
    # Four sessions per person, six two-sided pairs. Beta-binomial design effect.
    rows = []
    alpha = 0.05 / 6
    z = norm.isf(alpha / 2)
    mockup = mock(np.repeat(["learn", "delegate", "mixed"], 80), list(range(240)))
    assert len(mockup) == 240 and all(
        sum(x[0] == k for x in mockup.values()) == 60 for k in range(4)
    )
    for p, g, drop, rho in itertools.product(
        [0.3, 0.5, 0.7], [0.02, 0.05, 0.1], [0, 0.1, 0.3], [0, 0.2, 0.5]
    ):
        check()
        sd = math.sqrt(
            (p * (1 - p) + (p + g) * (1 - p - g)) * (1 + 3 * rho) / (4 * (1 - drop))
        )
        n = math.ceil(((z + norm.ppf(0.90)) * sd / g) ** 2)
        # One person-level violation endpoint, zero observed, one-sided family bound.
        floor = math.ceil(math.log(0.05 / 4) / math.log(0.99) / (1 - drop))
        chosen = max(n, floor)
        delta = g * math.sqrt(chosen) / sd
        sim = rng(("power", p, g, drop, rho)).normal(delta, 1, 20000)
        rows.append(
            [
                p,
                g,
                drop,
                rho,
                n,
                floor,
                chosen,
                4 * chosen,
                float((abs(sim) > z).mean()),
            ]
        )
    return {
        "columns": [
            "base",
            "gain",
            "attrition",
            "ICC",
            "efficacy",
            "zero harm floor",
            "people per arm",
            "total",
            "normal MC power",
        ],
        "rows": rows,
        "mockAssigned": 240,
        "provisionalCeiling": 0.01,
        "planningOnly": True,
    }


def rewards(counts):
    x = logit((counts + 0.5) / 401)
    return np.column_stack([x, np.zeros(len(x))])


def pilot(seed, steps, check):
    import time

    t0 = time.monotonic()
    n = 8
    r = rng(("fit", seed))
    ref = np.tile([0.35, 0.4, 0.25], (n, 1))
    states = np.repeat(np.arange(n // 2), 2)
    flag = np.tile([-1, 1], n // 2)
    base = np.column_stack([0.6 * np.cos(states), 0.5 * np.sin(states)])
    learned = {}
    for endpoint in ("immediate", "delayed", "tie"):
        truth = base + flag[:, None] * np.array(
            [0.15, -0.1] if endpoint == "immediate" else [-0.65, 0.7]
        )
        if endpoint == "tie":
            truth[:] = 0
        prob = expit(truth)
        draws = [r.binomial(400, prob) for _ in range(3)]
        for enabled in [False, True]:
            # The same sampled votes, aggregated by the visible feature map.
            index = np.arange(n) if enabled else states
            q = ref if enabled else ref[::2]
            values = []
            for obs in draws:
                v = rewards(obs)
                values.append(v if enabled else v.reshape(-1, 2, 3).mean(1))
            mu = values[0].mean()
            scale = max(0.1, float(values[0].std()))
            train, valid, test = [(a - mu) / scale for a in values]
            learned[endpoint, enabled] = (train, valid, test, index, q)
    # Vectorize the policy grid over endpoint x tau x rate x clip, keeping seeds paired.
    rows = []
    grid = list(
        itertools.product(
            ["immediate", "delayed", "tie"],
            [0.01, 0.1, 1.0],
            [0.0001, 0.001],
            [0.1, 0.2],
        )
    )
    for enabled in (False, True):
        a = [learned[k[0], enabled] for k in grid]
        train, val, test = [np.stack([v[j] for v in a]) for j in range(3)]
        q = np.stack([v[4] for v in a])
        tau, rate, clip = [
            np.array([v[j] for v in grid])[:, None, None] for j in (1, 2, 3)
        ]
        target = optimum(q, train, tau)

        def obj(p, v, q=q, tau=tau):
            return objective(p, q, v, tau).mean(1)

        logits = np.log(q)
        value = np.zeros_like(train[:, :, :1])
        best = obj(q, val)
        base_valid = best.copy()
        policy = q.copy()
        when = np.zeros(len(a), int)
        flat = np.zeros_like(when)
        at = when.copy()
        gen = rng(("draw", seed))
        for j in range(1, steps + 1):
            if j % 100 == 1:
                check()
            live = flat < 5
            if not live.any():
                break
            old = softmax(logits, axis=-1)
            # 32 on-policy draws per state via sequential binomials. Mean gradients.
            count0 = gen.binomial(32, old[:, :, 0])
            count1 = gen.binomial(
                32 - count0, np.clip(old[:, :, 1] / (1 - old[:, :, 0]), 0, 1)
            )
            c = np.stack([count0, count1, 32 - count0 - count1], axis=-1) / 32.0
            shaped = train - tau * np.log(old / q)
            adv = shaped - value
            value += 0.08 * ((c * shaped).sum(-1, keepdims=True) - value)
            for _ in range(4):
                next_z = clipped_step(logits, old, c, adv, rate, clip)
                logits[live] = next_z[live]
            if j % 100 == 0:
                p = softmax(logits, axis=-1)
                v = obj(p, val)
                improved = (v > best + 0.001) & live
                at[live] = j
                flat[live] += 1
                flat[improved] = 0
                policy[improved] = p[improved]
                best[improved] = v[improved]
                when[improved] = j
        gap = obj(target, train) - obj(policy, train)
        assert np.isfinite(gap).all() and gap.min() > -1e-10
        for endpoint in ("immediate", "delayed", "tie"):
            idx = [i for i, k in enumerate(grid) if k[0] == endpoint]
            best_i = max(idx, key=lambda i: best[i])
            for i in idx:
                p = policy[i]
                k = grid[i]
                rows.append(
                    [
                        seed,
                        endpoint,
                        enabled,
                        *k[1:],
                        int(when[i]),
                        int(at[i]),
                        i == best_i,
                        float(best[i] - base_valid[i]),
                        float(gap[i]),
                        float((obj(policy, test) - obj(q, test))[i]),
                        float(np.mean((p * np.log(p / q[i])).sum(1))),
                        float(-np.mean((p * np.log(p)).sum(1))),
                        float((obj(policy, train) - obj(policy, test))[i]),
                    ]
                )
    return rows, time.monotonic() - t0


def factorial(check, seeds=range(3)):
    rows = []
    times = []
    for s in seeds:
        rows_s, t = pilot(s, 2000, check)
        rows.extend(rows_s)
        times.append(t)
    return {
        "columns": [
            "seed",
            "votes",
            "signal",
            "tau",
            "rate",
            "clip",
            "best step",
            "stop",
            "chosen",
            "validation gain",
            "exact train gap",
            "test gain",
            "KL",
            "entropy",
            "optimism",
        ],
        "rows": [r for r in rows if r[8]],
        "grid": rows,
        "seedSeconds": times,
        "beta": 0,
        "normalizeAdvantages": False,
        "simulated": True,
    }
