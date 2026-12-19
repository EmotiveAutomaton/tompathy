"""Exploratory TP233 recency test, using only the already frozen dated panel."""

import time

import numpy as np
import word_table_lane as lane
from w39_dec19c import artifact, digest
from w39_dec19c_context import PANEL, causal, ridge, rotate
from w39_dec19c_time import PREFIX, bootstrap, eligible, features

HALVES = np.array([1.0, 3.0, 7.0, 30.0])
CLOCKS = [(1, 7), (2, 7), (3, 7), (1, 1), (1, 3), (2, 3), (3, 3)]


def memory(panel):
    u, days, _, y, valid, _ = panel
    result = np.zeros((len(u), len(HALVES)))
    last = None
    for i in np.flatnonzero(valid):
        if last is None or u[last] != u[i]:
            mass = np.zeros_like(HALVES)
            total = np.zeros_like(HALVES)
            cumulative = 0.0
            count = 0
        else:
            assert days[i] > days[last]
            discount = np.exp2(-(float(days[i]) - float(days[last])) / HALVES)
            mass *= discount
            total *= discount
            result[i] = (total - mass * (cumulative / count)) / (1.0 + mass)
        cumulative += y[i]
        count += 1
        mass += 1.0
        total += y[i]
        last = i
    return result


def fixture():
    u = np.repeat([0, 1], 6)
    day = np.tile([0, 1, 2, 2, 3, 4], 2)
    y = np.array([0, 2, 99, -75, 4, 10] * 2, float)
    panel = (u, day, day, y, day != 2, [1, 2])
    a = memory(panel)
    assert np.array_equal(a[:6], a[6:])
    assert not a[:4].any()
    assert np.isclose(a[4, 0], (0.25 - 0.125) / (1 + 0.25 + 0.125))
    y[2:6] += 800
    z = memory(panel)
    assert np.allclose(a[:5], z[:5]) and np.allclose(a[6:], z[6:])
    assert not np.allclose(a[5], z[5])
    return True


def run(w, name, dest, check):
    assert name == "TP233-memory" and fixture()
    path = w / "cards/TP233-opening/panel.npz"
    info = lane.read(path.with_name("result.json"))
    assert info["prefix"] == PREFIX and lane.pin(path) == info["panel"] == PANEL
    with np.load(path, allow_pickle=False) as z:
        panel = [z[key] for key in "udmyvb"]
    small = causal(panel)
    fading = memory(panel)
    assert np.isfinite(fading).all()
    cutoff = panel[3][(panel[2] < panel[-1][0]) & panel[4]].mean()
    table, timings = [], []
    pin = lane.pin(__file__)
    for step, (lag, days) in enumerate(CLOCKS):
        check()
        u, _, future, tr, dev, te, _, _ = features(panel, lag, days)
        origin, _, _, _ = eligible(panel, lag, days)
        y = np.c_[future > cutoff, future]
        x, block = small[origin], fading[origin]
        periods = np.select([tr, dev, te], [0, 1, 2], 3)
        ref, base_reg = ridge(x, y, tr, dev, te, u)
        test_u = u[te]
        starts, controls = [], []
        for j in range(-4, 200):
            check()
            tic = time.monotonic()

            def fit(
                i=j,
                block=block,
                x=x,
                y=y,
                tr=tr,
                dev=dev,
                te=te,
                u=u,
                periods=periods,
                ref=ref,
                test_u=test_u,
                step=step,
            ):
                extra, fixed = (
                    (block, 0)
                    if i == -4
                    else rotate(block, u, periods, 19233400 + step * 1000 + i)
                )
                loss, scale = ridge(np.c_[x, extra], y, tr, dev, te, u)
                paired = [
                    bootstrap(test_u, ref[:, k] - loss[:, k], 19233700 + step)
                    for k in range(2)
                ]
                return {
                    "paired": paired,
                    "strength": scale,
                    "fixed": fixed,
                    "loss": loss.mean(0).tolist(),
                }

            record = artifact(
                dest / f"{lag}-{days}-{j}.json", digest([PANEL, pin, lag, days, j]), fit
            )
            if j == -4:
                observed = record
            elif j < 0:
                starts.append(time.monotonic() - tic)
            else:
                controls.append(record)
            if j % 20 == 0 or j == 199:
                lane.write(
                    dest / "progress.json",
                    {
                        "at": lane.now(),
                        "clock": step + 1,
                        "total": len(CLOCKS),
                        "saved": len(controls),
                        "pilot": starts,
                    },
                )
        timings.append(starts)
        for k, outcome in enumerate(["above training mean", "level"]):
            null = np.array([r["paired"][k] for r in controls])
            passes = int(
                ((null[:, 0] >= (0.005 if k == 0 else 0)) & (null[:, 1] > 0)).sum()
            )
            table.append(
                [
                    lag,
                    days,
                    outcome,
                    int(te.sum()),
                    len(np.unique(test_u)),
                    float(ref[:, k].mean()),
                    observed["loss"][k],
                    *observed["paired"][k],
                    passes,
                    controls[0]["fixed"],
                    base_reg[k],
                    observed["strength"][k],
                ]
            )
    return {
        "columns": [
            "lag",
            "days",
            "target",
            "test",
            "writers",
            "history loss",
            "with decay",
            "writer gain",
            "lo",
            "hi",
            "false passes",
            "fixed singletons",
            "history penalty index",
            "memory penalty index",
        ],
        "rows": table,
        "parent": PANEL,
        "penaltyGrid": [0.001, 0.01, 0.1, 1.0],
        "halfLives": HALVES.tolist(),
        "pilots": timings,
    }
