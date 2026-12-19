"""B-only Arena study. A single ballot is attached to a whole dialogue."""

import csv
import hashlib
import json
import os
import re
import time
import zlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from scipy import sparse as sp
from scipy.optimize import minimize
from scipy.special import expit
from w39_dec19c import ARENA, artifact, digest
from w39_dec19c_checks import gibbs

DRAWS = ["week41/inputs/arena-expanded", "week42/inputs/arena-second"]
ORDERS = [
    "4bc7b8f484efcea6b61c4a2f68314b48facb09d293f1d9bba94c6be354fa26b5",
    "700f693427f05fceb5fe5948eca279224b29b47e33c24af75705918e771dec82",
]
FIN = [
    "jobs/Q84/to-5000/B-r42_finished",
    "jobs/Q84/to-20000/B-r42_finished",
    "jobs/Q90/B-r42_finished",
]
WIDTH = 4096
STYLE = 10


def binding(w, check):
    from w39_week41_battles import MARKER, sequence

    a = Path(ARENA)
    assert lane.pin(a / "STAGED.json") == MARKER
    meta = lane.read(a / "STAGED.json")
    src = next(x["sha256"] for x in meta["files"] if x["path"] == "train.csv")
    assert lane.pin(a / "train.csv") == src
    rows = []
    for p, order in zip(DRAWS, ORDERS, strict=True):
        f = w / p / "blind.jsonl"
        m = lane.read(w / p / "source.json")
        assert m["payloadPin"] == lane.pin(f) and m["sourceTablePin"] == src
        with f.open("rb") as stream:
            part = list(map(json.loads, stream))
        assert (
            len(part) == 20000
            and hashlib.sha256("\n".join(r["id"] for r in part).encode()).hexdigest()
            == order
            == m["orderPin"]
        )
        rows.extend(part)
    assert [r["id"] for r in rows] == sorted({r["id"] for r in rows})
    sides = [r["id"] + "-" + s for r in rows for s in ("a", "b")]
    marks = []
    for p in FIN:
        f = w / p / "rows.jsonl"
        done = lane.read(w / p / "done.json")
        assert done["rowsPin"] == lane.pin(f) and done["protocolPin"] == lane.pin(
            w / p / "protocol.json"
        )
        with f.open("rb") as stream:
            for j, r in enumerate(map(json.loads, stream)):
                assert (
                    r["index"] == j
                    and r["binding"] == done["protocolPin"]
                    and r["id"] == sides[len(marks)]
                )
                v = r["values"]
                assert v is None or v in ({"finished": "yes"}, {"finished": "no"})
                marks.append(None if v is None else int(v["finished"] == "yes"))
    assert len(marks) == 80000
    csv.field_size_limit(16 * 1024 * 1024)
    lookup = {r["id"]: i for i, r in enumerate(rows)}
    found = set()
    with (a / "train.csv").open(encoding="utf-8-sig", newline="") as stream:
        for j, row in enumerate(csv.DictReader(stream)):
            if j % 512 == 0:
                check()
            key = hashlib.sha256(("R41:TP146:41:" + row["id"]).encode()).hexdigest()
            if key not in lookup:
                continue
            i = lookup[key]
            assert i not in found
            found.add(i)
            r = rows[i]
            v = [
                int(row[k]) for k in ("winner_model_a", "winner_model_b", "winner_tie")
            ]
            assert sorted(v) == [0, 0, 1]
            r.update(y=-1 if v[2] else v[0], finish=marks[2 * i : 2 * i + 2], turns=0)
            ask, left, right = [
                sequence(row[k]) for k in ("prompt", "response_a", "response_b")
            ]
            if (
                not ask
                or not left
                or not right
                or len(ask) != len(left)
                or len(ask) != len(right)
            ):
                assert not r["a"] and not r["b"]
                continue
            for k, x in [("a", left), ("b", right)]:
                assert r[k] == "\n\n".join(
                    "ASKER:\n" + q + "\nANSWER:\n" + s
                    for q, s in zip(ask, x, strict=True)
                )
                r[k] = "\n\n".join(x)
            r["turns"] = len(ask)
            r["prompt"] = "\n\n".join(ask)
    assert len(found) == 40000
    return rows


def normalize(s):
    return " ".join(re.findall(r"\w+", re.sub(r"\d+", "0", s.casefold()))[:32])


def side(prompt, answer, finished):
    s = answer.casefold()
    words = re.findall(r"\w+", s)
    ctx = set(re.findall(r"\w+", prompt.casefold()))
    style = np.array(
        [
            np.log1p(len(s)) / 8,
            np.log1p(len(words)) / 6,
            np.log1p(s.count("\n")) / 4,
            min(5, s.count("?")) / 5,
            min(5, s.count("!")) / 5,
            float(chr(96) * 3 in s),
            float("**" in s),
            float(s.startswith(("i cannot", "i can't", "sorry"))),
            0.5 if finished is None else finished,
            float(finished is None),
        ]
    )
    tokens = words[:512]
    raw = s[:2048].encode()

    def counts(keys):
        h = np.fromiter((zlib.crc32(k) for k in keys), dtype=np.uint32)
        col, count = np.unique(h % WIDTH, return_counts=True)
        return col.astype(int), count / max(1.0, np.linalg.norm(count))

    k, v = counts(w.encode() for w in tokens)
    l, u = counts(raw[i : i + 3] for i in range(len(raw) - 2))
    j, b = counts(w.encode() for w in tokens if w in ctx)
    prompt_features = [
        np.log1p(len(prompt)) / 7,
        float("?" in prompt),
        float(any(t in ctx for t in ["code", "python", "function"])),
        float("explain" in ctx),
    ]
    d = np.r_[style, np.outer(prompt_features, style).ravel()]
    return np.r_[
        np.arange(len(d)), len(d) + k, len(d) + WIDTH + l, len(d) + 2 * WIDTH + j
    ], np.r_[d, v, u, b]


def matrix(rows):
    indices = []
    values = []
    indptr = [0]
    meta = []
    for r in rows:
        prompt = r["prompt"]
        for x, z in zip(["a", "b"], r["finish"], strict=True):
            ix, v = side(prompt, r[x], z)
            indices.append(ix)
            values.append(v)
            indptr.append(indptr[-1] + len(ix))
        meta.append(
            [
                r["y"],
                r["turns"],
                int(r["a"].strip() == r["b"].strip()),
                int(digest(["dec19c", normalize(prompt)])[:14], 16),
                int(max(len(r["a"]), len(r["b"])) > 2048),
                int(None in r["finish"]),
            ]
        )
    x = sp.csr_matrix(
        (np.concatenate(values), np.concatenate(indices), np.asarray(indptr)),
        shape=(2 * len(rows), 50 + 3 * WIDTH),
    )
    return x[::2] - x[1::2], np.asarray(meta, dtype=np.int64)


def savepart(p, x, m):
    tmp = p.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        np.savez(stream, v=x.data, i=x.indices, d=x.indptr, m=m, s=x.shape)
    os.replace(tmp, p)
    y, t = loadpart(p)
    assert (x != y).nnz == 0 and np.array_equal(m, t)
    return lane.pin(p)


def loadpart(p):
    with np.load(p, allow_pickle=False) as z:
        return sp.csr_matrix((z["v"], z["i"], z["d"]), shape=tuple(z["s"])), z["m"]


def build(w, dest, check):
    import resource

    start = time.monotonic()
    rows = binding(w, check)
    bound = time.monotonic() - start
    trials = []
    for i in range(3):
        tic = time.monotonic()
        x, m = matrix(rows[i * 128 : i * 128 + 128])
        savepart(dest / f"pilot{i}.npz", x, m)
        trials.append(time.monotonic() - tic)
    parts = []
    for i in range(0, len(rows), 500):
        check()
        p = dest / f"part-{i}.npz"
        group = rows[i : i + 500]

        def extract(p=p, group=group):
            tic = time.monotonic()
            x, m = matrix(group)
            return [savepart(p, x, m), time.monotonic() - tic, p.stat().st_size]

        info = artifact(p.with_suffix(".json"), digest(["v1", group]), extract)
        assert lane.pin(p) == info[0]
        parts.append(info)
        lane.write(dest / "progress.json", {"rows": i + 500, "at": lane.now()})
    lane.write(dest / "parts.json", parts)
    totals = []
    for panel in [rows[:20000], rows[20000:]]:
        totals.append(
            [
                len(panel),
                sum(r["y"] >= 0 for r in panel),
                sum(r["y"] < 0 for r in panel),
                sum(not r["turns"] for r in panel),
                sum(r["turns"] > 1 for r in panel),
                sum(
                    bool(r["turns"]) and r["a"].strip() == r["b"].strip() for r in panel
                ),
            ]
        )
    return {
        "columns": [
            "ballots",
            "decisive",
            "ties",
            "unusable",
            "multi",
            "identical usable",
        ],
        "rows": totals,
        "source": ORDERS,
        "manifest": lane.pin(dest / "parts.json"),
        "pilot": trials,
        "bindSeconds": bound,
        "bytes": sum(a[2] for a in parts),
        "peakRSSKiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


def design(w, check):
    d = w / "cards/TP228-arena"
    assert lane.pin(d / "parts.json") == lane.read(d / "result.json")["manifest"]
    arrays = []
    for i, v in enumerate(lane.read(d / "parts.json")):
        check()
        p = d / f"part-{i * 500}.npz"
        assert lane.pin(p) == v[0]
        arrays.append(loadpart(p))
    return sp.vstack([x for x, _ in arrays], format="csr"), np.vstack(
        [m for _, m in arrays]
    )


def train(x, t, y, lam, check):
    a = x[t]
    b = y[t]

    def fg(c):
        z = a @ c
        return float((np.logaddexp(0, z) - b * z).sum() + 0.5 * lam * (c @ c)), a.T @ (
            expit(z) - b
        ) + lam * c

    opt = minimize(
        fg,
        np.zeros(x.shape[1]),
        method="L-BFGS-B",
        jac=True,
        options={"maxiter": 400, "ftol": 1e-9},
        callback=lambda v: check(),
    )
    if not opt.success:
        raise RuntimeError(opt.message)
    return opt.x


def loss(y, z):
    return np.logaddexp(0, z) - y * z


def paired(values, g):
    _, ix = np.unique(g, return_inverse=True)
    total = np.bincount(ix, weights=values)
    sizes = np.bincount(ix)
    rng = np.random.default_rng(19228)
    boot = []
    for _ in range(40):
        ids = rng.integers(len(total), size=(50, len(total)))
        boot.extend(total[ids].sum(1) / sizes[ids].sum(1))
    return [float(values.mean()), *np.quantile(boot, [0.025, 0.975]).tolist()]


def splits(m):
    y, n, same, g, _, _ = m.T
    ok = (n > 0) & (same == 0) & (y >= 0)
    first = np.arange(len(m)) < 20000
    k = g % 10
    yield "draw", ok & first & (k < 8), ok & first & (k >= 8), ok & ~first
    yield "pooled", ok & (k < 6), ok & (k >= 6) & (k < 8), ok & (k >= 8)


def vote(w, dest, check):
    x, m = design(w, check)
    y, n, same, g, long, missing = m.T
    table = []
    by = []
    files = {}
    for kind, tr, dev, te in splits(m):
        if kind == "pooled":
            assert not set(g[tr]) & set(g[te])
        results = []
        scores = []
        for mode, sub in [
            ("style", x[:, :STYLE]),
            (
                "pooled",
                sp.hstack((x[:, :STYLE], x[:, 50 : 50 + WIDTH * 2]), format="csr"),
            ),
            ("context", x),
        ]:
            check()
            trials = []
            for lam in [1.0, 10.0, 100.0]:
                path = dest / f"{kind}-{mode}-{lam}.json"

                def fit(sub=sub, tr=tr, lam=lam):
                    tic = time.monotonic()
                    c = train(sub, tr, y, lam, check)
                    return {"seconds": time.monotonic() - tic, "weights": c.tolist()}

                coef = np.array(
                    artifact(path, digest([ORDERS, kind, mode, lam, 1]), fit)["weights"]
                )
                z = sub @ coef
                for scale in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]:
                    trials.append(
                        (
                            float(loss(y[dev], z[dev] * scale).mean()),
                            lam,
                            scale,
                            coef * scale,
                        )
                    )
            val, lam, scale, c = min(trials, key=lambda r: r[0])
            z = sub @ c
            L = loss(y[te], z[te])
            results.append((val, L))
            scores.append(z)
            files[kind + mode] = c
            table.append(
                [
                    kind,
                    mode,
                    int(tr.sum()),
                    int(dev.sum()),
                    int(te.sum()),
                    val,
                    float(L.mean()),
                    float(np.mean((z[te] > 0) == y[te])),
                    lam,
                    scale,
                ]
            )
            lane.write(
                dest / "progress.json", {"arm": kind, "model": mode, "at": lane.now()}
            )
        rival = int(np.argmin([r[0] for r in results[:2]]))
        D = results[rival][1] - results[-1][1]
        for label, q in [
            ("all", n > 0),
            ("single", n == 1),
            ("multi", n > 1),
            ("long", long == 1),
            ("unseen group", ~np.isin(g, g[tr | dev])),
        ]:
            use = q[te]
            if use.sum() > 10:
                by.append(
                    [kind, label, rival, int(use.sum()), *paired(D[use], g[te][use])]
                )
        files[kind + "scores"] = np.column_stack(scores)
        eligible = n > 0
        ti = eligible & (
            (np.arange(len(m)) < 20000) & (g % 10 < 8) if kind == "draw" else g % 10 < 6
        )
        tt = eligible & (
            (np.arange(len(m)) >= 20000) if kind == "draw" else g % 10 >= 8
        )
        tie = (y < 0).astype(int)
        d = sp.csr_matrix(np.c_[np.ones(len(y)), np.abs(x[:, :STYLE].toarray()), same])
        c = train(d, ti, tie, 10.0, check)
        tv = loss(tie[tt], d[tt] @ c) + np.where(
            tie[tt], 0, loss(y[tt], scores[-1][tt])
        )
        files[kind + "tie"] = c
        table.append(
            [
                kind,
                "three-way",
                int(ti.sum()),
                0,
                int(tt.sum()),
                None,
                float(tv.mean()),
                None,
                10.0,
                1.0,
            ]
        )
    out = dest / "weights.npz"
    np.savez(out, **files)
    with np.load(out, allow_pickle=False) as z:
        assert all(np.array_equal(z[k], v) for k, v in files.items())
    return {
        "rows": table,
        "columns": [
            "split",
            "model",
            "train",
            "dev",
            "test",
            "dev nats",
            "test nats",
            "accuracy",
            "penalty",
            "scale",
        ],
        "paired": by,
        "weights": lane.pin(out),
        "missingFinish": int(missing.sum()),
        "sideAWins": int((y == 1).sum()),
        "clipped": int(long.sum()),
    }


def ppo(r, train_ix, dev_ix, tau, seed, rate, clip, check):
    # Shared action head on a frozen pair reward. One transition per supported pair.
    rng = np.random.default_rng(seed)
    theta = 0.0
    best = -np.inf
    stale = 0
    best_t = 0.0
    m = v = 0.0

    def utility(x, z):
        p = expit(z * x)
        return np.mean(x * p - tau * (np.log(2) - np.logaddexp(0, z * x) + z * x * p))

    for step in range(1, 2001):
        x = r[rng.choice(train_ix, 128)]
        old = expit(theta * x)
        a = (rng.random(len(x)) < old).astype(float)
        adv = (a - old) * x * (1.0 - tau * theta)
        for epoch in range(4):
            p = expit(theta * x)
            ratio = np.where(a, p, 1 - p) / np.maximum(
                np.where(a, old, 1 - old), 1.0e-16
            )
            mask = np.where(adv >= 0, ratio <= 1 + clip, ratio >= 1 - clip)
            grad = np.mean(adv * ratio * mask * (a - p) * x)
            m = 0.9 * m + 0.1 * grad
            v = 0.999 * v + 0.001 * grad**2
            tick = 4 * (step - 1) + epoch + 1
            theta += (
                rate * m / (1 - 0.9**tick) / (np.sqrt(v / (1 - 0.999**tick)) + 1.0e-8)
            )
        if step % 100 == 0:
            check()
            val = utility(r[dev_ix], theta)
            stale = stale + 1 if val - best < 0.001 else 0
            if val > best:
                best = val
                best_t = theta
            if stale >= 5:
                break
    return [float(best), float(best_t), step, rate, clip]


def optimizer(w, dest, check):
    from scipy.optimize import minimize_scalar

    p = w / "cards/TP228-votes/weights.npz"
    assert lane.pin(p) == lane.read(p.with_name("result.json"))["weights"]
    with np.load(p, allow_pickle=False) as z:
        r = z["drawscores"][:, -1]
    _, m = design(w, check)
    _, tr, dev, te = next(splits(m))
    y = m[:, 0]
    table = []
    for tau in [0.05, 0.1, 0.25]:
        rt = r[te]
        pair = np.c_[rt, np.zeros(len(rt))]
        exact = gibbs([0.5, 0.5], pair, tau)[:, 0]

        def measure(q, rt=rt, tau=tau):
            ent = -np.mean(
                q * np.log(q.clip(1.0e-250)) + (1 - q) * np.log((1 - q).clip(1.0e-250))
            )
            kl = np.log(2) - ent
            return [
                float(kl),
                float(ent),
                float(np.mean(rt * q) - tau * kl),
                float(np.mean(np.where(y[te], q, 1 - q))),
            ]

        ref = measure(exact)
        table.append([tau, "exact", -1, *ref, 0.0])
        for beta in [0.05, 0.1, 0.25]:
            z = minimize_scalar(
                lambda a, beta=beta: float(loss(y[tr], r[tr] * a * beta).mean()),
                bounds=(-50, 50),
                method="bounded",
            )
            assert z.success
            table.append([tau, "DPO " + str(beta), -1, *measure(expit(z.x * rt)), None])
        for seed in range(8):
            check()

            def fit(t=tau, i=seed):
                return max(
                    [
                        ppo(
                            r,
                            np.flatnonzero(tr),
                            np.flatnonzero(dev),
                            t,
                            192280 + i,
                            lr,
                            cp,
                            check,
                        )
                        for lr in [0.0001, 0.001]
                        for cp in [0.1, 0.2]
                    ],
                    key=lambda v: v[0],
                )

            out = artifact(
                dest / f"fit-{tau}-{seed}.json", digest([lane.pin(p), seed, tau]), fit
            )
            stats = measure(expit(rt * out[1]))
            gap = ref[2] - stats[2]
            assert gap >= -1e-10
            table.append([tau, "PPO", seed, *stats, gap])
            lane.write(
                dest / "progress.json", {"tau": tau, "seed": seed, "at": lane.now()}
            )
    return {
        "columns": [
            "tau",
            "policy",
            "seed",
            "KL",
            "entropy",
            "utility",
            "vote match",
            "gap",
        ],
        "rows": table,
        "contrast": "diagnostic only pending known-world parity",
        "cases": int(te.sum()),
    }


def run(w, name, dest, check):
    return {"TP228-arena": build, "TP228-votes": vote, "TP228-optimizer": optimizer}[
        name
    ](w, dest, check)
