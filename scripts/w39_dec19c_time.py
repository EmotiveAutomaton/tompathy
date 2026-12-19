"""TP233. Dates from the original calendar, pleasantness from a verified fixed prefix."""

import time

import numpy as np
import word_table_lane as lane

PREFIX = "311fa726a12442a54dfcc2ef9db1c819c260317a10254fd8df11044c39375e79"
PATHS = [
    "week41/inputs/relative-opening-days.npz",
    "../week-20261122/Q24-roster-a.jsonl.gz",
    "week42/rosters/blogs-852.jsonl.gz",
    "copies/blog-order.jsonl.gz",
    "jobs/Q85/hs/B-features/protocol.json",
    "jobs/Q85/hs/B-features/carry.json",
    "jobs/Q85/hs/input-binding.json",
    "jobs/Q85/B-features/protocol.json",
    "leg40/inputs/TP105b-workstation-date-parity.lsb",
]
SERIES = ["TP233-opening", "TP233-chronology", "TP233-change", "TP233-donor"]


def distinct(u, d):
    same = (u[1:] == u[:-1]) & (d[1:] == d[:-1])
    return ~(np.r_[same, False] | np.r_[False, same])


def opening(w, dest, check):
    from w39_week41_calendar import check_order, lines, load, roster
    from w39_week42_r44_drift import prefix

    days, months = load(w)
    allkeys = roster(w)
    check_order(w, allkeys, days)
    check()
    calendar = dict(
        zip(
            (k for g in allkeys for k in g), zip(days, months, strict=True), strict=True
        )
    )
    wanted, scores, key = prefix(w, check)
    # Only the 138,967 lines whose digest was fixed by TP193 are consumed.
    assert key == PREFIX and len(wanted) == len(scores) == 138829
    groups = [[k for k in a if k in wanted] for a in lines(w / PATHS[3])]
    groups = [g for g in groups if g]
    people = np.repeat(np.arange(len(groups)), list(map(len, groups)))
    keys = [k for g in groups for k in g]
    assert len(groups) == 852 and len(keys) == len(set(keys)) == len(wanted)
    d, m = np.asarray([calendar[k] for k in keys]).T
    assert np.all((np.diff(people) > 0) | (np.diff(d) >= 0))
    valid = distinct(people, d)
    y = np.array([scores[k] for k in keys], float)
    bounds = np.quantile(m, [0.6, 0.8], method="higher").astype(int)
    assert m.min() < bounds[0] < bounds[1] <= m.max() and np.isfinite(y).all()
    path = dest / "panel.npz"
    np.savez(path, u=people, d=d, m=m, y=y, v=valid, b=bounds)
    return {
        "columns": [
            "writers",
            "openings",
            "tied-day openings",
            "development month",
            "test month",
        ],
        "rows": [[len(groups), len(y), int((~valid).sum()), *bounds.tolist()]],
        "panel": lane.pin(path),
        "prefix": key,
    }


def eligible(panel, lag, window):
    u, d, _m, _y, v, _b = panel
    ix = np.arange(len(u) - lag)
    keep = u[ix] == u[ix + lag]
    for j in range(lag + 1):
        keep &= v[ix + j]
    source = ix[keep]
    end = source + lag
    different = (d[end] - d[source]) > 0
    assert different.all()
    chosen = (d[end] - d[source]) <= window
    return source[chosen], end[chosen], len(source), int((~chosen).sum())


def features(panel, lag, window):
    u, d, m, y, _v, b = panel
    a, z, n, late = eligible(panel, lag, window)
    tr = m[z] < b[0]
    dev = (m[a] >= b[0]) & (m[z] < b[1])
    test = m[a] >= b[1]
    assert not np.any((tr & dev) | (dev & test) | (tr & test))
    assert (
        np.all(d[a] < d[z])
        and np.max(d[z[tr]]) < np.min(d[a[dev]])
        and np.max(d[z[dev]]) < np.min(d[a[test]])
    )
    return u[a], y[a], y[z], tr, dev, test, n, late


def bootstrap(u, delta, seed):
    _, ic = np.unique(u, return_inverse=True)
    p = np.bincount(ic, weights=delta) / np.bincount(ic)
    if len(p) < 11:
        raise ValueError("Insufficient writers")
    rng = np.random.default_rng(seed)
    draws = np.concatenate(
        [p[rng.integers(len(p), size=(100, len(p)))].mean(1) for _ in range(20)]
    )
    return [float(p.mean()), *np.quantile(draws, [0.025, 0.975]).tolist()]


def estimate(panel, lag, window, seed=None):
    u, x, y, tr, dev, te, _, _ = features(panel, lag, window)
    threshold = panel[3][(panel[2] < panel[-1][0]) & panel[4]].mean()
    state = (x > threshold).astype(int)
    yy = (y > threshold).astype(float)
    size = int(panel[0].max()) + 1
    count = np.bincount(u[tr], minlength=size)
    weights = np.bincount(u[tr], weights=yy[tr], minlength=size)
    rate = (weights + 3 * yy[tr].mean()) / (count + 3)
    donor = np.arange(size)
    # Conditional donor control. Keep baselines fixed. Permute only the source of the transition residual.
    if seed is not None:
        rng = np.random.default_rng(seed)
        group = np.lexsort((rate, np.floor(np.log2(1 + count))))
        for bin_ids in np.array_split(group, max(1, size // 20)):
            ids = rng.permutation(bin_ids)
            donor[ids] = np.roll(ids, 1)
        assert (donor != np.arange(size)).all()
    answers = []
    for endpoint in ["above training mean", "level"]:
        label = yy if endpoint.startswith("above") else y
        avg = label[tr].mean()
        static = (np.bincount(u[tr], weights=label[tr], minlength=size) + 8 * avg) / (
            count + 8
        )
        pop = (np.bincount(state[tr], weights=label[tr], minlength=2) + 8 * avg) / (
            np.bincount(state[tr], minlength=2) + 8
        )
        cells = u * 2 + state
        totals = np.bincount(cells[tr], weights=label[tr], minlength=2 * size).reshape(
            -1, 2
        )
        nn = np.bincount(cells[tr], minlength=2 * size).reshape(-1, 2)
        fixed = static[u] + pop[state] - avg
        simple = [
            ("persistence", 0.05 + 0.9 * state if label is yy else x),
            ("author", static[u]),
            ("population", pop[state]),
            ("additive", fixed),
        ]

        def error(q, mask, label=label, binary=label is yy):
            truth = label[mask]
            z = q[mask]
            if binary:
                return -np.log(np.where(truth > 0, z, 1 - z).clip(0.001, 0.999))
            return (truth - z) ** 2

        def choose(options, error=error):
            # Select on equally weighted development writers. Never tune on future test months.
            ids = u[dev]
            n = np.bincount(ids)

            def score(pair):
                v = np.bincount(ids, weights=error(pair[1], dev))
                return np.mean(v[n > 0] / n[n > 0])

            return min(options, key=score)

        methods = []
        for shrink in [2, 8, 32, 128]:
            offset = static[:, None] + pop - avg
            delta = (totals - nn * offset) / (nn + shrink)
            methods.append((shrink, fixed + delta[donor[u], state]))
        rival, a = choose(simple)
        weight, q = choose(methods)
        loss = error(a, te)
        proposed = error(q, te)
        gap = bootstrap(u[te], loss - proposed, 192330 + lag * 10 + window)
        answers.append(
            [
                endpoint,
                lag,
                window,
                int(te.sum()),
                len(set(u[te])),
                rival,
                weight,
                float(loss.mean()),
                float(proposed.mean()),
                *gap,
            ]
        )
    return answers


def fixture():
    u = np.repeat(np.arange(40), 30)
    d = np.tile(np.arange(30), 40)
    v = distinct(u, d)
    assert v.all() and distinct(
        np.array([0, 0, 0, 1]), np.array([1, 1, 2, 2])
    ).tolist() == [False, False, True, True]
    y = ((d % 2) ^ (u % 2)).astype(float)
    p = [u, d, d, y, v, np.array([15, 22])]
    f = features(p, 3, 3)
    assert f[-2] == 1080 and not f[-1] and f[5].sum() == 200
    for s in [None, 17]:
        results = estimate(p, 1, 1, s)
        assert len(results) == 2 and np.isfinite(results[0][-1])
    return True


def run(w, name, dest, check):
    from w39_dec19c import artifact, digest

    assert fixture()
    if name == "TP233-opening":
        return opening(w, dest, check)
    path = w / "cards/TP233-opening/panel.npz"
    info = lane.read(path.with_name("result.json"))
    assert info["prefix"] == PREFIX and info["panel"] == lane.pin(path)
    with np.load(path, allow_pickle=False) as z:
        panel = [z[k] for k in "udmyvb"]
    table = []
    for lag in [1, 2, 3]:
        for window in [1, 3, 7]:
            if lag > window:
                continue
            check()
            if name == "TP233-chronology":
                u, _, _, tr, dev, te, n, late = features(panel, lag, window)
                table.append(
                    [
                        lag,
                        window,
                        n,
                        late,
                        int(tr.sum()),
                        int(dev.sum()),
                        int(te.sum()),
                        len(set(u[te])),
                        int((~(tr | dev | te)).sum()),
                    ]
                )
            elif name == "TP233-change":
                table.extend(estimate(panel, lag, window))
    if name == "TP233-chronology":
        return {
            "rows": table,
            "columns": [
                "lag",
                "days",
                "observable",
                "outside window",
                "train",
                "development",
                "test",
                "test writers",
                "cut-crossing excluded",
            ],
            "parent": info["panel"],
        }
    if name == "TP233-change":
        return {
            "rows": table,
            "columns": [
                "outcome",
                "lag",
                "days",
                "test",
                "writers",
                "rival",
                "prior",
                "rival loss",
                "candidate loss",
                "writer gain",
                "lo",
                "hi",
            ],
            "parent": info["panel"],
        }
    assert name == "TP233-donor"
    pilots = []
    for j in range(-3, 200):
        check()
        start = time.monotonic()

        def trial(i=j):
            ans = []
            for lag, window in [(1, 7), (2, 7), (3, 7), (1, 1), (1, 3), (2, 3), (3, 3)]:
                check()
                ans.extend(estimate(panel, lag, window, 1923300 + i))
            return ans

        z = artifact(
            dest / f"donor-{j}.json",
            digest([PREFIX, info["panel"], j, lane.pin(__file__)]),
            trial,
        )
        if j < 0:
            pilots.append(time.monotonic() - start)
        else:
            table.append(z)
        lane.write(
            dest / "progress.json",
            {"at": lane.now(), "saved": len(table), "total": 200, "pilots": pilots},
        )
    rec = []
    for i, r in enumerate(table[0]):
        a = np.array([x[i][-3:] for x in table])
        bar = 0.005 if r[0] == "above training mean" else 0.0
        count = int(((a[:, 0] >= bar) & (a[:, 1] > 0)).sum())
        rec.append([*r[:3], count, *np.quantile(a[:, 0], [0.025, 0.5, 0.975]).tolist()])
    return {
        "rows": rec,
        "columns": ["outcome", "lag", "days", "donor passes", "lo", "median", "hi"],
        "parent": info["panel"],
        "pilot": pilots,
    }
