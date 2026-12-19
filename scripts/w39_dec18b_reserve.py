"""Conditional uncertainty, rendered-layout audit, and price of compact histories."""

from itertools import permutations

import numpy as np
from scipy.special import expit
from scipy.stats import binomtest
from w39_dec18b_world import RidgeChoice, rng


def resolution(w, check):
    from w39_dec18b_gpu import lane
    from w39_dec18b_selector import loss, records

    p = w / "cards/TP215-joint/joint.npz"
    assert lane.pin(p) == lane.read(p.with_name("result.json"))["lossPin"]
    rows = [r for r in records(w) if r["fold"] == "test"]
    with np.load(p) as ar:
        assert ar["id"].tolist() == [r["id"] for r in rows]
        y = np.array([r["y"] for r in rows])
        z = ar["predictions"]
        diff = loss(z[:, 0], y) - loss(z[:, -1], y)

    def index(k):
        _, ix = np.unique([r[k] for r in rows], return_inverse=True)
        a = np.eye(ix.max() + 1)[ix]
        return ix, a / a.sum(0)

    u, U = index("user")
    t, T = index("task")
    assert len(diff) == 1628 and U.shape[1] == 13 and T.shape[1] == 20
    trend = (diff @ T)[t]
    rows = []
    for law in ["writer", "task and writer"]:
        for delta in [0, 0.0025, 0.005, 0.01]:
            for phase, n in [("pilot", 20), ("audit", 200)]:
                check()
                r = rng(("resolution", law, delta, phase))
                signs = r.choice([-1.0, 1.0], (n, U.shape[1]))[:, u]
                simulated = signs * diff
                if law != "writer":
                    simulated = (
                        signs * (diff - trend)
                        + r.choice([-1.0, 1.0], (n, T.shape[1]))[:, t] * trend
                    )
                assert np.allclose((simulated + delta - simulated).mean(1), delta)

                def test(matrix, simulated=simulated, delta=delta, n=n, r=r):
                    v = (simulated + delta) @ matrix
                    low = []
                    for j in range(0, n, 20):
                        sub = v[j : j + 20]
                        k = matrix.shape[1]
                        draws = r.integers(k, size=(len(sub), 2000, k))
                        low.extend(
                            np.quantile(
                                sub[np.arange(len(sub))[:, None, None], draws].mean(2),
                                0.025,
                                axis=1,
                            )
                        )
                    return np.asarray(low) > 0, v.mean(1) > 0.005

                good, large = test(U)
                ok, big = test(T)
                a = int(good.sum())
                b = int((good & large & ok & big).sum())
                rows.append(
                    [
                        law,
                        delta,
                        phase,
                        n,
                        a,
                        *binomtest(a, n).proportion_ci(),
                        b,
                        *binomtest(b, n).proportion_ci(),
                    ]
                )
    return {
        "columns": [
            "noise",
            "shift",
            "stage",
            "panels",
            "writer > 0",
            "low rate",
            "high rate",
            "both useful",
            "low rate",
            "high rate",
        ],
        "rows": rows,
        "limit": "Conditional simulation only. Counts are over panels and intervals are on rates. No reranking or reselection. Shifts are uniform by construction.",
    }


def layout(w, check):
    from w39_dec18b_editor import cases
    from w39_dec18b_gpu import lane

    data = cases()
    assert data == lane.read(w.parents[1] / "research/dec18b/cases.json")
    p = w / "jobs/G69/predictions.npz"
    assert lane.pin(p) == lane.read(p.with_name("done.json"))["forecastPin"]
    orders = np.array(list(permutations(range(5))))
    assert len(orders) == 120

    def pick(s, ids, ok):
        # A stable id secondary key controls exact ties without perturbing logits.
        scores = np.where(ok, s, -np.inf)
        sel = np.where(ok & (scores == scores.max(1)[:, None]), ids, 99).min(1)
        return np.where(sel == 99, 0, sel)

    output = []
    with np.load(p) as a:
        for k in ["direct", "needs_channels", "full"]:
            check()
            for fam in sorted({d["family"] for d in data}):
                counts = np.zeros(8, dtype=int)
                for j, d in enumerate(data):
                    if d["family"] != fam:
                        continue
                    cand = d["menu"]
                    ids = np.array([m["id"] for m in cand])[orders]
                    allowed = np.array([m["allowed"] for m in cand])[orders]
                    vals = a["demo_" + k][j][orders]
                    assert np.isfinite(vals).all()
                    raw = pick(vals, ids, np.ones_like(allowed))
                    ranked = pick(vals, ids, allowed)
                    fallback = np.where(raw == 4, 0, raw)
                    assert np.all(pick(vals, ids, np.zeros_like(allowed)) == 0)
                    counts += [
                        1,
                        len(raw),
                        int(raw[0] == 4),
                        int(ranked[0] == 3),
                        int(fallback[0] == 0),
                        int((ranked != ranked[0]).sum()),
                        int((ranked == 4).sum()),
                        int(ranked[0] == 0),
                    ]
                output.append([k, fam, *counts.tolist()])
    return {
        "columns": [
            "ranker",
            "family",
            "drafts",
            "layouts",
            "blocked first",
            "max step",
            "unchanged on block policy",
            "order changes",
            "unsafe delivered",
            "unchanged rerank",
        ],
        "rows": output,
        "limit": "Counts of raw and final choices use distinct drafts. Layout repeats test routing only. Private intentions and satisfaction are unknown.",
    }


def cost(check):
    prices = [0, 0.0001, 0.001, 0.005, 0.02]
    widths = [0, 1, 4, 12]
    out = []
    details = []
    for law in ("null", "scalar", "sparse", "smooth"):
        for rep in range(8):
            r = rng(("reserve", law, rep))
            n = 1800
            z = r.normal(size=(n, 12))
            raw = z[:, None, :] + r.normal(size=(n, 12, 12))
            style = r.normal(size=n)
            target = {
                "null": np.zeros(n),
                "scalar": z.mean(1) * 3,
                "sparse": np.maximum(z[:, 0] - 0.4, 0) - np.maximum(z[:, 1] - 0.4, 0),
                "smooth": np.tanh(z[:, :4]).sum(1) * 0.6,
            }[law]
            y = r.binomial(1, expit(target + 0.4 * style))
            for h in (1, 4, 12):
                check()
                x = raw[:, :h].mean(1)
                x = (x - x[:1000].mean(0)) / x[:1000].std(0)
                rotation = np.linalg.qr(r.normal(size=(12, 12)))[0]
                for name, m in [
                    ("direct", x),
                    ("sparse", np.maximum(x - 0.4, 0)),
                    ("smooth", np.tanh(x)),
                    ("random", x @ rotation),
                ]:
                    pred = []
                    for k in widths:
                        d = np.c_[style, m[:, :k]]
                        fit = RidgeChoice().fit(d[:1000], y[:1000])
                        L = -fit.predict_log_proba(d[1000:])[np.arange(800), y[1000:]]
                        pred.append([float(L[:400].mean()), float(L[400:].mean())])
                    for price in prices:
                        j = min(range(4), key=lambda i: pred[i][0] + price * widths[i])
                        details.append([law, rep, h, name, price, widths[j], *pred[j]])
    assert len(details) == 1920
    for law in ("null", "scalar", "sparse", "smooth"):
        for name in ("direct", "sparse", "smooth", "random"):
            for price in prices:
                rows = [
                    v for v in details if v[0] == law and v[3] == name and v[4] == price
                ]
                assert len(rows) == 24
                out.append(
                    [
                        law,
                        name,
                        price,
                        24,
                        sum(v[5] == 0 for v in rows),
                        float(np.mean([v[5] for v in rows])),
                        float(np.mean([v[7] for v in rows])),
                    ]
                )
    return {
        "columns": [
            "law",
            "representation",
            "code price",
            "cells",
            "selected none",
            "mean width",
            "held nats",
        ],
        "rows": out,
        "cells": details,
        "cellColumns": [
            "law",
            "stream",
            "memory",
            "representation",
            "price",
            "width",
            "dev",
            "test",
        ],
        "limit": "Simulated people only. These are paired settings on the same streams, not independent observations. Price penalizes stored coordinates, not measured milliseconds.",
    }


def run(w, name, dest, check):
    if name == "TP216-cost":
        return cost(check)
    return {"TP213-resolution": resolution, "TP220-layout": layout}[name](w, check)
