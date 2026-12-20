"""Sunday history support checks on two frozen parent comparisons."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec19c import artifact, digest

SUPPORT = "TP233-support"
SESSION = "TP229-session"
PARENTS = {SUPPORT: (209, "TP233-full"), SESSION: (212, "TP229-weight")}
BANDS = ("none", "1 to 9", "10 or more")
PATHS = (("displays", "sessions"), ("displays", "reduced"), ("reduced", "sessions"))


def support(panel, ref, check):
    from w39_dec19c_time import bootstrap, features

    u, x, y, tr, _, te, _, _ = features(panel, 1, 7)
    threshold = panel[3][(panel[2] < panel[-1][0]) & panel[4]].mean()
    state = (x > threshold).astype(int)
    mark = (y > threshold).astype(float)
    n = int(panel[0].max()) + 1
    counts = np.bincount(2 * u[tr] + state[tr], minlength=2 * n).reshape(n, 2)
    sums = np.bincount(
        2 * u[tr] + state[tr], weights=mark[tr], minlength=2 * n
    ).reshape(n, 2)
    mean = mark[tr].mean()
    personal = (sums.sum(1) + 8 * mean) / (counts.sum(1) + 8)
    common = (sums.sum(0) + 8 * mean) / (counts.sum(0) + 8)
    ids = u[te]
    start = state[te]
    fixed = personal[ids] + common[start] - mean
    seen = counts[ids, start]
    offset = (sums[ids, start] - seen * fixed) / (seen + 128)
    assert (offset[seen == 0] == 0).all()

    def loss(p):
        return -np.log(np.where(mark[te] > 0, p, 1 - p).clip(0.001, 0.999))

    a, b = loss(fixed), loss(fixed + offset)
    check()
    assert ref[6:13] == [
        "above training mean",
        1,
        7,
        len(ids),
        len(np.unique(ids)),
        "additive",
        128,
    ]
    np.testing.assert_allclose(
        [a.mean(), b.mean(), *bootstrap(ids, a - b, 192347)],
        ref[13:],
        rtol=0,
        atol=1e-11,
    )
    strata = np.digitize(counts.sum(1)[ids], [1, 10])
    rows = []
    for k, label in enumerate(BANDS):
        check()
        ix = strata == k
        writers = len(np.unique(ids[ix]))
        vals = [None] * 5
        if writers >= 11:
            vals = [
                float(a[ix].mean()),
                float(b[ix].mean()),
                *bootstrap(ids[ix], (a - b)[ix], 19233213 + k),
            ]
        rows.append([label, int(ix.sum()), writers, int((seen[ix] > 0).sum()), *vals])
    assert sum(r[1] for r in rows) == ref[9] and sum(r[2] for r in rows) == ref[10]
    if all(r[2] == 0 or r[2] >= 11 for r in rows):
        assert abs(sum(r[2] * (r[6] or 0) for r in rows) / ref[10] - ref[15]) < 1e-11
    return rows


def per_session(rows, past):
    counts = defaultdict(list)
    for i in past:
        counts[rows[i]["session"]].append(int(rows[i]["y"] == 0))
    return sum(sum(a) / len(a) for a in counts.values()), len(counts)


def sessions(w, parent, check):
    from w39_dec18b_selector import key, records
    from w39_dec19c_history import losses
    from w39_dec19c_propensity import collapse, row
    from w39_dec19c_recency import windows

    rows = records(w)
    u, t, y = [np.array([r[k] for r in rows]) for k in ("user", "task", "y")]
    with np.load(w / "cards/TP229-click/oof.npz", allow_pickle=False) as a:
        assert list(a["row"]) == [r["id"] for r in rows]
        prior, cold, folds = a["prob"][:, 0], a["prob"][:, 1], a["folds"][:, 1]
    assert np.array_equal(folds, [key("G72:" + s) % 5 for s in t])
    people, groups = defaultdict(list), defaultdict(list)
    for i, r in enumerate(rows):
        people[u[i]].append(i)
        groups[u[i], r["session"]].append(i)
    rate, n, events, m = np.zeros((4, len(rows)))
    for j, ((user, sid), idx) in enumerate(groups.items()):
        if j % 50 == 0:
            check()
        assert len(set(t[idx])) == 1
        past = windows(
            rows, people[user], min(rows[i]["start"] for i in idx), folds[idx[0]], folds
        )
        if past is None:
            continue
        hist = past["all"]
        assert all(rows[i]["session"] != sid for i in hist)
        rate[idx] = (y[hist] == 0).mean()
        n[idx] = len(hist)
        events[idx], m[idx] = per_session(rows, hist)
    eligible = n > 0
    assert eligible.sum() == 6646 and np.array_equal(m > 0, eligible) and (m <= n).all()

    def err(amount, weight):
        return losses(collapse(cold, prior, amount, weight), y)[1]

    errors = {
        "displays": err(rate * n, n),
        "reduced": err(rate * m, m),
        "sessions": err(events, m),
    }
    check()
    (ref,) = [r for r in parent["rows"] if r[:3] == ["all", "all-four", "all-full"]]
    old = row(
        err(rate * 4 * eligible, 4 * eligible),
        errors["displays"],
        eligible,
        u,
        t,
        ref[:3],
    )
    np.testing.assert_allclose(old[3:], ref[3:], rtol=0, atol=1e-11)
    return [row(errors[a], errors[b], eligible, u, t, ["all", a, b]) for a, b in PATHS]


def fixture():
    assert digest({"returns": (12, 10)}) == digest({"returns": [12, 10]})
    assert digest({"returns": (12, 10)}) != digest({"returns": [12, 11]})
    rows = [{"session": "a", "y": 0}] * 3 + [{"session": "b", "y": 1}]
    assert per_session(rows, range(4)) == (1, 2)
    assert per_session(rows, [0, 3]) == (1, 2)
    assert per_session(rows, []) == (0, 0)
    users = np.repeat(np.arange(36), 16)
    dates = np.tile(np.arange(16), 36)
    valid = dates >= np.repeat([12, 10, 0], 192)
    valid[dates >= 12] = True
    panel = (users, dates, dates, np.ones(len(users)), valid, [12, 14])
    ref = [None] * 6 + [
        "above training mean",
        1,
        7,
        36,
        36,
        "additive",
        128,
        -np.log(0.999),
        -np.log(0.999),
        0,
        0,
        0,
    ]
    tab = support(panel, ref, lambda: None)
    assert [r[2:4] for r in tab] == [[12, 0], [12, 12], [12, 12]] and all(
        r[6] == 0 for r in tab
    )
    return True


def run(w, name, dest, check):
    assert fixture()
    f = w / "cards" / PARENTS[name][1] / "result.json"
    parent = lane.read(f)
    pin = lane.pin(f)
    anchor = digest([lane.pin(__file__), name, pin])
    rows, files = [], {}

    def save(label, fn):
        check()
        path = dest / (label + ".json")
        out = artifact(path, digest([anchor, label]), fn)
        rows.extend(out)
        files[label] = lane.pin(path)
        lane.write(
            dest / "progress.json",
            {
                "at": lane.now(),
                "saved": len(files),
                "total": 2 if name == SUPPORT else 1,
            },
        )

    if name == SUPPORT:
        from w39_dec19c_full import bind

        panels, coverage = bind(w, check)
        # opportunity() returns a tuple and the parent round trip yields a JSON list.
        assert digest(parent["coverage"]) == digest(coverage)
        for key, panel in panels.items():
            (ref,) = [
                r
                for r in parent["rows"]
                if r[0] == key and r[6:9] == ["above training mean", 1, 7]
            ]

            def part(panel=panel, ref=ref, key=key):
                return [[key, *r] for r in support(panel, ref, check)]

            save(key.split()[0], part)
        columns = [
            "panel",
            "training pairs per writer",
            "test pairs",
            "writers",
            "seen state pairs",
            "additive loss",
            "personal loss",
            "writer gain",
            "lo",
            "hi",
        ]
    else:
        save("all", lambda: sessions(w, parent, check))
        columns = parent["columns"]
    assert all(len(r) == len(columns) for r in rows)
    return {
        "parent": pin,
        "anchor": anchor,
        "files": files,
        "columns": columns,
        "rows": rows,
    }


def audit(path, z, code):
    assert z["parent"] == lane.pin(path.parent / "TP229-weight" / "result.json")
    assert z["anchor"] == digest([code, SESSION, z["parent"]])
    assert z["files"] == {"all": lane.pin(path / "all.json")}
    data = lane.read(path / "all.json")
    assert (
        data["key"] == digest([z["anchor"], "all"])
        and data["pin"] == digest(z["rows"])
        and data["value"] == z["rows"]
    )
    for r, (a, b) in zip(z["rows"], PATHS, strict=True):
        assert r[:6] == ["all", a, b, 6646, 42, 20] and len(r) == 16
    for j in (8, 11):
        a, b, c = [r[j] for r in z["rows"]]
        assert abs(a - b - c) < 1e-10
    return {"parent": z["parent"], "files": 1}
