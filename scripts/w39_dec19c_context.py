"""Exploratory TP233 lagged text check on the dated historical panel, Spark only."""

import time

import numpy as np
import word_table_lane as lane
from scipy.linalg import solve
from w39_dec19c import artifact, digest
from w39_dec19c_time import bootstrap, eligible, features
from w39_week42_r45_drift import Q5745, REG45

PANEL = "852d070b8590baab142d53b26569ccd326cd108fbbaa761ab0cff4e0807b5ed2"
CACHE = "week41/rotation-inputs/blog-tag-vectors/"
CALENDAR = "week42/rosters/blogs-852.jsonl.gz"


def refs():
    import re

    from w39_leg40_block import remote
    from w39_register import REMOTE

    names = remote(
        "from pathlib import Path\nimport hashlib,json\np=Path("
        + repr(REMOTE + "/jobs/Q57/done.json")
        + ")\nassert hashlib.sha256(p.read_bytes()).hexdigest()=="
        + repr(Q5745)
        + "\nprint(json.dumps(sorted(json.loads(p.read_bytes())['batches'])))"
    )
    assert len(names) == 4124 and all(re.fullmatch(r"[0-9]+\.npz", n) for n in names)
    return [
        "cards/TP233-opening/result.json",
        "cards/TP233-opening/panel.npz",
        CALENDAR,
        "copies/blog-order.jsonl.gz",
        "jobs/Q57/done.json",
        "jobs/Q57/opening-keys.json",
        *[CACHE + n for n in names],
    ]


def source(w, check):
    from w39_week41_calendar import CAP, lines
    from w39_week42_r44_drift import ROSTER

    p = w / "cards/TP233-opening/panel.npz"
    assert lane.pin(p) == PANEL == lane.read(p.with_name("result.json"))["panel"]
    with np.load(p, allow_pickle=False) as z:
        panel = [z[k] for k in "udmyvb"]
    assert (
        lane.pin(w / CALENDAR) == ROSTER
        and lane.pin(w / "copies/blog-order.jsonl.gz") == CAP
    )
    wanted = {r["id"] for r in lines(w / CALENDAR)}
    groups = [
        [k for k in r if k in wanted] for r in lines(w / "copies/blog-order.jsonl.gz")
    ]
    groups = [g for g in groups if g]
    assert np.array_equal(
        panel[0], np.repeat(np.arange(len(groups)), list(map(len, groups)))
    )
    job = w / "jobs/Q57"
    assert lane.pin(job / "done.json") == Q5745
    info = lane.read(job / "done.json")
    assert lane.pin(job / "opening-keys.json") == info["orderPin"]
    keys = dict(lane.read(job / "opening-keys.json"))
    points = np.empty((124171, 384), np.float32)
    ids = {}
    for i, (file, pin) in enumerate(sorted(info["batches"].items())):
        if i % 64 == 0:
            check()
        with np.load(w / CACHE / file, allow_pickle=False) as z:
            assert str(z["source"]) == pin and str(z["registration"]) == REG45
            current = z["id"].tolist()
            start = len(ids)
            assert len(set(current)) == len(current) and not any(
                k in ids for k in current
            )
            points[start : start + len(current)] = z["x"]
            ids.update({k: start + j for j, k in enumerate(current)})
    assert len(ids) == len(points) and np.isfinite(points).all()
    return panel, points[np.array([ids[keys[k]] for g in groups for k in g])]


def causal(panel):
    u, d, m, y, v, _ = panel
    prev = np.zeros((len(u), 4))
    # No same-day event ever contributes to a legal history. Never use a future gap.
    for who in np.unique(u):
        ix = np.flatnonzero((u == who) & v)
        if not len(ix):
            continue
        gaps = np.diff(d[ix])
        assert (gaps > 0).all()
        prior = np.r_[0, np.cumsum(y[ix][:-1])]
        n = np.arange(len(ix))
        prev[ix] = np.c_[
            np.log1p(n),
            np.r_[0, np.log1p(gaps)],
            prior / np.maximum(1, n),
            np.r_[0, y[ix[:-1]]],
        ]
    return np.c_[prev, y, np.sin(m * np.pi / 6), np.cos(m * np.pi / 6)]


def ridge(x, y, tr, dev, te, u):
    # Use a common scale inside each standardized training column. Tune outcomes independently.
    a = x[tr].astype(float)
    mu = a.mean(0)
    sd = a.std(0).clip(0.0001)
    a = (a - mu) / sd
    b = (x[dev] - mu) / sd
    c = (x[te] - mu) / sd
    origin = y[tr].mean(0)
    rhs = a.T @ (y[tr] - origin)
    gram = a.T @ a

    def losses(pred, truth):
        p = pred[:, 0].clip(0.001, 0.999)
        return np.c_[
            -np.log(np.where(truth[:, 0], p, 1 - p)), (pred[:, 1] - truth[:, 1]) ** 2
        ]

    ranks = []
    trials = []
    group = u[dev]
    weights = 1.0 / np.bincount(group)[group]
    for prior in [0.001, 0.01, 0.1, 1.0]:
        beta = solve(gram + np.eye(gram.shape[0]) * len(a) * prior, rhs, assume_a="pos")
        ranks.append(weights @ losses(b @ beta + origin, y[dev]))
        trials.append(beta)
    win = np.argmin(ranks, axis=0)
    picked = np.column_stack([trials[i][:, j] for j, i in enumerate(win)])
    return losses(c @ picked + origin, y[te]), win.tolist()


def rotate(arr, who, period, seed):
    # Controls are falsification checks. The forecast is never fitted on later-month features.
    rng = np.random.default_rng(seed)
    order = np.arange(len(arr))
    group = who * 8 + period
    cuts = np.flatnonzero(np.r_[True, np.diff(group) != 0, True])
    width = np.diff(cuts)
    by = rng.integers(1, np.maximum(2, width))
    start = np.repeat(cuts[:-1], width)
    take = start + (order - start + np.repeat(by, width)) % np.repeat(width, width)
    assert np.array_equal(group, group[take]) and len(np.unique(take)) == len(order)
    return arr[take], int((order == take).sum())


def fixture():
    u = np.repeat(np.arange(16), 25)
    d = np.tile(np.arange(25), 16)
    x = np.column_stack([u, d])
    period = d // 10
    z, same = rotate(x, u, period, 66)
    assert (
        not same
        and np.array_equal(u, z[:, 0])
        and np.array_equal(period, z[:, 1] // 10)
    )
    y = np.c_[(u > 8).astype(float), u]
    e, _ = ridge(x, y, period == 0, period == 1, period == 2, u)
    assert np.isfinite(e).all() and e[:, 1].mean() < 0.1
    return True


def run(w, name, dest, check):
    import resource

    assert name == "TP233-context" and fixture()
    panel, embedding = source(w, check)
    small = causal(panel)
    means = panel[3][(panel[2] < panel[-1][0]) & panel[4]].mean()
    table = []
    timings = []
    clocks = [(1, 7), (2, 7), (3, 7), (1, 1), (1, 3), (2, 3), (3, 3)]
    for step, (lag, window) in enumerate(clocks):
        check()
        u, _, v, tr, dev, te, _, _ = features(panel, lag, window)
        a, _, _, _ = eligible(panel, lag, window)
        y = np.c_[v > means, v]
        x = small[a]
        z = embedding[a]
        periods = np.select([tr, dev, te], [0, 1, 2], 3)
        ref, base_scale = ridge(x, y, tr, dev, te, u)
        test_u = u[te]
        starts = []
        controls = []
        for j in range(-4, 200):
            check()
            tic = time.monotonic()

            def fit(
                i=j,
                x=x,
                y=y,
                z=z,
                u=u,
                tr=tr,
                dev=dev,
                te=te,
                ref=ref,
                periods=periods,
                test_u=test_u,
                step=step,
            ):
                block, fixed = (z, 0) if i == -4 else rotate(z, u, periods, 1923380 + i)
                candidate, reg = ridge(np.column_stack([x, block]), y, tr, dev, te, u)
                pairs = [
                    bootstrap(test_u, ref[:, k] - candidate[:, k], 1923340 + step)
                    for k in range(2)
                ]
                return {
                    "paired": pairs,
                    "strength": reg,
                    "static": fixed,
                    "loss": candidate.mean(0).tolist(),
                }

            rec = artifact(
                dest / f"{lag}-{window}-{j}.json",
                digest([PANEL, Q5745, lane.pin(__file__), lag, window, j]),
                fit,
            )
            if j == -4:
                observed = rec
            elif j < 0:
                starts.append(time.monotonic() - tic)
            else:
                controls.append(rec)
            if j % 5 == 0 or j == 199:
                lane.write(
                    dest / "progress.json",
                    {
                        "clock": step + 1,
                        "total": 7,
                        "saved": len(controls),
                        "pilot": starts,
                        "at": lane.now(),
                        "peakKiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    },
                )
        timings.append(starts)
        for k, label in enumerate(["above training mean", "level"]):
            margin = 0.005 if k == 0 else 0.0
            shuffled = np.array([c["paired"][k] for c in controls])
            passes = int(np.sum((shuffled[:, 0] >= margin) & (shuffled[:, 1] > 0)))
            table.append(
                [
                    lag,
                    window,
                    label,
                    int(te.sum()),
                    len(np.unique(test_u)),
                    float(ref[:, k].mean()),
                    observed["loss"][k],
                    *observed["paired"][k],
                    passes,
                    int(controls[0]["static"]),
                    base_scale[k],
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
            "plus text loss",
            "writer gain",
            "lo",
            "hi",
            "false passes",
            "fixed singletons",
            "history penalty index",
            "text penalty index",
        ],
        "rows": table,
        "parent": PANEL,
        "penaltyGrid": [0.001, 0.01, 0.1, 1.0],
        "pilots": timings,
    }
