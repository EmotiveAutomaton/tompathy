"""TP276 workstation anchors and two-turn prefixes. Private forecasts stay on W."""

import re
import sqlite3
from pathlib import Path

import numpy as np
import r46_anchor as casino
import r46_glass as glass
import r46_multiparty as games
import r46_text as text
import word_table_lane as lane
from r46_features import batchwrite
from r47_lock import seed
from r47_rooms import cache, interaction


def yoke(length, group, fold, label):
    """Nearest donor from a different group, with blind random tie ordering."""
    rng = np.random.default_rng(seed(f"TP276-rooms-w:{label}:0"))
    out = np.full(len(length), -1, int)
    for h in np.unique(fold):
        ix = rng.permutation(np.flatnonzero(fold == h))
        if len(set(group[ix])) < 2:
            raise ValueError("no valid donor")
        for k in np.unique(group[ix]):
            a = ix[group[ix] == k]
            z = ix[group[ix] != k]
            z = z[np.argsort(length[z], kind="stable")]
            sizes, start = np.unique(length[z], return_index=True)
            j = np.searchsorted(sizes, length[a])
            l = (j - 1).clip(0, len(start) - 1)
            r = j.clip(0, len(start) - 1)
            at = np.where(abs(sizes[l] - length[a]) <= abs(sizes[r] - length[a]), l, r)
            out[a] = z[start[at]]
    assert min(out) >= 0 and np.all(group[out] != group) and np.all(fold[out] == fold)
    return out


def boot(delta, tag):
    rng = np.random.default_rng(seed("TP276-rooms-w:" + tag + ":1"))
    n = len(delta)
    assert n >= 11
    vals = np.vstack(
        [delta[rng.integers(0, n, (50, n))].mean(axis=1) for i in range(40)]
    )
    return np.stack(
        (delta.mean(0), *np.quantile(vals, [0.025, 0.975], axis=0)), axis=1
    ).tolist()


def association(x, y, g, name):
    mask = np.isfinite(y)
    x, y, g = x[mask], y[mask], g[mask]
    levels = np.unique(y)
    groups, ix = np.unique(g, return_inverse=True)
    counts = [len(set(g[y == k])) for k in levels]
    if len(levels) < 2 or min(counts) < 11:
        return {"held": "few independent groups or no contrast"}
    # Equal group mass, including any repeated observations.
    n = np.bincount(ix)
    v = np.stack([np.bincount(ix, w) / n for w in (x, y, x**2, y**2, x * y)], axis=1)

    def corr(m):
        a, b, c, d, e = m.T
        return (e - a * b) / np.sqrt(
            np.maximum(c - a * a, 0) * np.maximum(d - b * b, 0)
        )

    rng = np.random.default_rng(seed("TP276-anchors:" + name + ":0"))
    d = np.concatenate(
        [corr(v[rng.integers(0, len(n), (40, len(n)))].mean(1)) for _ in range(50)]
    )
    if not np.isfinite(d).all():
        return {"held": "nonvarying resample"}
    return {
        "rows": len(x),
        "groups": len(groups),
        "support": counts,
        "r": [float(corr(v.mean(0))), *np.quantile(d, [0.025, 0.975]).tolist()],
    }


def deposit(folder, key, **arrays):
    folder.mkdir(exist_ok=True)
    path = folder / (key + ".npz")
    if not path.exists():
        batchwrite(path, **arrays)
    with np.load(path, allow_pickle=False) as z:
        assert set(z.files) == set(arrays)
        for k, x in arrays.items():
            np.testing.assert_array_equal(z[k], x)
    return lane.pin(path)


def panels(old, key, check, bound):
    inp = games.load_games(key, games.sources(old, key), check)
    rows, y, g, f, *_ = games.collect(key, inp)
    assert games.admissible(key, y, g, f)
    h, d, sig = cache(old, games.PART + "-" + key, rows)
    assert sig == bound[key]["features"]
    return rows, h, d, y, g, f


def anchors(w, root, check, old, bound):
    s = w.parent / "readers/data/casino/data/casino.json"
    assert lane.pin(s) == casino.SOURCE
    raw = s.read_text("utf8")
    n, rows, y, g = casino.inputs(raw)
    _, d, h = cache(old, casino.PART, rows)
    assert n == len(rows) == 396 and h == bound["casino"]["features"]
    sql = """select
    json_extract(value,'$.participant_info.mturk_agent_1.value2issue.High') !=
    json_extract(value,'$.participant_info.mturk_agent_2.value2issue.High'),
    (select max(case when json_extract(a.value,'$.text') in ('Walk-Away','WalkAway','No-Deal') then 1
        when json_extract(a.value,'$.text')='Accept-Deal' then 0 end)
     from json_each(q.value,'$.chat_logs') a)
    from json_each(?) q where json_array_length(value,'$.annotations')>0 order by key"""
    with sqlite3.connect(":memory:") as db:
        different, exitflag = np.asarray(list(db.execute(sql, (raw,))), float).T
    assert np.isin(different, [0, 1]).all()
    pins = {}
    out = {}
    folder = root / "anchor-w"
    d = d.mean(1)
    pins["casino"] = deposit(
        folder,
        "casino",
        directions=d,
        shortfall=y,
        complement=different,
        exit=exitflag,
        groups=g,
    )
    for name, target, j in [
        ("D1-priorities", different, 0),
        ("D3-shortfall", y, 2),
        ("D5-exit", exitflag, 4),
    ]:
        check()
        out[name] = association(d[:, j], target, g, name)
    for key, j in [("C4", 0), ("B5", 4)]:
        pairs, _, d, _, g, f = panels(old, key, check, bound)
        first, second = zip(*pairs)
        if key == "C4":
            trade = r"\b(trad\w*|exchang\w*|giv\w*|swap\w*|offer\w*)\b"
            resource = r"\b(wood|grain|wheat|wool|sheep|clay|brick|ore|rock|stone)\b"

            def tag(a, b, trade=trade, resource=resource):
                pair = a + " " + b
                t = bool(
                    re.search(trade, pair, re.IGNORECASE)
                    and re.search(resource, pair, re.IGNORECASE)
                    and re.search(
                        trade
                        + r"|\b(yes|ok|okay|sure|deal|no|accept\w*)\b|"
                        + resource,
                        b,
                        re.IGNORECASE,
                    )
                )
                build = bool(
                    re.search(
                        r"\b(build\w*|built|road|city|settlement)\b",
                        pair,
                        re.IGNORECASE,
                    )
                )
                return float(t) if t != build else np.nan

            z = np.asarray([tag(a, b) for a, b in pairs])
        else:
            z = np.array(
                [
                    float(
                        not re.search(
                            r"\b(vot\w*|lynch\w*|eliminat\w*)\b",
                            a + " " + b,
                            re.IGNORECASE,
                        )
                    )
                    for a, b in zip(first, second)
                ]
            )
            z[f != 2] = np.nan
        score = d.mean(1)[:, j]
        pins[key] = deposit(folder, key, score=score, marker=z, groups=g)
        out[key + "-proxy"] = association(score, z, g, key)
    return {
        "component": "W",
        "pins": pins,
        "anchors": out,
        "validated": None,
        "proxies": ["C4", "B5"],
    }


def models(key, rows, h, d, g, f):
    if key == "multi":
        solo = h.mean(1)
        shock = np.array([bool(re.search(r"!|\b[A-Z]{3,}\b", r[0])) for r in rows])
        return {
            "solo": solo,
            "static": np.column_stack((solo, d.mean(1))),
            "opening": np.column_stack((solo, shock)),
        }, {}
    wiki = key.startswith("wiki")
    size = np.array([len(row[1].split()) for row in rows])
    donor = yoke(
        size, np.repeat(g, 2) if wiki else g, np.repeat(f, 2) if wiki else f, key
    )
    first = np.zeros(len(rows), bool)
    solo = h.mean(1)
    cross = interaction(h[:, 1], d[:, 0], first)
    arms = {
        "solo": solo,
        "static": np.column_stack((solo, d.mean(1))),
        "three": np.column_stack(
            (solo, cross.reshape(-1, 38, 5)[:, :, :3].reshape(len(solo), 114))
        ),
        "stranger": np.column_stack((solo, interaction(h[donor, 1], d[:, 0], first))),
        "five": np.column_stack((solo, cross)),
    }
    if wiki:
        arms = {k: v[::2] - v[1::2] for k, v in arms.items()}
    return arms, {"donor": donor, "length": size}


def evaluate(key, arms, y, g, f, check):
    assert len(set(zip(g, f))) == len(set(g))
    assert np.all((y >= 0) & (y <= 1))
    test = (f == 2) if key == "B5" else np.ones(len(y), bool)
    assert len(set(f)) == (3 if key == "B5" else 5)
    predictions = []
    for x in arms.values():
        check()
        assert np.isfinite(x).all()
        if key == "B5":
            v = glass.path(x, y, f == 0, f == 1)
            k = glass.loss(y[f == 1, None], v).sum(0).argmin()
            p = glass.path(x, y, ~test, test)[:, k]
        else:
            p = np.full(len(g), np.nan)
            for h in range(5):
                check()
                p[f == h] = glass.nested(x, y, f != h, f == h, f)
        predictions.append(p)
    return np.column_stack(predictions), test


def summary(key, y, g, p):
    assert p.shape == (len(y), 3 if key == "multi" else 5) and np.isfinite(p).all()
    _, idx = np.unique(g, return_inverse=True)
    size = np.bincount(idx)
    scores = np.zeros((len(size), p.shape[1]))
    np.add.at(scores, idx, glass.loss(y[:, None], p))
    scores /= size[:, None]
    delta = scores[:, :-1] - scores[:, -1, None]
    return {
        "rows": len(y),
        "groups": len(size),
        "loss": scores.mean(0).tolist(),
        "gain": boot(delta, key),
    }


def run(w, root, name, check):
    old = root.parents[1] / "r46/dec26a"
    bound = lane.read(root / "results/TP276-bind.json")["result"]["panels"]
    assert lane.read(root / "results/TP276-cal.json")["result"]["passed"]
    if name == "TP276-anchors":
        return anchors(w, root, check, old, bound)
    assert lane.read(root / "results/TP276-anchors.json")["result"]["component"] == "W"
    result = {}
    folder = root / "rooms-w"
    for key in ("C4", "B5", "wiki", "wiki-isolated", "multi"):
        check()
        lane.write(
            Path(__file__).resolve().parents[1] / "progress.json",
            {"unit": name, "panel": key},
        )
        if key in {"C4", "B5"}:
            rows, h, d, y, g, f = panels(old, key, check, bound)
        elif key.startswith("wiki"):
            rows, labels, g, (f, iso) = text.wiki(old, check)
            h, d, sig = cache(old, "wiki", rows)
            assert (
                sig == lane.read(root / "results/TP278-bind.json")["result"]["features"]
            )
            y = labels["attack"]
            if key == "wiki-isolated":
                mask = np.repeat(iso, 2)
                rows = [r for r, m in zip(rows, mask) if m]
                g, f, y, h, d = g[iso], f[iso], y[iso], h[mask], d[mask]
        else:
            rows, labels, g, _ = text.multi(check)
            h, d, sig = cache(old, "multi", rows)
            assert (
                sig
                == lane.read(root / "results/TP275-bind.json")["result"]["panels"][
                    "features"
                ]
            )
            y = labels["preference"]
            f = np.asarray([seed("TP276-rooms-w:multi:" + str(k)) % 5 for k in g])
        arms, meta = models(key, rows, h, d, g, f)
        dst = folder / (key + ".npz")
        note = folder / (key + ".json")
        if note.exists():
            assert lane.read(note) == {
                "pin": lane.pin(dst),
                "script": lane.pin(Path(__file__)),
            }
        if dst.exists():
            with np.load(dst, allow_pickle=False) as data:
                p, test = data["prediction"], data["test"]
            assert np.array_equal(
                test, f == 2 if key == "B5" else np.ones(len(g), bool)
            )
        else:
            p, test = evaluate(key, arms, y, g, f, check)
        pin = deposit(
            folder, key, prediction=p, test=test, group=g, fold=f, target=y, **meta
        )
        if not note.exists():
            lane.write(note, {"pin": pin, "script": lane.pin(Path(__file__))})
        entry = summary(key, y[test], g[test], p)
        entry.update(pin=pin, arms=list(arms))
        if meta:
            gap = abs(meta["length"][meta["donor"]] - meta["length"])
            entry.update(
                medianGap=float(np.median(gap)),
                exact=float(np.mean(gap == 0)),
                maxGap=int(gap.max()),
            )
        result[key] = entry
    return {"component": "W", "panels": result, "lead": False}
