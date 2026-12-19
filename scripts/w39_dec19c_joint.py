"""Observed choice and survival. Censored selected outcomes remain unknown."""

import numpy as np
import word_table_lane as lane
from scipy.optimize import minimize
from scipy.special import expit
from w39_dec18b_selector import contrast, features, records
from w39_dec19c import artifact, digest
from w39_dec19c_editor import PIN


def logistic(x, y, fit):
    a = x[fit]
    b = y[fit]

    def objective(c):
        z = a @ c
        return (np.logaddexp(0, z) - b * z).sum() + 5 * c @ c, a.T @ (
            expit(z) - b
        ) + 10 * c

    r = minimize(
        objective,
        np.zeros(x.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1.0e-10, "maxiter": 350},
    )
    if not r.success:
        raise ValueError(r.message)
    return expit(x @ r.x)


def endpoint(y, ret):
    return np.where(y[:, None] != np.arange(1, 6)[None, :], 0.0, ret[:, None])


def binary_loss(y, p):
    q = p.clip(1.0e-9, 1 - 1.0e-9)
    return -y * np.log(q) - (1 - y) * np.log1p(-q)


def run(w, name, dest, check):
    from w39_dec18b_rank import feature_table, representation
    from w39_dec18b_trace import masks

    assert name == "TP229-rework"
    r = records(w)
    f = w / "cards/TP229-click/oof.npz"
    assert lane.pin(f) == PIN == lane.read(f.with_name("result.json"))["forecastPin"]
    with np.load(f, allow_pickle=False) as z:
        assert z["row"].tolist() == [a["id"] for a in r]
        probs = z["prob"][:, 1:3, 1:]
        g = z["folds"]
    _, _, _, people, tasks = masks(r)
    y = np.array([a["y"] for a in r])
    ret = np.array([a["retention"].get("50", np.nan) for a in r])
    observed = np.isfinite(ret) & (y > 0)
    target = endpoint(y, ret)
    known = np.isfinite(target)
    assert (
        observed.sum() == 5565
        and (~known).sum() == 134
        and (target >= 0.8).sum() == 5257
    )
    extra = representation(feature_table(w, check), r)[:, :, 3:]
    base = features(r)[1].reshape(len(r), 5, -1)
    estimates = np.full((len(r), 2, 2, 5), np.nan)
    for i in range(5):
        for j in range(5):
            check()
            train = (g[:, 0] != i) & (g[:, 1] != j)
            test = (g[:, 0] == i) & (g[:, 1] == j)
            assert not set(people[test]) & set(people[train]) and not set(
                tasks[test]
            ) & set(tasks[train])
            fit = train & observed

            def fit_once(fit=fit, train=train, test=test):
                v = (
                    0.03
                    * (extra - extra[train].mean((0, 1)))
                    / extra[train].std((0, 1)).clip(0.01)
                )
                output = []
                for design in [base, np.concatenate([base, v], 2)]:
                    selected = design[np.arange(len(y)), (y - 1).clip(0)]
                    x = np.vstack(
                        [selected, design[test].reshape(-1, design.shape[-1])]
                    )
                    m = np.r_[fit, np.zeros(test.sum() * 5, bool)]
                    output.append(
                        [
                            logistic(x, np.r_[resp, np.zeros(test.sum() * 5)], m)[
                                len(y) :
                            ]
                            .reshape(-1, 5)
                            .tolist()
                            for resp in [(ret >= 0.8).astype(float), ret]
                        ]
                    )
                return np.array(output).transpose(2, 0, 1, 3).tolist()

            if test.any():
                estimates[test] = artifact(
                    dest / f"fold-{i}-{j}.json", digest([PIN, i, j, "50-op"]), fit_once
                )
    assert np.isfinite(estimates).all()
    rows = []
    for k in range(2):
        truth = np.where(known, target >= 0.8, np.nan) if k == 0 else target
        p = estimates[:, :, k, :] * probs
        L = binary_loss(truth[:, None, :], p)
        per = np.nanmean(L, axis=2)
        comp = contrast(per[:, 0], per[:, 1], people, tasks, "joint50" + str(k))
        delta = binary_loss(np.zeros_like(p), p)
        other = binary_loss(np.ones_like(p), p)
        gains = [a[:, 0] - a[:, 1] for a in [delta, other]]
        D = L[:, 0] - L[:, 1]
        bounds = [
            float(np.where(known, D, m).mean())
            for m in [np.minimum(*gains), np.maximum(*gains)]
        ]
        chosen = np.take_along_axis(
            estimates[observed, :, k], (y[observed] - 1)[:, None, None], axis=2
        )[:, :, 0]
        actual = (ret[observed] >= 0.8).astype(float) if k == 0 else ret[observed]
        conditional = binary_loss(actual[:, None], chosen).mean(0)
        rows.append(
            [
                "binary" if k == 0 else "fraction",
                *per.mean(0).tolist(),
                comp["gain"],
                *comp["interval"],
                comp["taskGain"],
                *comp["taskInterval"],
                *bounds,
                *conditional.tolist(),
            ]
        )
    out = dest / "retention.npz"
    np.savez(out, p=estimates, known=known)
    return {
        "columns": [
            "endpoint",
            "ordinary",
            "added",
            "writer gain",
            "lo",
            "hi",
            "prompt gain",
            "lo",
            "hi",
            "bound lo",
            "bound hi",
            "chosen ordinary",
            "chosen added",
        ],
        "rows": rows,
        "forecastPin": lane.pin(out),
        "options": int(known.sum()),
        "unknown": int((~known).sum()),
        "observed": int(observed.sum()),
    }
