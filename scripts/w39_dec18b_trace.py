"""Prefix-only comparisons and id-checked replay of fixed option forecasts."""

import json
from collections import defaultdict

import numpy as np
from w39_dec18b_gpu import lane
from w39_dec18b_rank import feature_table, representation
from w39_dec18b_selector import contrast, key, loss, means, records
from w39_dec18b_world import RidgeChoice


def masks(rows):
    tr, dev, te = [
        np.array([r["fold"] == f for r in rows])
        for f in ("train", "calibration", "test")
    ]
    u, t = [np.array([r[f] for r in rows]) for f in ("user", "task")]
    assert (tr | dev | te).all() and all(
        not set(u[m]) & set(u[~m]) for m in [tr, dev, te]
    )
    return tr, dev, te, u, t


def checked(w):
    rows = [r for r in records(w) if r["fold"] == "test"]
    f = w / "jobs/G69/predictions.npz"
    assert lane.pin(f) == lane.read(f.with_name("done.json"))["forecastPin"]
    assert (
        lane.pin(w / "jobs/G68/done.json")
        == lane.read(f.with_name("done.json"))["source"]
    )
    with np.load(f, allow_pickle=False) as src:
        a = dict(src)
    assert len(rows) == 1628 and a["id"].tolist() == [r["id"] for r in rows]
    for name in ("direct", "needs_channels", "full"):
        for k, shape in [(name, (len(rows), 6)), ("demo_" + name, (48, 5))]:
            x = a[k]
            assert (
                x.shape == shape
                and np.isfinite(x).all()
                and np.allclose(np.exp(x).sum(1), 1)
            )
    return rows, a


def winner(scores, allowed, ids):
    if not allowed.any():
        return -1
    return min(np.where(allowed)[0], key=lambda j: (-scores[j], ids[j]))


def replay(w, check):
    from w39_dec18b_editor import cases

    demos = cases()
    assert winner(np.zeros(2), np.array([True, True]), [1, 0]) == 1
    assert winner(np.zeros(2), np.zeros(2, bool), [0, 1]) == -1
    assert demos == lane.read(w.parents[1] / "research/dec18b/cases.json")
    rows, a = checked(w)
    target = w / "cards/TP215-six/paired.npz"
    old = lane.read(target.with_name("result.json"))
    assert lane.pin(target) == old["vectorsPin"]
    with np.load(target, allow_pickle=False) as p:
        assert np.array_equal(p["id"], a["id"])
        rival = p["rows_" + old["rival"]]
    y, u, t = [np.array([r[f] for r in rows]) for f in ["y", "user", "task"]]
    keep = y > 0
    data = []
    diffs = {}
    editor = []
    for name in ["direct", "needs_channels", "full"]:
        check()
        z = a[name]
        total = loss(z, y)
        gate = -np.where(keep, np.logaddexp.reduce(z[:, 1:], axis=1), z[:, 0])
        cond = (total - gate)[keep]
        assert np.allclose(gate[~keep], total[~keep])
        data.append(
            [
                name,
                len(y),
                int(keep.sum()),
                *map(
                    float,
                    [
                        means(total, u).mean(),
                        means(gate, u).mean(),
                        means(cond, u[keep]).mean(),
                    ],
                ),
            ]
        )
        diffs[name] = contrast(rival, total, u, t, "TP220:" + name)
        counts = defaultdict(int)
        for r, s in zip(demos, a["demo_" + name], strict=True):
            items = r["menu"]
            ids = np.array([m["id"] for m in items])
            ok = np.array([m["allowed"] for m in items])
            j = winner(s, ok, ids)
            assert ok[j] and ids[j] == ids[::-1][winner(s[::-1], ok[::-1], ids[::-1])]
            counts[items[j]["step"]] += 1
            counts["rejected"] += int(not ok[s.argmax()])
            assert next(m for m in items if m["id"] == 0)["text"] == r["draft"]
        editor.append(
            [
                name,
                len(demos),
                counts["rejected"],
                0,
                *[counts[k] for k in [-1, 0, 1, 2]],
            ]
        )
    return {
        "columns": [
            "ranker",
            "displays",
            "taken",
            "joint nats",
            "gate nats",
            "option nats if taken",
        ],
        "rows": data,
        "editorColumns": [
            "ranker",
            "drafts",
            "before violations",
            "after violations",
            "-1",
            "0",
            "+1",
            "+2",
        ],
        "editor": editor,
        "pairedVs": old["rival"],
        "paired": diffs,
        "forecastPin": lane.pin(w / "jobs/G69/predictions.npz"),
        "exposure": "Exposed writers. Synthetic editor has no intention labels.",
    }


def timeline(allrows):
    by = defaultdict(list)
    for r in allrows:
        by[r["user"], r["session"]].append(r["open"])
    for seq in by.values():
        seq.sort()
    out = []
    history = []
    skipped = 0
    for r in allrows:
        if len(r["menu"]) != 5:
            continue
        seq = by[r["user"], r["session"]]
        if seq.count(r["open"]) != 1:
            skipped += 1
            continue
        n = seq.index(r["open"])
        out.append(r)
        history.append(
            [
                np.log1p(n),
                np.log1p((r["open"] - r["start"]) / 1000),
                r["requested"],
                r["genre"] == "creative",
                int(n + 1 == len(seq)),
            ]
        )
    return out, np.array(history, float), skipped


def visible(w, dest, check):
    toy = [
        {
            "user": "a",
            "session": "s",
            "open": k,
            "genre": "creative",
            "start": 0,
            "requested": True,
            "menu": [None] * size,
        }
        for k, size in [(1, 5), (2, 5), (2, 5), (3, 1)]
    ]
    assert timeline(toy)[2] == 2 and timeline(toy)[1][0, -1] == 0
    allrows = [
        json.loads(s)
        for s in (w / "cards/TP215-bind/menus.jsonl").read_bytes().splitlines()
    ]
    rows, h, excluded = timeline(allrows)
    x = representation(feature_table(w, check), rows)
    tr, dv, te, u, t = masks(rows)
    base = np.column_stack([h[:, :4], x[:, :, :3].mean(1), x[:, :, :3].std(1)])
    cues = x[:, :, 3:].mean(1)
    rng = np.random.default_rng(key("TP216:visible"))
    a = (cues - cues[tr].mean(0)) / cues[tr].std(0).clip(0.01)
    # Equal-width bottlenecks. Neither target enters the projections.
    top = np.abs(a).argsort(1)[:, -2:]
    sparse = np.zeros_like(a)
    np.put_along_axis(sparse, top, np.take_along_axis(a, top, axis=1), axis=1)
    direct = (base - base[tr].mean(0)) / base[tr].std(0).clip(0.01)
    proj = np.linalg.qr(rng.normal(size=(a.shape[1], 12)))[0]
    _, _, v = np.linalg.svd(a[tr], full_matrices=False)
    bank = {
        "ordinary": direct,
        "random": np.c_[direct, a @ proj],
        "smooth": np.c_[direct, a @ v[:12].T],
        "sparse": np.c_[direct, sparse @ v[:12].T],
    }
    targets = {
        "dismiss": np.array([-1 if r["y"] is None else int(not r["y"]) for r in rows]),
        "lastDisplay": h[:, -1].astype(int),
    }
    lines = []
    pairs = {}
    store = {}
    short = np.array([r["end"] - r["open"] < 30000 for r in rows])
    for tag, y in targets.items():
        ts = te & (y >= 0)
        ds = dv & (y >= 0)
        fit = tr & (y >= 0)
        dd = {}
        vals = {}
        for name, design in bank.items():
            check()
            m = RidgeChoice().fit(design[fit], y[fit])
            L = loss(m.predict_log_proba(design), y.clip(0))
            vals[name] = L[ts]
            dd[name] = float(means(L[ds], u[ds]).mean())
            store[tag + "_" + name] = L[ts]
            lines.append(
                [
                    tag,
                    name,
                    int(ts.sum()),
                    int(y[ts].sum()),
                    dd[name],
                    float(means(L[ts], u[ts]).mean()),
                    int((ts & short).sum()),
                    float(means(L[ts & ~short], u[ts & ~short]).mean()),
                ]
            )
        sel = min(["ordinary", "random", "smooth"], key=dd.get)
        pairs[tag] = {
            "rival": sel,
            "sparseVsRival": contrast(vals[sel], vals["sparse"], u[ts], t[ts], tag),
        }
        store[tag + "_ids"] = np.array([r["id"] for r in rows])[ts]
    path = dest / "held.npz"
    np.savez(path, **store)
    return {
        "columns": [
            "target",
            "model",
            "held",
            "positive",
            "development nats",
            "test nats",
            "under 30s left",
            "nats excluding under 30s",
        ],
        "rows": lines,
        "paired": pairs,
        "tiedExcluded": excluded,
        "lossPin": lane.pin(path),
        "limit": "Exposed. Stopping means no later logged suggestion display of any size, even when the final decision is ambiguous. No inference about unseen search or intent.",
    }


def run(w, name, dest, check):
    if name == "TP220-replay":
        return replay(w, check)
    if name == "TP216-visible":
        return visible(w, dest, check)
    raise ValueError(name)
