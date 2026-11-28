"""TP86 first calculation: writer sufficient statistics and grouped tied-score concordance."""

import numpy as np
from rapid_blend import estimate
from rapid_word_contrasts import draws, ratios
from sklearn.linear_model import LogisticRegression


def by_group(values, group, n):
    out = np.zeros((n, values.shape[1]))
    np.add.at(out, group, values)
    return out


def concordance(y, x, index, w):
    order = np.argsort(x, kind="stable")
    group = np.r_[0, 1 + np.flatnonzero(np.diff(x[order]) != 0)]
    v = w[:, index[order]]
    a = np.add.reduceat(v * y[order], group, axis=1)
    b = np.add.reduceat(v * (~y[order]), group, axis=1)
    return ratios((a * (b.cumsum(1) - b / 2)).sum(1), a.sum(1) * b.sum(1))


def fixed_scores(x, y, folds):
    score = np.zeros(len(y))
    for fold in range(5):
        tr = folds != fold
        mean, sd = x[tr].mean(0), x[tr].std(0)
        sd[sd == 0] = 1
        clf = LogisticRegression(C=1.0, tol=1e-11, max_iter=1000)
        clf.fit((x[tr] - mean) / sd, y[tr])
        if max(clf.n_iter_) >= clf.max_iter:
            raise ValueError("Fold did not converge")
        score[~tr] = clf.decision_function((x[~tr] - mean) / sd)
    return score


def rankcorr(ordinal, weight):
    t = (weight @ ordinal).reshape(-1, 5, 5)
    a, b = t.sum(2), t.sum(1)
    x = a.cumsum(1) - a / 2 - a.sum(1)[:, None] / 2
    y = b.cumsum(1) - b / 2 - b.sum(1)[:, None] / 2
    cov = (t * x[:, :, None] * y[:, None, :]).sum((1, 2))
    return ratios(cov, np.sqrt((a * x * x).sum(1) * (b * y * y).sum(1)))


def build(d, panel, check, draw_count=2000, saved_ratings=None):
    x, words, owner = d["score"], d["word"], d["writer"]
    labels, code = np.unique(words, return_inverse=True)
    target = "surprised" if panel == "ed" else "surprise"
    focal = labels.tolist().index(target)
    y = code == focal
    count, dims = owner.max() + 1, x.shape[1]
    seek = d["channel"].tolist().index("SEEKING")
    other_dims = np.arange(dims) != seek
    weights = draws(count)[: draw_count + 1]
    sums = by_group(
        np.column_stack((np.ones(len(x)), x)),
        owner * len(labels) + code,
        count * len(labels),
    ).reshape(count, -1)
    squares = by_group(x * x, owner, count)
    lengths = d["length"]
    centers = np.full(len(x), np.nan)
    start = 0
    for i, k in enumerate(lengths):
        if k >= 2:
            v = d["seeking"][start : start + k].astype(float)
            v -= v.min()
            centers[i] = v @ np.linspace(0, 1, k) / v.sum() if v.sum() else 0.5
        start += k
    strata = []
    for k in np.unique(lengths[lengths >= 2]):
        case = (lengths == k) & y
        ctrl = (lengths == k) & ~y
        if case.any() and ctrl.any():
            strata.append(
                by_group(
                    np.column_stack(
                        (
                            case,
                            ctrl,
                            np.where(case, centers, 0),
                            np.where(ctrl, centers, 0),
                        )
                    ),
                    owner,
                    count,
                )
            )
    predictions = {}
    rating_arms = ("reader", "human") if panel == "envent" else ("reader",)
    for name in rating_arms if saved_ratings is None else ():
        take = np.isfinite(d[name])
        predictions[name] = (take, fixed_scores(x[take], y[take], d["fold"][take]))
    both = np.isfinite(d["reader"]) & np.isfinite(d["human"])
    if both.any() and saved_ratings is None:
        cell = (
            (d["reader"][both].astype(int) - 1) * 5 + d["human"][both].astype(int) - 1
        )
        frequencies = np.zeros((count, 25))
        np.add.at(frequencies, (owner[both], cell), 1)
    chunks = []
    nearest_names = None
    auc = {k: [] for k in predictions}
    cor = []
    for w in np.array_split(weights, max(1, (len(weights) + 31) // 32)):
        check()
        s = (w @ sums).reshape(-1, len(labels), dims + 1)
        n = s[:, :, 0]
        g = s[:, :, 1:]
        total = n.sum(1)
        pooled = g.sum(1)
        sd = np.sqrt(
            np.maximum(
                0, (w @ squares) / total[:, None] - (pooled / total[:, None]) ** 2
            )
        )
        mu = ratios(g, n[:, :, None])
        t = mu[:, focal]
        othermean = ratios(pooled - g[:, focal], (total - n[:, focal])[:, None])
        lift = ratios(t - othermean, sd)
        scaled = ratios(mu - t[:, None, :], sd[:, None, :])
        dist = np.linalg.norm(scaled[:, :, other_dims], axis=2)
        dist[:, focal] = np.inf
        dist[~np.isfinite(dist)] = np.inf
        near = np.argsort(dist, axis=1, kind="stable")[:, :3]
        if nearest_names is None:
            nearest_names = [
                {"word": str(labels[i]), "distance": float(dist[0, i])}
                for i in near[0]
                if np.isfinite(dist[0, i])
            ]
        row = np.arange(len(w))
        totals = g[row[:, None], near, seek].sum(1)
        sizes = n[row[:, None], near].sum(1)
        single = ratios(t[:, seek] - mu[row, near[:, 0], seek], sd[:, seek])
        three = ratios(t[:, seek] - ratios(totals, sizes), sd[:, seek])
        single[~np.isfinite(dist[row, near[:, 0]])] = np.nan
        three[~np.isfinite(dist[row, near[:, -1]])] = np.nan
        shift = np.zeros(len(w))
        counts = np.zeros(len(w))
        for block in strata:
            pos, neg, left, right = (w @ block).T
            shift += left - np.where(pos == 0, 0, pos * ratios(right, neg))
            counts += pos
        chunks.append(np.column_stack((lift, single, three, ratios(shift, counts))))
        for name, (take, fitted) in predictions.items():
            a = concordance(y[take], d[name][take], owner[take], w)
            b = concordance(y[take], fitted, owner[take], w)
            auc[name].append(np.column_stack((a, b, a - b)))
        if both.any() and saved_ratings is None:
            cor.extend(rankcorr(frequencies, w))
    z = np.vstack(chunks)
    out = {
        "profile": {str(k): estimate(z[:, j]) for j, k in enumerate(d["channel"])},
        "nearestWords": nearest_names,
        "nearest": estimate(z[:, -3]),
        "threeNearest": estimate(z[:, -2]),
        "seekingPosition": estimate(z[:, -1]),
        "auc": {},
        "matchedTimingTarget": int(sum(block[:, 0].sum() for block in strata)),
        "correlation": estimate(np.asarray(cor)) if cor else None,
        "pairedRatings": int(both.sum()),
    }
    for k, parts in auc.items():
        a = np.vstack(parts)
        out["auc"][k] = {
            "reports": int(predictions[k][0].sum()),
            **{
                key: estimate(a[:, j])
                for j, key in enumerate(("suddenness", "ten", "difference"))
            },
        }
    if saved_ratings is not None:
        out.update(saved_ratings)
    out["nearestPositive"] = (
        out["nearest"]["interval"][0] > 0 if nearest_names else None
    )
    out["laterPosition"] = out["seekingPosition"]["interval"][0] > 0
    return out
