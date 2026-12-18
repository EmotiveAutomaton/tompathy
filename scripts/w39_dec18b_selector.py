"""Choice among actual exposures. Hold the background fixed under every history exchange."""

import hashlib
import json
from collections import defaultdict

import numpy as np
from scipy import sparse as sp
from scipy.optimize import minimize
from scipy.special import log_softmax


def key(s):
    return int(hashlib.sha256(("0:TP215:" + s).encode()).hexdigest()[:16], 16)


def records(w):
    folder = w / "cards/TP215-bind"
    path = folder / "menus.jsonl"
    raw = path.read_bytes()
    assert (
        hashlib.sha256(raw).hexdigest()
        == json.loads((folder / "result.json").read_bytes())["menusPin"]
    )
    rows = [r for line in raw.splitlines() if (r := json.loads(line))["y"] is not None]
    assert len({r["id"] for r in rows}) == len(rows)
    assert all(
        len(r["menu"]) == 5 and r["start"] <= r["open"] <= r["end"] for r in rows
    )
    return rows


def means(x, groups):
    _, ix = np.unique(groups, return_inverse=True)
    return np.bincount(ix, weights=x) / np.bincount(ix)


def ci(v, seed):
    ids = np.random.default_rng(key(seed)).integers(len(v), size=(2000, len(v)))
    return np.quantile(np.mean(v[ids], axis=1), [0.025, 0.975]).tolist()


def study(x, y, train, offset=None):
    # Rows are event x alternatives, with shared weights on their feature differences.
    n, k = x.shape[0] // len(y), len(y)
    a = np.repeat(train, n)
    c = x[a]
    ty = y[train]
    base = np.zeros((k, n)) if offset is None else offset
    fixed = base[train]

    def obj(t):
        z = log_softmax(fixed + (c @ t).reshape(-1, n), axis=1)
        p = np.exp(z)
        ix = (np.arange(len(ty)), ty)
        p[ix] -= 1
        return float(-z[ix].sum() + 5 * t @ t), np.asarray(
            c.T @ p.ravel()
        ).ravel() + 10 * t

    opt = minimize(
        obj,
        np.zeros(c.shape[1]),
        method="L-BFGS-B",
        jac=True,
        options={"maxiter": 350, "ftol": 1e-10},
    )
    if not opt.success:
        raise RuntimeError(opt.message)
    return log_softmax(base + (x @ opt.x).reshape(-1, n), axis=1), opt.x


def gate(g, x, y, tr):
    q, _ = study(
        np.stack([np.zeros_like(g), g], axis=1).reshape(len(y) * 2, -1),
        (y > 0).astype(int),
        tr,
    )
    z, _ = study(x, np.maximum(0, y - 1), tr & (y > 0))
    return np.column_stack([q[:, 0], q[:, 1, None] + z])


def features(rows):
    from sklearn.feature_extraction.text import HashingVectorizer

    ordinary = []
    opts = []
    texts = []
    for r in rows:
        prefix = set(r["prefix"].casefold().split())
        tail = []
        for option in r["menu"]:
            words = set(option.casefold().split())
            tail.append(
                [
                    len(option) / 200,
                    len(prefix & words) / max(1, len(words)),
                    float(option.endswith("?")),
                    float(option.endswith(".")),
                ]
            )
            texts.append(option)
        ordinary.append(
            [
                1,
                int(r["genre"] == "creative"),
                int(r["requested"]),
                np.log1p((r["open"] - r["start"]) / 1000) / 6,
                len(r["prefix"]) / 512,
                *np.mean(tail, axis=0),
            ]
        )
        opts.append(tail)
    opt = np.asarray(opts)
    g = np.asarray(ordinary)
    opt = np.concatenate([np.tile(np.eye(5), (len(g), 1, 1)), opt], axis=2)
    hashed = [
        HashingVectorizer(
            analyzer=a, ngram_range=bound, n_features=1024, lowercase=True
        ).transform(texts)
        for a, bound in [("word", (1, 2)), ("char", (3, 4))]
    ]
    dense = opt.reshape(len(g) * 5, -1)
    return g, dense, sp.hstack([dense, *hashed], format="csr")


def context(rows):
    history = defaultdict(list)
    for i, r in enumerate(rows):
        history[r["user"]].append(i)
    first = {}
    ids = np.full(len(rows), -1)
    prior = np.zeros((len(rows), 6))
    last = np.zeros_like(prior)
    for u, seq in history.items():
        seq.sort(key=lambda i: (rows[i]["open"], rows[i]["id"]))
        h = rows[seq[0]]
        for i in seq:
            r = rows[i]
            old = [j for j in seq if rows[j]["end"] < r["start"]]
            if not old:
                continue
            last[i, rows[old[-1]]["y"]] = 1
            prior[i] = np.bincount([rows[j]["y"] for j in old], minlength=6) / len(old)
            if h["end"] < r["start"]:
                first.setdefault(u, (h["genre"], h["end"], h["y"], r["start"]))
                ids[i] = h["y"]
    return first, ids, prior, last


def history_matrix(h):
    return (h[:, None, :, None] * np.eye(6)[None, :, None, :]).reshape(len(h) * 6, 36)


def loss(z, y):
    return -z[np.arange(len(y)), y]


def contrast(l, r, u, task, seed):
    a = means(l - r, u)
    t = means(l - r, task)
    ids = sorted(set(u), key=lambda s: key("half:" + s))
    halves = [
        float(means(l[m] - r[m], u[m]).mean())
        for m in (np.isin(u, ids[::2]), np.isin(u, ids[1::2]))
    ]
    return {
        "people": len(a),
        "tasks": len(t),
        "gain": float(a.mean()),
        "interval": ci(a, seed),
        "taskGain": float(t.mean()),
        "taskInterval": ci(t, seed + "task"),
        "halves": halves,
    }


def matched(first, users, rng):
    mapping = {u: u for u in users}
    for _ in range(5):
        seq = list(rng.permutation(users))
        for i in range(0, len(seq) - 1, 2):
            a, b = seq[i : i + 2]
            x, y = mapping[a], mapping[b]
            if (
                first[a][0] == first[y][0]
                and first[y][1] < first[a][3]
                and first[x][1] < first[b][3]
            ):
                mapping[a], mapping[b] = y, x
    assert set(mapping.values()) == set(users)
    return mapping


def compare(rows, dest, check):
    y = np.array([r["y"] for r in rows])
    u = np.array([r["user"] for r in rows])
    task = np.array([r["task"] for r in rows])
    tr, dev, te = [
        np.array([r["fold"] == f for r in rows])
        for f in ("train", "calibration", "test")
    ]
    req = np.array([r["requested"] for r in rows])
    assert all(not set(u[m]) & set(u[~m]) for m in [tr, te, dev])
    first, ids, prior, last = context(rows)
    focal = np.eye(7)[ids, :6]
    g, x, cheap = features(rows)
    hot = np.eye(6)
    flat = np.concatenate(
        [
            (g[:, None, :, None] * hot[None, :, None, :]).reshape(len(y), 6, -1),
            np.pad(x.reshape(len(y), 5, -1), ((0, 0), (1, 0), (0, 0))),
        ],
        axis=2,
    ).reshape(len(y) * 6, -1)

    def fit(train):
        f = np.bincount(y[train], minlength=6) + 1
        z = {"frequency": np.tile(np.log(f / f.sum()), (len(y), 1))}
        z["flat"] = study(flat, y, train)[0]
        check()
        z["twoPart"] = gate(g, x, y, train)
        z["hashed"] = gate(g, cheap, y, train)
        best = min(z, key=lambda k: means(loss(z[k], y)[dev], u[dev]).mean())
        for k, h in [("latest", last), ("earlier", prior), ("own", focal)]:
            z[k], coef = study(history_matrix(h), y, train, z[best])
        return z, best, coef.reshape(6, 6)

    z, best, coef = fit(tr)
    pool = sorted(set(u[te]) & set(first))
    test = np.where(te)[0]
    base = z[best][te].copy()

    def moved(mapping):
        idx = np.array([first[mapping[u[i]]][2] if ids[i] >= 0 else 6 for i in test])
        return log_softmax(base + np.vstack([coef, np.zeros(6)])[idx], axis=1)

    assert np.allclose(moved({a: a for a in pool}), z["own"][te], atol=1e-10)
    donor = matched(first, pool, np.random.default_rng(key("donor")))
    # Donor calculation is a held-person sensitivity only.
    z["donor"] = z[best].copy()
    z["donor"][te] = moved(donor)
    lines = []
    saved = {}
    per = {}
    for name, v in z.items():
        assert np.allclose(np.exp(v).sum(1), 1)
        take = y > 0
        gate_loss = -np.where(take, np.logaddexp.reduce(v[:, 1:], axis=1), v[:, 0])
        L = loss(v, y)
        cond = L - gate_loss
        saved[name] = L[te]
        per[name] = means(L[te], u[te])
        for sub, m in [
            ("all", te),
            ("requested", te & req),
            ("prior", te & (ids >= 0)),
        ]:
            a = m & take
            lines.append(
                [
                    name,
                    sub,
                    int(m.sum()),
                    int(a.sum()),
                    float(means(L[m], u[m]).mean()),
                    float(means(gate_loss[m], u[m]).mean()),
                    float(means(cond[a], u[a]).mean()),
                    float((v[m].argmax(1) == y[m]).mean()),
                ]
            )
    path = dest / "paired.npz"
    np.savez(
        path,
        **per,
        **{"rows_" + k: v for k, v in saved.items()},
        task=task[te],
        person=u[te],
        id=np.array([r["id"] for r in rows])[te],
    )
    with np.load(path, allow_pickle=False) as data:
        comp = contrast(
            data["rows_" + best],
            data["rows_own"],
            data["person"],
            data["task"],
            "paired",
        )
        assert np.allclose(per[best] - per["own"], data[best] - data["own"])
        comp["flatVsGate"] = contrast(
            data["rows_flat"],
            data["rows_twoPart"],
            data["person"],
            data["task"],
            "flat",
        )
    passes = 0
    changed = []
    gains = []
    for j in range(200):
        if j % 20 == 0:
            check()
        m = matched(first, pool, np.random.default_rng(key("shuffle" + str(j))))
        changed.append(sum(i != a for i, a in m.items()))
        a = means(saved[best] - loss(moved(m), y[te]), u[te])
        gains.append(float(a.mean()))
        if a.mean() >= 0.005 and ci(a, "shufCI" + str(j))[0] > 0:
            passes += 1
    from scipy.stats import binomtest

    bound = binomtest(passes, 200).proportion_ci()
    assert np.array_equal(base, z[best][te])
    group = np.array([key("hold:" + k) % 5 == 0 for k in task])
    other = te & group
    cross = None
    if other.any() and len(set(u[other])) >= 2 and (tr & ~group).any():
        zz, k, _ = fit(tr & ~group)
        cross = dict(
            rival=k,
            n=int(other.sum()),
            **contrast(
                loss(zz[k], y)[other],
                loss(zz["own"], y)[other],
                u[other],
                task[other],
                "cross",
            ),
        )
    return {
        "columns": [
            "model",
            "panel",
            "menus",
            "chosen",
            "writer nats",
            "gate nats",
            "conditional nats",
            "row accuracy",
        ],
        "rows": lines,
        "rival": best,
        "paired": comp,
        "cross": cross,
        "eligible": len(y),
        "testWriters": len(set(u[te])),
        "tasksShared": len(set(task[tr]) & set(task[te])),
        "adapted": len(pool),
        "shuffles": {
            "clear": passes,
            "void": passes >= 21,
            "count": 200,
            "rateInterval": list(bound),
            "swappedRange": [min(changed), max(changed)],
            "meanGain": float(np.mean(gains)),
        },
        "vectorsPin": hashlib.sha256(path.read_bytes()).hexdigest(),
        "limits": "Previously exposed people. No detector qualification. Hashed features are a cheap comparator only. Frozen and learned control arms are separate.",
    }


def retain(rows):
    out = []
    for g in ("all", "accept", "edit"):
        src = [r for r in rows if r["y"] and (g == "all" or r["status"] == g)]
        for t in ("5", "20", "50", "end"):
            x = np.array([r["retention"][t] for r in src if t in r["retention"]])
            n = len(src)
            miss = n - len(x)
            assert np.all((x >= 0) & (x <= 1))
            out.append(
                [
                    g,
                    t,
                    n,
                    len(x),
                    miss,
                    int((x == 0).sum()),
                    int(((x > 0) & (x < 1)).sum()),
                    float(x.mean()),
                    float((x < 1).mean()),
                    float(x.sum() / n),
                    float((x.sum() + miss) / n),
                ]
            )
    return {
        "columns": [
            "outcome",
            "operations",
            "chosen",
            "seen",
            "censored",
            "zero",
            "partial",
            "mean left",
            "any loss",
            "minimum",
            "maximum",
        ],
        "rows": out,
        "ordered": True,
    }


def run(w, name, dest, check):
    if name.startswith("TP214"):
        raise ValueError("Requires verified PRISM staging and chronological audit")
    rows = records(w)
    check()
    if name == "TP215-retain":
        return retain(rows)
    if name == "TP215-six":
        return compare(rows, dest, check)
    raise ValueError(name)
