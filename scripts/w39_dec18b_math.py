"""Exact observations, noisy questions and a policy optimizer. No participant records."""

import numpy as np
from scipy.special import expit, softmax, xlogy


def joint(q):
    # Posterior mass after the first left reading. Integrate both second replies.
    prior = np.array([0.8, 0.2])

    def score(accuracy, copy, cost):
        mass = prior[:, None] * (
            (1 - copy) * np.array([[accuracy, 1 - accuracy], [1 - accuracy, accuracy]])
            + copy * np.array([1, 0])
        )
        return float(np.maximum(0.75 * mass.sum(0), 0.90 * mass.max(0)).sum() - cost)

    return np.array([0.75, score(0.8, q, 0.02), score(0.78, 0, 0.03)])


def source():
    cross = (0.796 - 0.7806) / 0.096
    for q in (0.0, cross, 0.25, 0.5, 0.75, 1.0):
        assert (
            np.max(abs(joint(q) - [0.75, max(0.73, 0.796 - 0.096 * q), 0.7806])) < 1e-10
        )
    x = np.array([joint(0), joint(1)])
    fixed = float(x.mean(0).max())
    informed = float(x.max(1).mean())
    assert abs(informed - fixed - 0.0077) < 1e-10 and x.mean(0).argmax() == 2
    assert abs(0.8 * 0.8 + 0.5 * 2 * 0.8 * 0.2 - 0.8) < 1e-10
    return {
        "columns": ["Copy rate", "Act", "Repeat", "Archive"],
        "rows": [[q, *joint(q).tolist()] for q in (0.0, cross, 0.5, 1.0)],
        "fixed": fixed,
        "informed": informed,
        "cross": cross,
    }


def regimes():
    # Equal regime prior. Conditional on no disagreement after n historical pairs.
    # A switch here means the new source inherited the opposite reliability regime.
    rows = []
    for n in [0, 1, 4, 16]:
        p = 0.68**n
        posterior = p / (1 + p)
        no_disagree = (p + 1) / 2
        action = int(np.argmax(joint(1 - posterior)))
        win = (
            no_disagree * joint(1 - posterior)[action] + (1 - no_disagree) * joint(0)[1]
        )
        stale = 0.5 * (p * joint(1)[action] + (1 - p) * joint(1)[1] + joint(0)[action])
        rows.append(
            [
                n,
                posterior,
                float(win),
                float(stale),
                float(0.5 * (1 - p)),
                0.7806,
                0.763,
            ]
        )
    return {
        "columns": [
            "Earlier pairs",
            "P(independent | same)",
            "Fresh payoff",
            "After reversal",
            "First wrong source after switch",
            "Always archive",
            "Always repeat",
        ],
        "rows": rows,
    }


STEPS = np.arange(-2, 3)
LOSS = (STEPS[:, None] - STEPS) ** 2
YES = STEPS[None, :] >= STEPS[1:, None]


def questions(p, believed, actual):
    base = p @ LOSS
    risk = base.min(1)

    def channel(a):
        return np.where(YES, a, 1 - a)

    y = p[:, None, :] * channel(believed)
    pos = y @ LOSS
    neg = base[:, None, :] - pos
    gain = risk[:, None] - pos.min(-1) - neg.min(-1)
    prob = y.sum(2)
    h = lambda t: -xlogy(t, t) - xlogy(1 - t, 1 - t)
    info = h(prob) - h(believed)
    t = p[:, None, :] * channel(actual)
    answered = t @ LOSS
    plus = np.take_along_axis(answered, pos.argmin(-1)[..., None], axis=-1)[..., 0]
    minus = np.take_along_axis(
        base[:, None, :] - answered, neg.argmin(-1)[..., None], axis=-1
    )[..., 0]
    return risk, gain, info, plus + minus


def priors(i, n=10000):
    return np.random.default_rng(91391 + i).dirichlet([0.6, 1, 2, 1, 0.6], n)


def batch(p, belief, actual):
    risk, gain, info, res = questions(p, belief, actual)
    choices = {"information": info, "avoidable": gain}
    targets = {
        "information": info.max(1),
        "current": risk,
        "avoidable": gain.max(1),
        "entropy": -xlogy(p, p).sum(1),
    }
    out = {"silent": float(risk.mean())}
    for q, v in choices.items():
        remain = res[np.arange(len(p)), v.argmax(1)]
        for which, rank in targets.items():
            rows = np.argsort(-rank, kind="stable")[: len(p) // 5]
            out[which + "/" + q] = float(
                risk.mean() + (remain[rows] - risk[rows]).sum() / len(p)
            )
        out["uniform/" + q] = float(0.8 * risk.mean() + 0.2 * remain.mean())
    return out


def anchor(check):
    fixture = questions(np.array([[0.2, 0.1, 0.1, 0.1, 0.5]]), 0.9, 0.9)
    np.testing.assert_allclose(fixture[1][0], [1.04, 1.36, 1.50, 1.26], atol=1e-10)
    vals = []
    for i in range(10):
        check()
        vals.append(batch(priors(i), 0.9, 0.9))
    out = {k: float(np.mean([v[k] for v in vals])) for k in vals[0]}
    expected = [1.17342, 1.03422, 0.99116, 0.98662, 0.98522]
    err = max(
        abs(out[k] - z)
        for k, z in zip(
            [
                "silent",
                "information/information",
                "current/information",
                "avoidable/information",
                "avoidable/avoidable",
            ],
            expected,
            strict=True,
        )
    )
    return {
        "columns": ["Rank / question", "Mean risk", "Gain over silence"],
        "rows": [[k, t, out["silent"] - t] for k, t in out.items()],
        "maxError": err,
        "matched": err <= 0.0001,
    }


def shift(check):
    scores = []
    for i in range(10):
        check()
        p = priors(i)

        def use(b, a, p=p):
            risk, gain, _, res = questions(p, b, a)
            ids = np.argsort(-gain.max(1), kind="stable")[:2000]
            act = gain.argmax(1)
            return risk, ids, res[np.arange(len(p)), act]

        base, ix, rem = use(0.9, 0.65)

        def realized(u):
            q, j, s = u
            return q.mean() + (s[j] - q[j]).sum() / len(q)

        # Mirror the latent step while acting from the original belief.
        _, gain, _, _ = questions(p, 0.9, 0.9)
        j = np.argsort(-gain.max(1), kind="stable")[:2000]
        a = gain.argmax(1)

        def contaminate(fraction, p=p, a=a, j=j):
            mass = (1 - fraction) * p + fraction * p[:, ::-1]
            now = mass @ LOSS
            y = np.where(YES[a], 0.9, 0.1)
            expected = (mass * y) @ LOSS
            chosen = (p * y) @ LOSS
            row = np.arange(len(p))
            costs = now[row, (p @ LOSS).argmin(1)]
            costs[j] = (
                expected[j, chosen.argmin(1)[j]]
                + (now - expected)[j, ((p @ LOSS) - chosen).argmin(1)[j]]
            )
            return costs.mean()

        miss = base.copy()
        accept = ix[base[ix] <= np.median(base[ix])]
        miss[accept] = rem[accept]
        scores.append(
            [
                base.mean(),
                realized((base, ix, rem)),
                realized(use(0.65, 0.65)),
                realized(use(0.9, 0.5)),
                miss.mean(),
                contaminate(0.25),
                contaminate(1.0),
            ]
        )
    m = np.mean(scores, axis=0)
    return {
        "columns": ["Condition", "Risk", "Gain over silent original"],
        "rows": [
            [k, float(s), float(m[0] - s)]
            for k, s in zip(
                [
                    "Silent",
                    ".90 belief / .65 true",
                    ".65 belief / .65 true",
                    ".90 belief / .50 true",
                    "High-risk half declines at .65",
                    "25% latent sign swap",
                    "Latent goal reversed",
                ],
                m,
                strict=True,
            )
        ],
        "matched": bool(max(abs(m[1] - 1.22390), abs(m[2] - 1.12645)) < 0.0001),
    }


def online(check):
    rows = []
    for level in [0.5, 0.65, 0.75, 0.9, 1.0]:
        _, g, _, _ = questions(priors(10), level, level)
        p = priors(11)
        risk, gain, _, res = questions(p, level, level)
        for cap in [0, 0.05, 0.1, 0.2, 0.4, 1.0]:
            check()
            for label, prior, rank in [
                ("Avoidable", g.max(1), gain.max(1)),
                ("Current", (priors(10) @ LOSS).min(1), risk),
            ]:
                threshold = np.quantile(prior, 1 - cap)
                ids = np.flatnonzero((rank >= threshold) & (gain.max(1) > 1.0e-10))[
                    : int(len(p) * cap)
                ]
                costs = risk.copy()
                costs[ids] = res[ids, gain.argmax(1)[ids]]
                rows.append(
                    [
                        level,
                        cap,
                        label,
                        len(ids),
                        float(costs.mean()),
                        float(risk.mean() - costs.mean()),
                    ]
                )
    return {
        "columns": ["Reliability", "Cap", "Policy", "Asked", "Risk", "Saving"],
        "rows": rows,
    }


def optimum(ref, reward, tau):
    return softmax(np.log(ref) + reward / tau, axis=-1)


def objective(p, ref, reward, tau):
    return (p * (reward - tau * np.log(p / ref))).sum(-1)


def clipped_step(z, old, counts, adv, lr, clip):
    p = softmax(z, axis=-1)
    ratio = p / old
    weights = (
        counts * ratio * adv * np.where(adv >= 0, ratio <= 1 + clip, ratio >= 1 - clip)
    )
    return z + lr * (weights - p * weights.sum(-1, keepdims=True))


def optimizer(check):
    ref = np.array([0.2, 0.45, 0.35])
    reward = np.array([np.log(4) + np.log(7 / 3), np.log(7 / 3), 0.0])
    exact = optimum(ref, reward, 1.0)
    np.testing.assert_allclose(exact, [4 / 7, 9 / 28, 3 / 28], atol=1e-14)
    rows = []
    for seed in range(8):
        check()
        gaps = []
        for learned in [False, True]:
            rng = np.random.default_rng(seed)
            z = np.log(ref)
            value = 0.0
            for _ in range(160):
                p = softmax(z)
                counts = rng.multinomial(512, p) / 512
                r = reward - np.log(p / ref)
                adv = r - (value if learned else p @ r)
                value += 0.2 * (counts @ r - value)
                for _ in range(4):
                    z = clipped_step(z, p, counts, adv, 0.25, 0.2)
            gaps.append(
                float(
                    objective(exact, ref, reward, 1.0)
                    - objective(softmax(z), ref, reward, 1.0)
                )
            )
        rows.append([seed, *gaps])
    worst = max(max(row[1:]) for row in rows)
    assert worst < 1e-4 and min(min(row[1:]) for row in rows) > -1e-12
    return {
        "columns": ["Seed", "Exact baseline gap", "Learned baseline gap"],
        "rows": rows,
        "worst": worst,
        "exact": exact.tolist(),
    }


def known():
    rows = []
    for i, mode in enumerate(
        ["null", "taste", "drift", "compliance", "order", "twin", "reversal"]
    ):
        rng = np.random.default_rng([0, 213, 0 if mode == "twin" else i])
        diff = rng.normal(size=(50, 12))
        taste = rng.normal(size=(50, 1))
        time = np.linspace(-1, 1, 12)
        extra = [
            0,
            taste * diff,
            time * diff,
            -diff,
            1,
            0,
            np.sign(time) * taste * diff,
        ][i]
        logits = diff + extra
        u = rng.random(size=diff.shape)
        labels = (u < expit(logits)).astype(int)
        if i == 0:
            base = labels.copy()
        if mode == "twin":
            np.testing.assert_array_equal(labels, base)

        def forecast(d, y):
            h = np.cumsum(d * (y - expit(d)), axis=1) - d * (y - expit(d))
            return expit(d * (1 + h * 0.15))

        p = forecast(diff, labels)
        alt = labels.copy()
        alt[:, 6:] = 1 - alt[:, 6:]
        np.testing.assert_allclose(p[:, :7], forecast(diff, alt)[:, :7], atol=1e-12)
        np.testing.assert_allclose(p + forecast(-diff, 1 - labels), 1, atol=1e-12)
        assert (forecast(0 * diff, labels) == 0.5).all()
        rows.append(
            [
                mode,
                50,
                600,
                float(np.mean(abs(expit(logits) + expit(-diff + extra) - 1)))
                if mode == "order"
                else 0.0,
                float(np.mean((p - labels) ** 2)),
            ]
        )
    return {
        "columns": ["World", "People", "Decisions", "Raw order bias", "Adapted Brier"],
        "rows": rows,
    }


def run(w, name, dest, check):
    return {
        "TP213-known": known,
        "TP217-source": source,
        "TP217-regimes": regimes,
        "TP218-anchor": lambda: anchor(check),
        "TP218-shift": lambda: shift(check),
        "TP218-online": lambda: online(check),
        "TP222-optimizer": lambda: optimizer(check),
    }[name]()
