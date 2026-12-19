"""Apply the frozen two-action optimizer to known rewards with disjoint test states."""

import numpy as np
import word_table_lane as lane
from scipy.special import expit
from w39_dec19c import artifact, digest
from w39_dec19c_checks import gibbs
from w39_dec19c_policy import ppo


def measure(r, tau, theta):
    p = expit(theta * r)
    kl = np.log(2) - np.logaddexp(0, theta * r) + theta * r * p
    value = r * p - tau * kl
    exact = tau * (np.logaddexp(0, r / tau) - np.log(2))
    assert np.min(exact - value) > -1e-10
    return [float(np.mean(v)) for v in (p, kl, value, exact - value)]


def fixture():
    r = np.linspace(-1, 1, 91)
    for t in (0.05, 0.1, 0.25):
        ref = gibbs([0.5, 0.5], np.c_[r, np.zeros(len(r))], t)[:, 0]
        np.testing.assert_allclose(expit(r / t), ref, atol=1e-11)
        assert abs(measure(r, t, 1 / t)[3]) < 1e-12 and measure(r, t, 0)[3] > 0.02


def run(w, name, dest, check):
    assert name == "TP228-parity"
    fixture()
    table = []
    # These states have known, action-dependent rewards and no observations from either panel.
    for label, scale in (("small", 0.1), ("wide", 1.0)):
        r = scale * np.random.default_rng(192288).uniform(-1, 1, 10000)
        for tau in (0.05, 0.1, 0.25):
            for seed in range(8):
                check()

                def trial(t=tau, i=seed, r=r):
                    return max(
                        [
                            ppo(
                                r,
                                np.arange(6000),
                                np.arange(6000, 8000),
                                t,
                                192280 + i,
                                lr,
                                clip,
                                check,
                            )
                            for lr in (0.0001, 0.001)
                            for clip in (0.1, 0.2)
                        ],
                        key=lambda z: z[0],
                    )

                top = artifact(
                    dest / f"{label}-{tau}-{seed}.json",
                    digest([label, tau, seed, lane.pin(__file__)]),
                    trial,
                )
                q = measure(r[8000:], tau, top[1])
                table.append([label, tau, seed, *top[1:], *q])
                lane.write(
                    dest / "progress.json",
                    {"saved": len(table), "total": 48, "at": lane.now()},
                )
    return {
        "columns": [
            "scale",
            "tau",
            "seed",
            "theta",
            "step",
            "rate",
            "clip",
            "mean p",
            "KL",
            "utility",
            "gap",
        ],
        "rows": table,
        "maxGap": max(x[-1] for x in table),
        "testStates": 2000,
        "note": "Same paired states at both scales. Withhold comparative PPO claims pending numerical parity.",
    }
