"""TP86 rebuild using direct report weights, a separate logistic solver and ordinal ranks."""

import numpy as np


def estimate(values):
    """The source estimate is followed by whole-writer bootstrap replicates."""
    point = values[0]
    valid = values[1:][np.isfinite(values[1:])]
    result = {
        "value": float(point) if np.isfinite(point) else None,
        "validDraws": len(valid),
        "interval": np.percentile(valid, [2.5, 97.5]).tolist() if len(valid) else None,
    }
    if len(valid) > 1:
        se = float(np.std(valid, ddof=1))
        result.update(
            standardError=se,
            nearBar=min(abs(v) for v in result["interval"]) <= se,
            pAboveBar=(1 + int(np.count_nonzero(valid - point >= point)))
            / (1 + len(valid)),
        )
    return result


def fitted_weights(a, b):
    from scipy.optimize import minimize
    from scipy.special import expit

    penalty = np.r_[np.ones(a.shape[1] - 1), 0.0]

    def objective(theta):
        logits = a @ theta
        return np.sum(np.logaddexp(0, logits) - b * logits) + 0.5 * np.dot(
            penalty * theta, theta
        )

    def gradient(theta):
        return a.T @ (expit(a @ theta) - b) + penalty * theta

    def hessian(theta):
        p = expit(a @ theta)
        return a.T @ ((p * (1 - p))[:, None] * a) + np.diag(penalty)

    fit = minimize(
        objective,
        np.zeros(a.shape[1]),
        jac=gradient,
        hess=hessian,
        method="trust-exact",
        options={"gtol": 1e-8, "maxiter": 200},
    )
    if not fit.success and np.max(np.abs(gradient(fit.x))) > 1e-5:
        raise ValueError("Independent fold solver did not converge")
    return fit.x


def predict(matrix, target, fold):
    preds = np.full(len(target), np.nan)
    for index in range(5):
        train = fold != index
        mean = matrix[train].mean(axis=0)
        spread = np.sqrt(np.mean((matrix[train] - mean) ** 2, axis=0))
        spread[spread == 0] = 1
        design = np.column_stack(((matrix - mean) / spread, np.ones(len(target))))
        preds[~train] = design[~train] @ fitted_weights(
            design[train], target[train].astype(float)
        )
    return preds


def auc_plan(target, scores):
    negatives = np.flatnonzero(~target)
    ordered = negatives[np.argsort(scores[negatives], kind="stable")]
    pos = np.flatnonzero(target)
    lo = np.searchsorted(scores[ordered], scores[pos], side="left")
    hi = np.searchsorted(scores[ordered], scores[pos], side="right")
    return ordered, pos, lo, hi


def score_auc(plan, w):
    neg, pos, lo, hi = plan
    mass = np.column_stack([np.zeros(len(w)), w[:, neg].cumsum(axis=1)])
    win = (mass[:, lo] + mass[:, hi]) * 0.5
    denominator = mass[:, -1] * w[:, pos].sum(axis=1)
    return np.sum(w[:, pos] * win, axis=1) / np.where(
        denominator > 0, denominator, np.nan
    )


def calculate(d, panel, check, draw_count=2000):
    labels = np.unique(d["word"])
    y = d["word"] == ("surprised" if panel == "ed" else "surprise")
    focal = np.flatnonzero(labels == d["word"][np.flatnonzero(y)[0]])[0]
    score = d["score"]
    who = d["writer"]
    n = len(np.unique(who))
    all_weights = np.vstack(
        [
            np.ones(n),
            np.random.default_rng(23).multinomial(
                n, np.full(n, 1 / n), size=draw_count
            ),
        ]
    )
    seek = list(d["channel"]).index("SEEKING")
    kept = np.delete(np.arange(score.shape[1]), seek)
    by_word = [np.flatnonzero(d["word"] == name) for name in labels]
    two = d["length"] >= 2
    end = np.cumsum(d["length"])
    pos = np.full(len(y), np.nan)
    for report in np.flatnonzero(two):
        k = d["length"][report]
        sequence = np.asarray(d["seeking"][end[report] - k : end[report]], dtype=float)
        mass = sequence - np.min(sequence)
        pos[report] = (
            np.average(np.arange(k) / (k - 1), weights=mass) if mass.sum() > 0 else 0.5
        )
    strata = []
    for size in sorted(set(d["length"][two])):
        left = np.flatnonzero((d["length"] == size) & y)
        right = np.flatnonzero((d["length"] == size) & ~y)
        if len(left) and len(right):
            strata.append((left, right))
    auc_runs = {}
    for rating in ("reader", "human") if panel == "envent" else ("reader",):
        take = np.isfinite(d[rating])
        yt = y[take]
        fitted = predict(score[take], yt, d["fold"][take])
        auc_runs[rating] = (take, auc_plan(yt, d[rating][take]), auc_plan(yt, fitted))
    both = np.isfinite(d["reader"]) & np.isfinite(d["human"])
    outputs = []
    observed = None
    au = {k: [] for k in auc_runs}
    corr = []
    for begin in range(0, len(all_weights), 32):
        check()
        w = all_weights[begin : begin + 32, who]
        total = w.sum(1)
        global_mean = (w @ score) / total[:, None]
        sd = np.sqrt(np.maximum(0, w @ (score**2) / total[:, None] - global_mean**2))
        nrows = np.stack([w[:, group].sum(1) for group in by_word], axis=1)
        # All groups keep their release order; a missing comparison group has infinite distance.
        means = np.stack(
            [
                (w[:, g] @ score[g])
                / np.where(nrows[:, j, None] > 0, nrows[:, j, None], np.nan)
                for j, g in enumerate(by_word)
            ],
            axis=1,
        )
        scale = np.where(sd > 0, sd, np.nan)
        z = (means - global_mean[:, None, :]) / scale[:, None, :]
        dist = np.sqrt(
            np.sum((z[:, :, kept] - z[:, focal : focal + 1, kept]) ** 2, axis=2)
        )
        dist[:, focal] = np.inf
        dist[~np.isfinite(dist)] = np.inf
        nearest = np.argsort(dist, axis=1, kind="stable")[:, :3]
        if observed is None:
            observed = [
                {"word": str(labels[j]), "distance": float(dist[0, j])}
                for j in nearest[0]
                if np.isfinite(dist[0, j])
            ]
        lift = (
            means[:, focal] - (w[:, ~y] @ score[~y]) / w[:, ~y].sum(1)[:, None]
        ) / scale
        raw = []
        for i, choices in enumerate(nearest):
            groups = nrows[i, choices]
            av = means[i, choices, seek]
            raw.append(
                [
                    (means[i, focal, seek] - av[0]) / scale[i, seek]
                    if np.isfinite(dist[i, choices[0]])
                    else np.nan,
                    (means[i, focal, seek] - np.average(av, weights=groups))
                    / scale[i, seek]
                    if np.isfinite(dist[i, choices[-1]])
                    else np.nan,
                ]
            )
        delta = np.zeros(len(w))
        size = np.zeros(len(w))
        for l, r in strata:
            wl, wr = w[:, l], w[:, r]
            nl, nr = wl.sum(1), wr.sum(1)
            diff = wl @ pos[l] - np.where(
                nl == 0, 0, nl * (wr @ pos[r]) / np.where(nr > 0, nr, np.nan)
            )
            delta += diff
            size += nl
        outputs.append(
            np.column_stack((lift, raw, delta / np.where(size > 0, size, np.nan)))
        )
        for k, (take, ra, channels) in auc_runs.items():
            v = w[:, take]
            first = score_auc(ra, v)
            second = score_auc(channels, v)
            au[k].append(np.stack((first, second, first - second), axis=1))
        if both.any():
            v = w[:, both]
            num = v.sum(1)
            rank = []
            for field in ("reader", "human"):
                ratings = d[field][both].astype(int)
                hist = np.stack(
                    [v[:, ratings == k].sum(1) for k in range(1, 6)], axis=1
                )
                mid = hist.cumsum(1) - 0.5 * hist
                rank.append(mid[:, ratings - 1] - num[:, None] / 2)
            x, z = rank
            corr.extend(
                (v * x * z).sum(1) / np.sqrt((v * x * x).sum(1) * (v * z * z).sum(1))
            )
    out = np.vstack(outputs)
    a = {
        "profile": dict(
            zip(
                map(str, d["channel"]),
                [estimate(a) for a in out[:, : score.shape[1]].T],
                strict=True,
            )
        ),
        "nearestWords": observed,
        "nearest": estimate(out[:, -3]),
        "threeNearest": estimate(out[:, -2]),
        "seekingPosition": estimate(out[:, -1]),
        "matchedTimingTarget": sum(len(l) for l, _ in strata),
        "pairedRatings": int(both.sum()),
        "correlation": estimate(np.asarray(corr)) if corr else None,
        "auc": {},
    }
    for name, values in au.items():
        scores = np.concatenate(values)
        a["auc"][name] = {
            "reports": int(auc_runs[name][0].sum()),
            **{
                key: estimate(col)
                for key, col in zip(
                    ("suddenness", "ten", "difference"), scores.T, strict=True
                )
            },
        }
    a["nearestPositive"] = bool(min(a["nearest"]["interval"]) > 0) if observed else None
    a["laterPosition"] = bool(min(a["seekingPosition"]["interval"]) > 0)
    return a
