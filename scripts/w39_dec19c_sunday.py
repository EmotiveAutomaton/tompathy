"""Two post-result checks using only previously admitted comparisons."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec19c import CACHE, GAP, artifact, digest

LENGTH = "TP228-length-balance"
WEIGHT = "TP229-weight"
PARENTS = {LENGTH: (204, GAP), WEIGHT: (210, "TP229-recency")}
NAMES = ("finished shorter", "similar", "finished longer")
PATHS = (
    ("recent-four", "all-four"),
    ("all-four", "all-full"),
    ("recent-four", "recent-full"),
    ("recent-full", "all-full"),
)


def refs(w, name):
    from w39_dec19c import inputs

    n, parent = PARENTS[name]
    proof = lane.read(w / CACHE / f"{n}-followup-check.json")
    assert parent in proof["results"] and proof["block"] == n
    return [*inputs(w, parent), f"cards/{parent}/result.json"]


def bands(delta, log_length):
    # Side A minus B in both columns. Positive means the finished side is longer.
    if not np.isin(delta, (-1, 1)).all() or not np.isfinite(log_length).all():
        raise ValueError("Expected observed opposite marks and finite lengths")
    signed = delta * log_length * 8
    tol = np.log(1.25)
    return (signed > tol + 1e-7).astype(int) - (signed < -tol - 1e-7).astype(int)


def balance(y, groups, long, delta, length, gain, check, draws=2000):
    slots = bands(delta, length)
    win = ((2 * y - 1) == delta).astype(float)
    assert np.isin(y, (0, 1)).all() and np.isfinite(gain).all()
    keys, ix = np.unique(groups, return_inverse=True)
    cells = {}
    for j, label in enumerate(("observed", *NAMES)):
        include = np.ones(len(y), bool) if j == 0 else slots == j - 2
        n, g, p = [], [], []
        for side in (0, 1):
            use = include & (long == side)
            n.append(np.bincount(ix[use], minlength=len(keys)))
            g.append(np.bincount(ix[use], weights=gain[use], minlength=len(keys)))
            p.append(win[use].sum())
        if min(np.count_nonzero(v) for v in n) >= 11:
            cells[label] = (np.array(n), np.array(g), np.array(p))
    if "observed" not in cells:
        return []
    result = {}
    samples = {label: [] for label in cells}
    for label, (n, g, p) in cells.items():
        result[label] = np.r_[p / n.sum(axis=1), g.sum(axis=1) / n.sum(axis=1)]
    rng = np.random.default_rng(19228211)
    for start in range(0, draws, 25):
        check()
        draw = rng.integers(len(keys), size=(min(25, draws - start), len(keys)))
        for label, (n, g, _) in cells.items():
            den = n[:, draw].sum(2)
            rate = np.divide(
                g[:, draw].sum(2), den, out=np.full(den.shape, np.nan), where=den > 0
            )
            samples[label].extend(rate[0] - rate[1])
    if all(label in cells for label in NAMES):
        result["equal bands"] = np.mean([result[k] for k in NAMES], axis=0)
        samples["equal bands"] = np.mean([samples[k] for k in NAMES], axis=0)
    table = []
    for label, (a, b, c, e) in result.items():
        n = cells.get(label, cells["observed"])[0]
        sample = samples[label]
        ci = (
            np.quantile(sample, [0.025, 0.975]).tolist()
            if np.isfinite(sample).all()
            else [None, None]
        )
        table.append(
            [
                label,
                *n.sum(1).tolist(),
                *np.count_nonzero(n, axis=1).tolist(),
                float(a),
                float(b),
                float(c),
                float(e),
                float(c - e),
                *ci,
            ]
        )
    return table


def arena(w, parent, check, save):
    from w39_dec19c_policy import loadpart, loss, splits

    base = w / "cards"
    root = base / "TP228-arena"
    reduced = base / "TP228-completion"
    original = lane.read(reduced / "result.json")
    weights = base / "TP228-votes/weights.npz"
    assert parent["parent"] == lane.pin(reduced / "result.json")
    assert original["parent"] == lane.pin(weights)
    assert lane.pin(root / "parts.json") == lane.read(root / "result.json")["manifest"]
    parts, meta = [], []
    for i, part in enumerate(lane.read(root / "parts.json")):
        check()
        p = root / f"part-{500 * i}.npz"
        assert lane.pin(p) == part[0]
        x, m = loadpart(p)
        parts.append(x[:, [0, 8]].toarray())
        meta.append(m)
    length, mark = np.vstack(parts).T
    m = np.vstack(meta)
    assert len(m) == 40000
    with np.load(weights, allow_pickle=False) as scores:
        for kind, _, _, test in splits(m):
            path = reduced / f"{kind}-rival.json"
            assert lane.pin(path) == original["diagnostics"][kind]["rivalPin"]
            y, _, _, groups, long, missing = m[test].T
            known = (missing == 0) & (np.abs(mark[test]) == 1)
            gains = loss(y, np.array(lane.read(path)["value"]["logits"])) - loss(
                y, scores[kind + "scores"][test, 2]
            )
            (ref,) = [r for r in parent["rows"] if r[:2] == [kind, "opposite"]]
            for side in (0, 1):
                use = known & (long == side)
                assert (
                    int(use.sum()) == ref[2 + side]
                    and len(np.unique(groups[use])) == ref[4 + side]
                )
                assert abs(gains[use].mean() - ref[6 + side]) < 1e-10
            args = (
                y[known],
                groups[known],
                long[known],
                mark[test][known],
                length[test][known],
                gains[known],
                check,
            )
            save(kind, lambda args=args: balance(*args))
    return [
        "split",
        "relative length",
        "short n",
        "long n",
        "short groups",
        "long groups",
        "short win share",
        "long win share",
        "short gain",
        "long gain",
        "difference",
        "lo",
        "hi",
    ]


def update(cold, prior, y, recent, all_history):
    from w39_dec19c_history import losses
    from w39_dec19c_propensity import collapse

    total = all_history[1]
    err = {}
    for name, (reject, count) in [("recent", recent), ("all", all_history)]:
        rate = np.divide(reject, count, out=np.zeros(len(y)), where=count > 0)
        for power, weight in [("four", recent[1]), ("full", total)]:
            err[name + "-" + power] = losses(
                collapse(cold, prior, weight * rate, weight), y
            )[1]
    differences = [err[a] - err[b] for a, b in PATHS]
    np.testing.assert_allclose(
        differences[0] + differences[1], differences[2] + differences[3], atol=1e-12
    )
    return err


def menus(w, parent, check, save):
    from w39_dec18b_selector import key, records
    from w39_dec19c_propensity import row
    from w39_dec19c_recency import windows

    rows = records(w)
    u = np.array([r["user"] for r in rows])
    t = np.array([r["task"] for r in rows])
    requested = np.array([bool(r["requested"]) for r in rows])
    y = np.array([r["y"] for r in rows])
    with np.load(w / "cards/TP229-click/oof.npz", allow_pickle=False) as a:
        assert list(a["row"]) == [r["id"] for r in rows]
        prior, cold, folds = a["prob"][:, 0], a["prob"][:, 1], a["folds"][:, 1]
    assert np.array_equal(folds, [key("G72:" + s) % 5 for s in t])
    people, sessions = defaultdict(list), defaultdict(list)
    for i, r in enumerate(rows):
        people[u[i]].append(i)
        sessions[u[i], r["session"]].append(i)
    counts = {k: np.zeros((2, len(y)), int) for k in ("recent", "all")}
    for j, ((person, _), idx) in enumerate(sessions.items()):
        if j % 50 == 0:
            check()
        assert len(set(t[idx])) == 1
        past = windows(
            rows,
            people[person],
            min(rows[i]["start"] for i in idx),
            folds[idx[0]],
            folds,
        )
        if past is not None:
            for kind, pair in counts.items():
                pair[0, idx] = (y[past[kind]] == 0).sum()
                pair[1, idx] = len(past[kind])
    keep = counts["recent"][1] > 0
    assert int(keep.sum()) == parent["eligible"] == 6646
    err = update(cold, prior, y, counts["recent"], counts["all"])
    for scope, group in [
        ("all", keep),
        ("requested", keep & requested),
        ("other", keep & ~requested),
    ]:
        check()
        (ref,) = [r for r in parent["rows"] if r[1:3] == [scope, "all vs recent"]]
        old = row(err["recent-four"], err["all-full"], group, u, t, ref[:3])
        assert old[:6] == ref[:6]
        for found, expected in zip(old[6:], ref[6:], strict=True):
            assert found == expected or abs(found - expected) < 1e-10

        def compare(scope=scope, group=group):
            return [row(err[a], err[b], group, u, t, [scope, a, b]) for a, b in PATHS]

        save(scope, compare)
    return [
        "subset",
        "rival",
        "candidate",
        *parent["columns"][3:6],
        "rival loss",
        "candidate loss",
        *parent["columns"][8:],
    ]


def fixture():
    # Composition induces a spurious original contrast with zero gain difference within bands.
    g = np.repeat(np.arange(40), 8)
    long = np.tile([0] * 4 + [1] * 4, 40)
    x = np.tile([-1, 0, 1, 1, -1, -1, 0, 1], 40)
    delta = np.tile([-1, 1], 160)
    y = (delta > 0).astype(int)
    args = (g, long, delta, x * delta / 8, x.astype(float), lambda: None, 50)
    tab = balance(y, *args)
    assert tab[0][9] == 0.5 and tab[-1][9:] == [0, 0, 0] and tab[-1][5:7] == [1, 1]
    assert tab == balance(
        1 - y, g, long, -delta, -x * delta / 8, x.astype(float), lambda: None, 50
    )
    assert not balance(y[:80], *(a[:80] for a in args[:5]), lambda: None, 50)
    assert bands(np.ones(2), np.log([0.8, 1.25]) / 8).tolist() == [0, 0]
    p = np.array([[0.5] + [0.1] * 5] * 2)
    a = update(
        p, p, np.array([1, 0]), np.array([[1, 3], [4, 4]]), np.array([[3, 9], [12, 12]])
    )
    np.testing.assert_allclose(a["recent-four"], a["all-four"])
    np.testing.assert_allclose(a["all-full"], a["recent-full"])
    assert np.all(a["all-full"] < a["all-four"])
    return True


def run(w, name, dest, check):
    assert fixture()
    parent = w / "cards" / PARENTS[name][1] / "result.json"
    pin = lane.pin(parent)
    anchor = digest([lane.pin(__file__), name, pin])
    rows, files = [], {}

    def save(label, fn):
        check()
        file = dest / (label + ".json")
        results = artifact(file, digest([anchor, label]), fn)
        rows.extend([[label, *r] if name == LENGTH else r for r in results])
        files[label] = lane.pin(file)
        lane.write(
            dest / "progress.json",
            {
                "at": lane.now(),
                "saved": len(files),
                "total": 2 if name == LENGTH else 3,
            },
        )

    columns = (arena if name == LENGTH else menus)(w, lane.read(parent), check, save)
    assert all(len(r) == len(columns) for r in rows)
    return {
        "columns": columns,
        "rows": rows,
        "parent": pin,
        "anchor": anchor,
        "files": files,
    }


def audit(path, z, code):
    f = path.parent / PARENTS[WEIGHT][1] / "result.json"
    assert lane.pin(f) == z["parent"] and z["anchor"] == digest(
        [code, WEIGHT, z["parent"]]
    )
    rows = []
    for label in ("all", "requested", "other"):
        p = path / (label + ".json")
        data = lane.read(p)
        assert lane.pin(p) == z["files"][label] and data["key"] == digest(
            [z["anchor"], label]
        )
        assert data["pin"] == digest(data["value"])
        for r, (a, b) in zip(data["value"], PATHS, strict=True):
            assert r[:3] == [label, a, b] and len(r) == 16
        if data["value"][0][8] is not None:
            for i in (8, 11):
                v = [r[i] for r in data["value"]]
                assert abs(v[0] + v[1] - v[2] - v[3]) < 1e-10
        rows += data["value"]
    assert rows == z["rows"] and len(rows) == 12
    return {"parent": z["parent"], "files": len(z["files"])}
