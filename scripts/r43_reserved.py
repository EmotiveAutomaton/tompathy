"""TP236. Preserve the TP208 definition and bootstrap whole index writers."""

import numpy as np
import word_table_lane as lane
from r43_lock import seed
from rapid_gpu import require_pin


def rng(label):
    return np.random.default_rng(seed("TP236:" + label))


def draw_stats(x, y, u, groups=None):
    if groups is None:
        groups = np.unique(u)
    p = x.shape[1]
    stats = np.zeros((len(groups), p, p + 1))
    np.add.at(
        stats,
        np.searchsorted(groups, u),
        x[:, :, None] * np.column_stack([x, y])[:, None, :],
    )
    return stats


def reg(mat):
    return np.linalg.solve(mat[..., :-1], mat[..., -1:])[..., 1, 0]


def boot(stats, random):
    n = len(stats)
    p = np.vstack(
        [np.bincount(x, minlength=n) for x in random.integers(n, size=(2000, n))]
    )
    return reg((p @ stats.reshape(n, -1)).reshape(2000, *stats.shape[1:]))


def summary(coef, draws):
    assert draws.shape == (2000,) and np.isfinite(draws).all()
    return {
        "coefficient": float(coef),
        "interval": np.quantile(draws, [0.025, 0.975]).tolist(),
        "tail": float((1 + np.sum(draws >= 0)) / 2001),
    }


def fit(rows, label):
    u, x, y = rows
    stats = draw_stats(x, y, u)
    coef = reg(stats.sum(axis=0))
    np.testing.assert_allclose(
        coef, np.linalg.lstsq(x, y, rcond=None)[0][1], atol=1e-10
    )
    return dict(
        summary(coef, boot(stats, rng(label))),
        triples=len(u),
        writers=len(stats),
        sd=float(y.std(ddof=1)),
    )


def fixture():
    g = rng("fixture")
    x = np.column_stack([np.ones(120), g.normal(size=(120, 3))])
    y = x @ np.array([1, -0.3, 0.5, 0.8])
    u = np.repeat(np.arange(40), 3)
    r = fit((u, x, y), "fixture")
    np.testing.assert_allclose(r["interval"], [-0.3, -0.3])
    assert r["tail"] == 1 / 2001
    return True


def calibrate(rows, check, dest, deep):
    u, x, y = rows
    levels = [0, 0.1, 0.2, 0.3, 0.5]
    out = []
    for h in levels:
        m = 200 if not h else 100 if deep else 20
        calls = []
        for j in range(m):
            if j % 5 == 0:
                check()
            key = f"{dest.stem}:{h}:{j}"
            shuffled = x.copy()
            shuffled[:, 1] = rng(key).permutation(x[:, 1])
            ystar = y - h * y.std(ddof=1) * shuffled[:, 1]
            r = fit((u, shuffled, ystar), key + "draw")
            calls.append(
                [r["tail"] <= 0.05 and r["coefficient"] < 0, r["interval"][0] > 0]
            )
            if j % 10 == 9:
                lane.write(
                    dest,
                    {
                        "level": h,
                        "sets": j + 1,
                        "completed": out,
                        "counts": np.sum(calls, axis=0).tolist(),
                    },
                )
        out.append([h, m, *np.sum(calls, axis=0).tolist()])
    hit = [a[2] / a[1] for a in out]
    rising = bool(np.all(np.diff(hit) >= 0) and hit[-1] > hit[0])
    return {
        "cells": out,
        "s_min": next((a[0] for a in out[1:] if a[2] >= 0.8 * a[1]), None),
        "rising": rising,
        "passed": rising and out[0][2] <= 20,
        "draws": 2000,
    }


def compute(root, name, check):
    assert fixture()
    result = root / "results"
    b = lane.read(result / "TP236-bind.json")["result"]
    require_pin(root / "talk.npz", b["talkPin"])
    require_pin(root / "tp236.npz", b["pin"])
    if not b["eligible"]:
        return {"word": "could not say", "tail": 1, "reason": "floor"}
    if name in ["TP236-test", "TP236-beside"]:
        cal = lane.read(result / "TP236-cal.json")["result"]
        if not cal["passed"]:
            return {"word": "could not say", "tail": 1, "reason": "calibration"}
    with np.load(root / "talk.npz") as z:
        u = z["u"]
        t = z["t"]
        y = z["ten"][:, 5]
    with np.load(root / "tp236.npz") as z:
        early = z["early"]
        new = z["new"]
        forward = z["forward"]
        reverse = z["reverse"]
    i, k = forward[:2]
    prev = np.unique(u[i[early[k] >= 4]])

    def make(ix=forward, kind="primary"):
        i, k, j, same = ix
        use = new[k] >= 4
        if kind == "other":
            use = new[k] < 4
        elif kind == "pooled":
            use |= early[k] >= 4
        elif kind == "fresh":
            use &= ~np.isin(u[i], prev)
        x = np.column_stack(
            [np.ones(len(i)), same, y[i], np.log(abs(t[j] - t[i]) / 3600)]
        )
        return u[i][use], x[use], y[j][use]

    rows = make()
    assert len(rows[0]) == 640 and rows[1][:, 1].sum() == 476
    if name in ["TP236-cal", "TP236-cal-deep"]:
        return calibrate(
            rows, check, root / (name + ".progress"), name.endswith("deep")
        )
    if name == "TP236-test":
        r = fit(rows, name)
        lo = r["interval"][0]
        word = (
            "met"
            if r["tail"] <= 0.05 / 3 and r["coefficient"] < 0
            else "against"
            if lo > 0
            else "missed"
        )
        return dict(r, word=word, alpha=0.05 / 3, boundSD=lo / r["sd"], draws=2000)
    assert name == "TP236-beside"
    main = lane.read(result / "TP236-test.json")["result"]
    other = make(kind="other")
    groups = np.union1d(rows[0], other[0])

    def pair(z):
        u, x, y = z
        return boot(draw_stats(x, y, u, groups), rng("paired"))

    res = {k: fit(make(kind=k), k) for k in ["other", "pooled", "fresh"]}
    res["reverse"] = fit(make(reverse), "reverse")
    res["difference"] = summary(
        main["coefficient"] - res["other"]["coefficient"], pair(rows) - pair(other)
    )
    return res
