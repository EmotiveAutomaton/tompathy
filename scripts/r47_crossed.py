"""Crossed Spark choice panels. Only sealed local feature banks, no text generation."""

import hashlib
import json
from collections import defaultdict
from itertools import product

import numpy as np
import r45_sources as src
import r46_bind as b
import r46_features as v
import r46_natural as cache
import word_table_lane as lane
from r46_text import components
from r47_lock import seed
from scipy.sparse import csr_matrix
from scipy.special import logsumexp

SHOTS = (0, 8, 16)
NAMES = ("dices", "community", "prism")
ARMS = (
    "probabilistic-scalar-btl",
    "unimodal-eb-shrunk-scalar",
    "rater-conditioned-lowrank-scalar",
    "multi-need-consistency-cluster",
)
GROUPS = ((15,), (11, 18, 25), (10, 13, 28), (12, 14, 17, 22, 24))
PRODUCER = "2691752f0d0cb8fdf5e0e3006d539f952136cd78e07a6139a9df3d037f77e0b6"


def signature(*values):
    h = hashlib.sha256()
    for v0 in values:
        a = np.ascontiguousarray(v0)
        assert not a.dtype.hasobject
        h.update(str((a.shape, a.dtype.str)).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def prior(old, name, rows):
    path = old / "results/TP271-spark.json"
    assert lane.pin(path) == PRODUCER
    meta = lane.read(path)["result"]["panels"][name]["models"]
    texts = sorted(dict.fromkeys(t for row in [v.ANCHORS, *rows] for t in row), key=len)
    assert cache.signature(texts, cache.verified_producer(old)) == meta["signature"]
    lookup = {s: i for i, s in enumerate(texts)}
    f = old / "glass" / name / "inputs.npz"
    assert lane.pin(f) == meta["features"]
    with np.load(f, allow_pickle=False) as z:
        assert z["signature"].item() == meta["signature"]
        ix = z["indices"]
        assert np.array_equal(ix, [[lookup[t] for t in row] for row in rows])
        return z["glass"][ix], meta["features"]


def from_dices(old, check):
    items = {}
    ratings = []
    for i, (item, person, prompt, reply, answer) in enumerate(b.dice_rows()):
        if not i % 2048:
            check()
        j, record = items.setdefault(item, (len(items), (prompt, reply)))
        assert record == (prompt, reply)
        ratings.append((person, j, {"Yes": 1.0, "No": 0.0, "Unsure": 0.5}[answer[0]]))
    rows = [z[1] for z in items.values()]
    assert len(ratings) == 42610 and len(rows) == 350
    features, pin = prior(old, "dices", rows)
    menus = [(b.key(p), (b.key(t),)) for p, t in rows]
    groups = components([(("p", p), ("r", a)) for p, a in menus])
    # Candidate 0 corresponds to Yes.
    return (
        features[:, ::-1],
        menus,
        groups,
        [(r, j, [val, 1 - val], None) for r, j, val in ratings],
        {"features": pin, "original": len(ratings)},
    )


def from_community(old, check):
    all_rows = defaultdict(lambda: defaultdict(list))
    fields = [
        "annotator_id",
        "first_turn_prompt",
        *["first_turn_response_" + k for k in "abcd"],
        "first_turn_preferred_response",
    ]
    for i, (r, p, a, t, c, d, choice) in enumerate(
        src.project(b.staged("community-alignment", "source.csv"), fields)
    ):
        if not i % 2048:
            check()
        if all(z.strip() for z in (r, p, a, t, c, d, choice)):
            all_rows[p, a, t, c, d][r].append(
                "abcd".index(choice.removeprefix("response_"))
            )
    rows = [k for k, a in all_rows.items() if len(a) > 1]
    features, pin = prior(old, "community", rows)
    menus = [(b.key(p), tuple(map(b.key, replies))) for p, *replies in rows]
    groups = components([(("p", p), ("menu", tuple(sorted(a)))) for p, a in menus])
    ans = []
    both = sum(len(votes) > 1 for m in all_rows.values() for votes in m.values())
    conflicts = extra = repeat = 0
    for j, k in enumerate(rows):
        for r, seq in all_rows[k].items():
            value = np.eye(4)[seq[0]]
            rep = None
            if len(seq) > 1:
                rep = int(seq[0] == seq[1])
                repeat += 1
                conflicts += int(len(set(seq)) > 1)
                extra += len(seq) - 1
            ans.append((r, j, value, rep))
    assert (len(ans), len(rows), both, repeat, conflicts, extra) == (
        49592,
        2928,
        22,
        21,
        4,
        23,
    )
    return (
        features[:, 1:],
        menus,
        groups,
        ans,
        {
            "features": pin,
            "original": len(ans) + extra,
            "repeatedCells": repeat,
            "allRepeats": both,
            "extra": extra,
            "conflicts": conflicts,
        },
    )


def from_prism(root, meta, check):
    loc = root / "glass/TP275-prism"
    for k, code in [("inputs", meta["base"]["inputs"]), ("readings", meta["readings"])]:
        assert lane.pin(loc / (k + ".npz")) == code
    with np.load(loc / "readings.npz", allow_pickle=False) as z:
        glass = z["glass"]
    with np.load(loc / "inputs.npz", allow_pickle=False) as z:
        ix = z["indices"]
    path = next(p for p in src.checked("prism") if p.stem == "utterances")
    table = defaultdict(list)
    all_text = {}
    j = 0
    with path.open("rb") as f:
        for i, x in enumerate(map(json.loads, f)):
            if not i % 2000:
                check()
            if type(x["score"]) not in (int, float):
                continue
            p, t = x.get("user_prompt"), x.get("model_response")
            r, c = x["user_id"], x["conversation_id"]
            if not all((p, t, r, c)) or not p.strip() or not t.strip():
                continue
            assert np.isfinite(x["score"])
            for text, num in zip((p, t), ix[j], strict=True):
                assert all_text.setdefault(text, num) == num
            table[r, c, x["turn"], p].append((b.key(t), ix[j, 1], x["score"]))
            j += 1
    ordered = sorted(all_text, key=len)
    assert j == 67188 == len(ix) and len(table) == 27029
    assert cache.signature(ordered, cache.CURRENT) == meta["base"]["ordered"]
    assert all(all_text[s] == i for i, s in enumerate(ordered))
    single = dup = removed = 0
    rows = []
    groups = []
    menus = []
    ans = []
    for (r, c, _, p), menu in table.items():
        replies, indices, votes = zip(*menu, strict=True)
        if len(menu) == 1 or len(set(replies)) != len(menu):
            single += int(len(menu) == 1)
            dup += int(len(set(replies)) != len(menu))
            removed += len(menu)
            continue
        assert 2 <= len(menu) <= 4
        z = np.equal(votes, max(votes))
        ans.append((r, len(rows), z / z.sum(), None))
        groups.append(c)
        menus.append((b.key(p), replies))
        rows.append(glass[list(indices)])
    assert single == 505 and dup == 318 and len(rows) == 26206
    return (
        rows,
        menus,
        np.unique(groups, return_inverse=True)[1],
        ans,
        {
            "features": meta["readings"],
            "original": 68371,
            "missing": 1183,
            "singletons": single,
            "duplicateMenus": dup,
            "extraExcludedRatings": removed,
        },
    )


def indexes(keys):
    used = {}
    return np.array([used.setdefault(k, len(used)) for k in keys], dtype=int)


def split(name, menus, groups):
    # Purge a prompt or option seen in a held fold from both training and history.
    g = indexes(groups)
    folds = np.array([seed(f"TP275-panels:{name}:menu:{j}") % 5 for j in g], int)
    exposure = defaultdict(int)
    for (p, t), f in zip(menus, folds, strict=True):
        for s in (p, *t):
            exposure[s] |= 1 << int(f)
    mask = np.zeros((len(menus), 5), bool)
    for i, (p, t) in enumerate(menus):
        flags = exposure[p]
        for s in t:
            flags |= exposure[s]
        mask[i] = [(flags & (1 << h)) == 0 for h in range(5)]
    return g, folds, mask


def prepare(name, inputs):
    rows, menus, groups, ans, info = inputs
    g, folds, free = split(name, menus, groups)
    people, item, answers, rep = zip(*ans, strict=True)
    ranks = {r: seed(f"TP275-panels:{name}:judge:{r}") % 5 for r in set(people)}
    rf = np.array([ranks[r] for r in people], int)
    person = indexes(people)
    item = np.array(item, int)
    width = max(len(v) for v in rows)
    assert width in (2, 3, 4) and set(folds) == set(rf) == set(range(5))
    n = len(ans)
    z = np.zeros((len(rows), width, 38))
    sizes = np.array(list(map(len, rows)))
    for i, v0 in enumerate(rows):
        z[i, : len(v0)] = v0 - np.mean(v0, axis=0)
    valid = np.arange(width) < sizes[item, None]
    y = np.zeros(valid.shape, float)
    for i, a in enumerate(answers):
        assert len(a) == sizes[item[i]]
        y[i, : len(a)] = a
    assert np.allclose(y.sum(1), 1) and np.isfinite(z).all() and np.all(y >= 0)
    repeat = np.array([-1 if r is None else r for r in rep], int)
    order = np.array(
        [seed(f"TP275-panels:{name}:history:{i}") for i in range(len(rows))], np.uint64
    )[item]
    # Integer-only codes identify genuine re-presentations, never the individual
    # edges of a ranking induced by a single presentation.
    codes = {}

    def code(x):
        return codes.setdefault(x, len(codes))

    keys = [(code(p), tuple(map(code, t))) for p, t in menus]
    labels = [keys[i] for i in item]
    mf = folds[item]
    ok = free[item]
    eligible = np.zeros(n, int)
    assert not ok[np.arange(n), mf].any()
    for h in range(5):
        test = mf == h
        eligible[test] = np.bincount(person[ok[:, h]], minlength=len(ranks))[
            person[test]
        ]
    count = [int((eligible >= m).sum()) for m in SHOTS]
    assert 0 < count[2] <= count[1] <= count[0] == len(y)
    x = z[item]
    info.update(
        raters=len(ranks),
        groups=int(g.max() + 1),
        presentations=len(rows),
        rows=n,
        choices=count,
        allMixed=[int((mf == j).sum()) for j in range(5)],
        purged=[int((~ok[:, j] & (mf != j)).sum()) for j in range(5)],
        folds=signature(rf, mf, person, g[item], eligible, order, ok, item, valid),
        design=signature(x),
    )
    return {
        "name": name,
        "x": x,
        "valid": valid,
        "y": y,
        "rf": rf,
        "mf": mf,
        "who": person,
        "group": g[item],
        "item": item,
        "free": ok,
        "capacity": eligible,
        "rank": order,
        "repeat": repeat,
        "keys": labels,
        "info": info,
    }


def reduce_panel(d, pred, support, check):
    result = []
    for j, m in enumerate(SHOTS):
        eligible = d["capacity"] >= m
        assert np.array_equal(np.isfinite(pred[:, j]).all(axis=(1, 2)), eligible)
        assert np.isnan(pred[~eligible, j]).all()
        logits = np.where(d["valid"][eligible, None, :], pred[eligible, j], -np.inf)
        assert np.max(np.abs(pred[eligible, j])) <= 12
        y = d["y"][eligible, None, :]
        loss = logsumexp(logits, axis=2) - (y * pred[eligible, j]).sum(2)
        hits = logits == logits.max(axis=2, keepdims=True)
        recall = np.sum(hits * y, axis=2) / hits.sum(2)
        people, r = np.unique(d["who"][eligible], return_inverse=True)
        groups, g = np.unique(d["group"][eligible], return_inverse=True)
        n, k = len(people), len(groups)
        assert n >= 11 and k >= 11
        delta = loss[:, :3] - loss[:, [3]]
        cells = [
            csr_matrix((x, (r, g)), shape=(n, k)) for x in [np.ones(len(r)), *delta.T]
        ]
        rng = np.random.default_rng(seed(f"TP275-panels:{d['name']}:bootstrap:{m}"))
        draws = []
        for _ in range(40):
            check()
            a = rng.multinomial(n, np.full(n, 1 / n), 50)
            b0 = rng.multinomial(k, np.full(k, 1 / k), 50)
            sums = np.column_stack([((c @ b0.T).T * a).sum(axis=1) for c in cells])
            assert np.all(sums[:, 0] > 0)
            draws.append(sums[:, 1:] / sums[:, [0]])
        info = support[eligible, j]
        tail = None
        mask = info[:, 5].astype(bool)
        if mask.any():
            counts = np.bincount(r[mask], minlength=n)
            tail_n = int(np.sum(counts > 0))
            cut = int(np.ceil(0.1 * tail_n))
            values = []
            for arr, sign in [(loss, -1), (recall, 1)]:
                raw = np.stack(
                    [np.bincount(r[mask], weights=x, minlength=n) for x in arr[mask].T],
                    axis=1,
                )
                avg = raw[counts > 0] / counts[counts > 0, None]
                values.append(
                    (np.sort(sign * avg, axis=0)[:cut].mean(0) * sign).tolist()
                )
            tail = {
                "people": tail_n,
                "tailSize": cut,
                "worstDecileLoss": values[0],
                "worstDecileRecall": values[1],
            }
        # A single person may belong to several item-fold histories. Count one
        # copy of each evaluated personal history for the nearest-choice diagnostic.
        first = np.unique(
            np.column_stack((r, d["mf"][eligible])), axis=0, return_index=True
        )[1]
        result.append(
            {
                "history": m,
                "people": n,
                "groups": k,
                "rows": len(loss),
                "loss": loss.mean(0).tolist(),
                "recall": recall.mean(0).tolist(),
                "gain": delta.mean(0).tolist(),
                "interval": np.quantile(
                    np.vstack(draws), [0.025, 0.975], axis=0
                ).tolist(),
                "repeatSupportedRows": int((info[:, 0] > 0).sum()),
                "cycleSupportedRows": int((info[:, 1] > 0).sum()),
                "nearCounts": info[first, 2:4].sum(0).tolist(),
                "reliable": int(info[:, 4].sum()),
                "minority": tail,
            }
        )
    return result


def execute(dest, d, check, protocol):
    from r47_preference import predict

    folder = dest / d["name"]
    folder.mkdir(exist_ok=True)
    n, k = d["valid"].shape
    predictions = np.full((n, 3, 4, k), np.nan)
    support = np.zeros((n, 3, 6), int)
    counts = np.zeros(n, int)
    size = []
    pins = []
    for f, h in product(range(5), repeat=2):
        check()
        path = folder / f"fold-{f}-{h}.npz"
        if not path.exists():
            a = predict(d, f, h, GROUPS, SHOTS, check)
            v.batchwrite(
                path,
                **a,
                scheme=protocol,
                layout=d["info"]["folds"],
                inputs=d["info"]["design"],
            )
        with np.load(path, allow_pickle=False) as z:
            assert (
                z["scheme"].item() == protocol
                and z["layout"].item() == d["info"]["folds"]
            )
            assert z["inputs"].item() == d["info"]["design"]
            idx = z["ix"]
            assert np.array_equal(idx, np.flatnonzero((d["rf"] == f) & (d["mf"] == h)))
            predictions[idx] = z["logits"]
            support[idx] = z["support"]
            counts[idx] += 1
            size.append(int(np.sum(z["modes"] > 0)))
        pins.append(lane.pin(path))
        lane.write(
            dest / "progress.json",
            {"panel": d["name"], "folds": len(pins), "total": 25},
        )
    assert np.all(counts == 1)
    f = folder / "held.npz"
    if not f.exists():
        v.batchwrite(
            f,
            **{
                k: d[k]
                for k in (
                    "valid",
                    "y",
                    "who",
                    "group",
                    "rf",
                    "mf",
                    "rank",
                    "free",
                    "item",
                    "capacity",
                    "repeat",
                )
            },
        )
    with np.load(f, allow_pickle=False) as z:
        assert all(np.array_equal(z[k], d[k]) for k in z.files)
    return {
        "inputs": d["info"],
        "forecasts": pins,
        "labels": lane.pin(f),
        "modeCounts": size,
        "scores": reduce_panel(d, predictions, support, check),
    }


def run(root, plan, check):
    ten = root / "dec28a-b10/components/TP275-panels.json"
    assert lane.pin(ten) == plan["b10"] and plan["phase"] == "crossed"
    meta = lane.read(ten)["result"]
    assert not meta["scored"] and meta["readings"] == plan["prism"]
    assert (
        lane.pin(root / "dec28a-b03/components/TP275-cal.json")
        == plan["b03"]["TP275-cal"]
    )
    dest = root / "panel47"
    dest.mkdir(exist_ok=True)
    old = root.parents[1] / "r46/dec26a"
    panels = []
    for name, source in zip(
        NAMES, (from_dices, from_community, from_prism), strict=True
    ):
        check()
        inputs = source(root, meta, check) if name == "prism" else source(old, check)
        panels.append(prepare(name, inputs))
        del inputs
    layouts = {p["name"]: p["info"] for p in panels}
    file = dest / "layout.json"
    if not file.exists():
        lane.write(file, layouts)
    assert lane.read(file) == layouts
    assert all(
        p["info"]["raters"] == n for p, n in zip(panels[:2], (123, 2877), strict=True)
    )
    assert all(
        np.any((p["rf"] == f) & (p["mf"] == g))
        and np.any((p["rf"] != f) & p["free"][:, g])
        for p in panels
        for f, g in product(range(5), repeat=2)
    )
    output = {}
    for panel in panels:
        answer = execute(dest, panel, check, plan["audit"])
        path = dest / panel["name"] / "summary.json"
        if not path.exists():
            lane.write(path, answer)
        assert lane.read(path) == answer
        output[panel["name"]] = answer
    return {
        "protocol": plan["audit"],
        "layout": lane.pin(file),
        "arms": list(ARMS),
        "panels": output,
        "scaleGate": False,
        "unshrunkR46Comparable": False,
        "trialOpen": False,
    }
