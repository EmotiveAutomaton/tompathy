"""TP233. Separate reappearance in the frozen panel from nonlinear reversion."""

import time

import numpy as np
import word_table_lane as lane
from w39_dec19c import OBSERVATION, artifact, digest
from w39_dec19c_context import PANEL, causal, ridge, rotate
from w39_dec19c_time import PREFIX, bootstrap, eligible


def opportunity(panel, window):
    u, d, m, _, v, b = panel
    period = np.searchsorted(b, m, side="right")
    # One shared administrative end per period. Do not condition on the writer returning.
    ends = np.full(3, -np.inf)
    np.maximum.at(ends, period, d)
    a = np.flatnonzero(v & (d.astype(float) + window <= ends[period]))
    nxt = np.minimum(a + 1, len(u) - 1)
    same = (u[a] == u[nxt]) & (period[a] == period[nxt])
    gap = d[nxt].astype(float) - d[a]
    # A tied later day is evidence of posting. No order or content is selected from it.
    return a, (same & (gap > 0) & (gap <= window)).astype(float)


def design(panel, name, window, history):
    u, _, m, y, v, bounds = panel
    period = np.searchsorted(bounds, m, side="right")
    earlier = y[v & (period == 0)]
    if name in (OBSERVATION[0], "TP233-balanced"):
        a, outcome = opportunity(panel, window)
        target = np.c_[outcome, outcome]
        base = history[a][:, [0, 1, 5, 6]]
        added = history[a, 2:5]
        detail = {"seen": int(outcome[period[a] == 2].sum())}
    else:
        assert name in (OBSERVATION[1], "TP233-endpoints")
        a, z, _, _ = eligible(panel, 1, window)
        ok = period[a] == period[z]
        a, z = a[ok], z[ok]
        lo, hi = np.quantile(earlier, [0.1, 0.9])
        assert lo < hi
        target = np.c_[y[z] > earlier.mean(), y[z]]
        base = history[a]
        added = np.maximum(0, np.c_[lo - y[a], y[a] - hi])
        detail = {"trainingLimits": [float(lo), float(hi)]}
        tails = [("low", y[a] < lo), ("high", y[a] > hi)]
        if name == "TP233-endpoints":
            lower, upper = earlier.min(), earlier.max()
            assert lower == lo == 1 and upper == hi == 5
            tails = [("low", y[a] == lower), ("high", y[a] == upper)]
            added = np.column_stack([a_tail for _, a_tail in tails]).astype(float)
            assert (added[period[a] == 0].sum(0) > 0).all()
        for key, tail in tails:
            pick = tail & (period[a] == 2)
            who = u[a[pick]]
            if len(np.unique(who)) >= 11:
                detail[key] = {
                    "count": int(pick.sum()),
                    "writers": len(np.unique(who)),
                    "change": bootstrap(
                        who, y[z[pick]] - y[a[pick]], 19233610 + window
                    ),
                }
    return u[a], period[a], target, base, added, detail


def balanced(x, y, tr, dev, te, u):
    def weights(t):
        counts = np.bincount(u[t])
        v = 1.0 / counts[u[t]]
        return v / v.sum()

    weight, val = weights(tr), weights(dev)
    mu, center = weight @ x[tr], weight @ y[tr, 0]
    sd = np.sqrt(weight @ ((x[tr] - mu) ** 2)).clip(0.0001)
    design_x = (x - mu) / sd
    a = design_x[tr]
    gram = a.T @ (a * weight[:, None])
    rhs = a.T @ (weight * (y[tr, 0] - center))
    predictions = []
    for reg in [0.001, 0.01, 0.1, 1.0]:
        beta = np.linalg.solve(gram + np.eye(gram.shape[0]) * reg, rhs)
        pred = center + design_x @ beta
        p = pred.clip(0.001, 0.999)
        predictions.append(
            np.c_[-np.log(np.where(y[:, 0], p, 1 - p)), (pred - y[:, 0]) ** 2]
        )
    selected = np.argmin([val @ z[dev] for z in predictions], axis=0)
    return np.column_stack(
        [predictions[i][te, j] for j, i in enumerate(selected)]
    ), selected.tolist()


def fixture():
    from w39_dec19c_time import distinct

    u = np.repeat([0, 1, 2], [7, 4, 2])
    d = np.array([0, 1, 1, 5, 8, 10, 16, 0, 5, 8, 16, 0, 15])
    m = np.searchsorted([8, 15], d, side="right")
    y = np.arange(len(u), dtype=float)
    panel = (u, d, m, y, distinct(u, d), [1, 2])
    a, seen = opportunity(panel, 1)
    assert a.tolist() == [0, 4, 7, 9, 11, 12] and seen.tolist() == [1, 0, 0, 0, 0, 0]
    # Ties count only as later presence. Neither a split boundary nor a missing writer
    # supplies the next reading. Training cutoffs must not depend on test values.
    hist = causal(panel)
    before = design(panel, OBSERVATION[1], 7, hist)
    assert before[1].tolist() == [1, 0]
    y[m == 2] += 1000
    after = design(panel, OBSERVATION[1], 7, causal(panel))
    assert before[-1] == after[-1] and np.array_equal(before[4], after[4])
    # With equal cluster sizes the weighted fit must reproduce ordinary ridge.
    who = np.repeat(np.arange(20), 15)
    clock = np.tile(np.arange(15), 20)
    x = np.c_[clock, who]
    target = np.column_stack([((who + clock) % 3 == 0).astype(float)] * 2)
    args = (x, target, clock < 5, (clock >= 5) & (clock < 10), clock >= 10, who)
    np.testing.assert_allclose(balanced(*args)[0], ridge(*args)[0], atol=1e-10)
    panel = (
        who,
        clock,
        clock // 5,
        1.0 + (clock * 2) % 5,
        np.ones(len(who), bool),
        [1, 2],
    )
    assert not design(panel, OBSERVATION[1], 7, causal(panel))[4].any()
    assert design(panel, "TP233-endpoints", 7, causal(panel))[4].sum() == 120
    return True


def one_clock(panel, name, window, history, dest, check, pin):
    u, period, target, x, added, detail = design(panel, name, window, history)
    tr, dev, te = [period == k for k in range(3)]
    assert min(tr.sum(), dev.sum(), te.sum()) > 0 and np.isfinite(x).all()
    fit = balanced if name == "TP233-balanced" else ridge
    base, scale = fit(x, target, tr, dev, te, u)
    seed = 19233800 + OBSERVATION.index(name) * 10000 + window * 500
    check()
    times, null = [], []

    def measure(i):
        extra, fixed = (added, 0) if i == -4 else rotate(added, u, period, seed + i)
        loss, reg = fit(np.c_[x, extra], target, tr, dev, te, u)
        paired = [
            bootstrap(u[te], base[:, k] - loss[:, k], seed + 333) for k in range(2)
        ]
        return {
            "paired": paired,
            "fixed": fixed,
            "loss": loss.mean(0).tolist(),
            "strength": reg,
        }

    for j in range(-4, 200):
        check()
        tic = time.monotonic()
        record = artifact(
            dest / f"{window}-{j}.json",
            digest([PANEL, pin, name, window, j]),
            lambda j=j: measure(j),
        )
        if j == -4:
            observed = record
        elif j < 0:
            times.append(time.monotonic() - tic)
        else:
            null.append(record)
        if j % 20 == 0 or j == 199:
            lane.write(
                dest / "progress.json",
                {"at": lane.now(), "days": window, "saved": len(null), "pilot": times},
            )
    detail.update(
        pilot=times, train=int(tr.sum()), dev=int(dev.sum()), fixed=null[0]["fixed"]
    )
    rows = []
    for k, metric in enumerate(
        [
            "log loss",
            "Brier" if name in (OBSERVATION[0], "TP233-balanced") else "squared error",
        ]
    ):
        control = np.array([n["paired"][k] for n in null])
        false = int(
            ((control[:, 0] >= (0.005 if k == 0 else 0)) & (control[:, 1] > 0)).sum()
        )
        rows.append(
            [
                window,
                metric,
                int(te.sum()),
                len(np.unique(u[te])),
                float(base[:, k].mean()),
                observed["loss"][k],
                *observed["paired"][k],
                false,
                scale[k],
                observed["strength"][k],
            ]
        )
    return rows, detail


def run(w, name, dest, check):
    assert name in OBSERVATION and fixture()
    path = w / "cards/TP233-opening/panel.npz"
    info = lane.read(path.with_name("result.json"))
    assert info["prefix"] == PREFIX and lane.pin(path) == info["panel"] == PANEL
    with np.load(path, allow_pickle=False) as z:
        panel = [z[k] for k in "udmyvb"]
    hist = causal(panel)
    rows, diagnostics = [], {}
    for days in [7, 3, 1]:
        check()
        part, diagnostics[str(days)] = one_clock(
            panel, name, days, hist, dest, check, lane.pin(__file__)
        )
        rows.extend(part)
    return {
        "columns": [
            "days",
            "metric",
            "test",
            "writers",
            "baseline",
            "added",
            "writer gain",
            "lo",
            "hi",
            "false passes",
            "base penalty index",
            "added penalty index",
        ],
        "rows": rows,
        "parent": PANEL,
        "penaltyGrid": [0.001, 0.01, 0.1, 1.0],
        "diagnostics": diagnostics,
    }
