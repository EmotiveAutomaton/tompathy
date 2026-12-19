"""Symmetric tie scoring and transfer between dialogue lengths on frozen Spark panels."""

import time
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from scipy import sparse
from w39_dec19c import RUNTIME, TIES, TURN_TRANSFER, artifact, digest
from w39_dec19c_ablation import fit, flip
from w39_dec19c_omission import compare, masks
from w39_dec19c_policy import STYLE, WIDTH, design, loss
from w39_dec19c_policy import splits as decisive


def transfer_slots(m, name):
    assert name in TURN_TRANSFER
    learn = (m[:, 1] == 1) if name == TURN_TRANSFER[0] else (m[:, 1] > 1)
    for kind, tr, dev, te in decisive(m):
        yield kind, tr & learn, dev & learn, te & ~learn


def transfer_blocks(x):
    x = x.tocsr()
    assert x.shape[1] == 50 + WIDTH * 3
    return (
        sparse.hstack((x[:, :STYLE], x[:, 50 : 50 + 2 * WIDTH]), format="csr"),
        sparse.hstack((x[:, STYLE:50], x[:, 50 + 2 * WIDTH :]), format="csr"),
    )


def splits(m):
    _, n, _, g, _, _ = m.T
    eligible = n > 0
    first = np.arange(len(m)) < 20000
    k = g % 10
    yield (
        "draw",
        eligible & first & (k < 8),
        eligible & first & (k >= 8),
        eligible & ~first,
    )
    yield (
        "pooled",
        eligible & (k < 6),
        eligible & (k >= 6) & (k < 8),
        eligible & (k >= 8),
    )


def blocks(x, m, name):
    assert name in TIES and x.shape == (len(m), 50 + 3 * WIDTH)
    # Every feature is invariant to switching answers. No signed preference score.
    a = abs(x).tocsr()
    style = sparse.csr_matrix(np.c_[np.ones(len(m)), a[:, :STYLE].toarray(), m[:, 2]])
    pieces = {
        "words": a[:, 50 : 50 + WIDTH],
        "grams": a[:, 50 + WIDTH : 50 + 2 * WIDTH],
        "products": a[:, 10:50],
        "overlap": a[:, 50 + 2 * WIDTH :],
    }
    fixed, extra = TIES[name]
    assert not set(fixed) & set(extra)
    base = sparse.hstack([style, *[pieces[k] for k in fixed]], format="csr")
    focal = sparse.hstack([pieces[k] for k in extra], format="csr")
    return base, focal


def strata(m, slots):
    # A donor has exactly the same pattern of occurrences, even for prompts spanning draws.
    tr, dev, te = slots
    active = np.flatnonzero(tr | dev | te)
    assert (tr.astype(int) + dev + te <= 1).all()
    split = dev.astype(int) + 2 * te
    code = ((split * 2 + (np.arange(len(m)) >= 20000)) * 2 + m[:, 2]) * 2 + (
        m[:, 1] > 1
    )
    groups = m[:, 3]
    active = active[np.lexsort((active, code[active], groups[active]))]
    parts = np.split(active, np.flatnonzero(np.diff(groups[active])) + 1)
    bins = defaultdict(list)
    for ids in parts:
        bins[tuple(code[ids])].append(ids)
    return [np.stack(rows) for rows in bins.values() if len(rows) > 1]


def shuffle(n, bins, seed):
    rng = np.random.default_rng(seed)
    ix = np.arange(n)
    for b in bins:
        ix[b] = b[rng.permutation(len(b))]
    return ix


def fixture():
    n = 120
    g = np.arange(n) % 30
    m = np.c_[g % 3 - 1, np.arange(n) // 60 + 1, g % 4 == 0, g, np.zeros((n, 2), int)]
    x = sparse.random(
        n, 50 + 3 * WIDTH, density=0.003, format="csr", random_state=19228
    )
    specs = set()
    for k in TIES:
        blocks1 = blocks(x, m, k)
        blocks2 = blocks(-x, m, k)
        assert all((a != b).nnz == 0 for a, b in zip(blocks1, blocks2, strict=True))
        specs.add(TIES[k])
    assert len(specs) == len(TIES)
    lex, ctx = transfer_blocks(x)
    assert (
        lex.nnz + ctx.nnz == x.nnz
        and lex.shape[1] == 10 + 2 * WIDTH
        and ctx.shape[1] == 40 + WIDTH
    )
    for name in TURN_TRANSFER:
        for _, tr, dev, te in transfer_slots(m, name):
            assert not set(m[tr | dev, 1]) & set(m[te, 1])
            assert (m[tr | dev | te, 0] >= 0).all() and not m[tr | dev | te, 2].any()
    for _, tr, dev, te in splits(m):
        bins = strata(m, (tr, dev, te))
        ix = shuffle(n, bins, 421)
        assert sorted(ix) == list(range(n)) and (ix != np.arange(n)).any()
        for v in (tr, dev, te, m[:, 1], m[:, 2]):
            np.testing.assert_array_equal(v[ix], v)
        assert np.all(g[ix].reshape(4, 30) == g[ix][:30])
        assert len(set(g[ix][:30])) == 30
    return True


def run(w, name, dest, check):
    assert fixture()
    started = time.monotonic()
    path = w / "cards/TP228-votes/weights.npz"
    parent = lane.read(path.with_name("result.json"))
    assert lane.pin(path) == parent["weights"]
    x, m = design(w, check)
    assert len(m) == 40000
    tie = name in TIES
    base, focal = blocks(x, m, name) if tie else transfer_blocks(x)
    del x
    y = (m[:, 0] < 0).astype(int) if tie else m[:, 0]
    g = m[:, 3]
    table = []
    details = {}
    for kind, tr, dev, te in splits(m) if tie else transfer_slots(m, name):
        slots = tr, dev, te
        assert all(len(np.unique(g[q])) >= 11 for q in slots)
        b = strata(m, slots) if tie else []
        movable = np.zeros(len(y), bool)
        for part in b:
            movable[part] = True
        if not tie:
            movable = tr | dev | te
            assert not set(m[tr | dev, 1]) & set(m[te, 1])
        assert all(np.sum(movable & keep) >= 0.5 * keep.sum() for keep in slots)
        if kind == "pooled":
            assert not set(g[te]) & set(g[tr | dev])
        # Restore the original mixed-length comparison before changing the training domain.
        with np.load(path, allow_pickle=False) as z:
            if tie:
                logit = base[te, :12] @ z[kind + "tie"]
                conditional = loss(m[te, 0], z[kind + "scores"][te, -1])
                old = loss(y[te], logit) + np.where(y[te], 0, conditional)
                model = "three-way"
                extra = {"threeWay": float(old.mean()), "tieRate": float(y[te].mean())}
            else:
                prior = next(p for key, _, _, p in decisive(m) if key == kind)
                scores = z[kind + "scores"][:, -1]
                old = loss(y[prior], scores[prior])
                model = "context"
                extra = {
                    "originalTestNats": float(old.mean()),
                    "mixedTrainingOnTargetNats": float(loss(y[te], scores[te]).mean()),
                }
        ref = next(r for r in parent["rows"] if r[:2] == [kind, model])
        assert len(old) == ref[4] and abs(old.mean() - ref[6]) < 1.0e-10
        use = masks(m, tr, dev, te)
        for label, q in (
            [("distinct", m[:, 2] == 0), ("identical", m[:, 2] == 1)] if tie else []
        ):
            if len(np.unique(g[te & q])) >= 11:
                use.append((label, te & q))
        stamp = [name, lane.pin(__file__), parent["weights"], kind]

        def estimate(design, tr=tr, dev=dev, te=te):
            t = time.monotonic()
            value, lam, scale, pred = fit(design, y, tr, dev, check)
            return {
                "dev": value,
                "lambda": lam,
                "scale": scale,
                "logits": pred[te].tolist(),
                "seconds": time.monotonic() - t,
            }

        f = dest / f"{kind}-rival.json"
        rival = artifact(f, digest(stamp + ["rival"]), lambda: estimate(base))
        left = np.zeros(len(m))
        left[te] = loss(y[te], np.array(rival["logits"]))

        def measure(j, b=b, te=te, left=left, use=use, estimate=estimate):
            tic = time.monotonic()
            if j == -4:
                block = focal
            elif tie:
                block = focal[shuffle(len(y), b, 19228500 + j)]
            else:
                block = flip(focal, g, 19228700 + j)
            v = estimate(sparse.hstack([base, block], format="csr"))
            right = np.zeros(len(y))
            right[te] = loss(y[te], np.array(v.pop("logits")))
            v["gains"] = compare(y, g, left, right, use if j == -4 else use[:1])
            v["seconds"] = time.monotonic() - tic
            return v

        pilots = []
        saved = []
        passed = 0
        for j in (-3, -2, -1, -4, *range(200)):
            check()
            t = time.monotonic()
            p = dest / f"{kind}-{j}.json"
            trial = artifact(p, digest(stamp + [j]), lambda j=j: measure(j))
            saved.append(lane.pin(p))
            if j == -4:
                actual = trial
            elif j < 0:
                pilots.append(max(time.monotonic() - t, trial["seconds"]))
                remaining = 405 if kind == "draw" else 201
                if (
                    j == -1
                    and time.monotonic()
                    - started
                    + 1.25 * max(pilots) * remaining
                    + 120
                    > RUNTIME[name]
                ):
                    raise RuntimeError(
                        "Excluded timing trials exceed the admitted window"
                    )
            else:
                point, lower, _ = trial["gains"]["all"][-3:]
                passed += int(point >= 0.005 and lower > 0)
            if j < 0 or (j + 1) % 5 == 0:
                lane.write(
                    dest / "progress.json",
                    {
                        "at": lane.now(),
                        "split": kind,
                        "saved": max(j + 1, 0),
                        "total": 200,
                        "pilots": pilots,
                    },
                )
        table.extend(
            [
                [kind, scope, *values, passed if scope == "all" else None]
                for scope, values in actual["gains"].items()
            ]
        )
        details[kind] = {
            "pilots": pilots,
            "scale": rival["scale"],
            "penalty": rival["lambda"],
            "reducedSeconds": rival["seconds"],
            "rivalPin": lane.pin(f),
            "shardsPin": digest(saved),
            **extra,
            "movable": [int((movable & q).sum()) for q in slots],
            "counts": [int(q.sum()) for q in slots],
        }
    return {
        "rows": table,
        "columns": [
            "split",
            "subset",
            "ballots",
            "groups",
            "rival nats",
            "expanded nats",
            "gain",
            "lo",
            "hi",
            "false passes",
        ],
        "parent": parent["weights"],
        "diagnostics": details,
    }
