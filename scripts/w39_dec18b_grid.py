"""TP218 reserve. Online cuts trained on earlier traffic; enumerate response and refusal."""

import numpy as np
from w39_dec18b_math import LOSS, STEPS, YES, questions
from w39_dec18b_world import rng


def expected(p, truth, belief, real):
    # The answer changes the proposal only. A refusal preserves the original action.
    baseline = (p @ LOSS).argmin(1)
    silent = (truth @ LOSS)[np.arange(len(p)), baseline]
    raw = []
    wrong = []
    over = []
    moved = []
    for j in range(4):
        true_yes = np.where(YES[j], real, 1 - real)
        assumed_yes = np.where(YES[j], belief, 1 - belief)
        items = np.zeros((4, len(p)))
        for a, b in [(assumed_yes, true_yes), (1 - assumed_yes, 1 - true_yes)]:
            step = ((p * a) @ LOSS).argmin(1)
            mass = truth * b
            items[0] += (mass @ LOSS)[np.arange(len(p)), step]
            items[1] += (mass * (STEPS[step, None] * STEPS[None, :] < 0)).sum(1)
            items[2] += (mass * (abs(STEPS[step, None]) > abs(STEPS[None, :]))).sum(1)
            items[3] += mass[:, 2] * (step != 2)
        raw.append(items[0])
        wrong.append(items[1])
        over.append(items[2])
        moved.append(items[3])
    return silent, np.array([raw, wrong, over, moved]).transpose(0, 2, 1)


def run(w, name, dest, check):
    caps = [0, 0.05, 0.1, 0.2, 0.4, 1.0]
    rows = []
    per = []
    for seed in range(8):
        p = rng(("grid", seed)).dirichlet([0.6, 1, 2, 1, 0.6], size=10000)
        dev = rng(("earlier", seed)).dirichlet([0.6, 1, 2, 1, 0.6], size=10000)
        for a in [0.5, 0.65, 0.75, 0.9, 1.0]:
            check()
            for label, belief in [("adapted", a), ("fixed", 0.9)]:
                ref = questions(dev, belief, belief)[1].max(1)
                _, gain, _, identity = questions(p, belief, a)
                q = gain.argmax(1)
                best = gain.max(1)
                for mode, true in [
                    ("stable", p),
                    ("reverse", p[:, ::-1]),
                    ("flat", 0.75 * p + 0.05),
                    (
                        "drift",
                        np.where((np.arange(len(p)) >= 5000)[:, None], p[:, ::-1], p),
                    ),
                ]:
                    silent, result = expected(p, true, belief, a)
                    if mode == "stable":
                        assert np.max(abs(result[0] - identity)) < 1e-10
                    refuse = np.where(silent > 1.5, 0.4, 0.1)
                    improved = (1 - refuse) * (silent - result[0, np.arange(len(p)), q])
                    for cap in caps:
                        threshold = np.quantile(ref, 1 - cap)
                        for cost in (0, 0.05, 0.2):
                            ix = np.flatnonzero(
                                (best >= threshold) & (best > cost + 1e-10)
                            )[: int(cap * len(p))]

                            def mean(v, ix=ix, n=10000):
                                return float(v[ix].sum() / n)

                            per.append(
                                [
                                    seed,
                                    label,
                                    a,
                                    mode,
                                    cap,
                                    cost,
                                    len(ix),
                                    mean(refuse),
                                    mean(improved - cost),
                                    *[
                                        mean((1 - refuse) * z[np.arange(len(p)), q])
                                        for z in result[1:]
                                    ],
                                ]
                            )
    for k in range(len(per) // 8):
        sample = [r for r in per if r[1:6] == per[k][1:6]]
        assert len(sample) == 8
        values = np.array([s[6:] for s in sample])
        rows.append(
            [
                *per[k][1:6],
                *np.mean(values, axis=0).tolist(),
                float(np.std(values[:, 2], ddof=1)),
            ]
        )
    panel = [r for r in rows if r[3] == 0.2 and r[4] == 0.05]
    return {
        "columns": [
            "policy",
            "actual",
            "shift",
            "cap",
            "cost",
            "mean questions",
            "refusals per case",
            "net saved",
            "wrong sign",
            "overshoot",
            "move from zero",
            "gain SD",
        ],
        "rows": panel,
        "allCells": rows,
        "streams": 8,
        "size": 10000,
        "condition": "High silent-risk cases decline with .40 probability and others with .10. Net refuses to the silent default. Error columns count answered contributions per assigned case.",
    }
