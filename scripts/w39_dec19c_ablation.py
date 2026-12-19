"""TP228. Exploratory prompt-feature ablations on the two saved Arena draws."""

import time

import numpy as np
import word_table_lane as lane
from scipy import sparse
from w39_dec19c import ABLATIONS, RUNTIME, artifact, digest
from w39_dec19c_policy import STYLE, WIDTH, design, loss, paired, splits, train


def parts(x, name):
    assert name in ABLATIONS and x.shape[1] == 50 + WIDTH * 3
    raw = x[:, 50 : 50 + WIDTH * 2]
    keep = 8 if name == ABLATIONS[2] else STYLE
    style = x[:, :keep]
    main = sparse.hstack([style, raw], format="csr")
    interaction = x[:, [i for i in range(10, 50) if i % 10 < keep]]
    overlap = x[:, 50 + WIDTH * 2 :]
    both = sparse.hstack([interaction, overlap], format="csr")
    return style, main, [overlap, interaction, both][ABLATIONS.index(name)]


def fit(x, y, tr, dev, check):
    best = None
    for penalty in [1.0, 10.0, 100.0]:
        z = x @ train(x, tr, y, penalty, check)
        for scale in [0.5, 0.75, 1.0, 1.25, 1.5, 2.0]:
            score = float(loss(y[dev], z[dev] * scale).mean())
            if best is None or score < best[0]:
                best = score, penalty, scale, z * scale
    return best


def flip(block, group, seed):
    _, idx = np.unique(group, return_inverse=True)
    signs = np.random.default_rng(seed).choice([-1, 1], size=idx.max() + 1)
    return block.multiply(signs[idx, None]).tocsr()


def fixture():
    x = sparse.csr_matrix(np.arange(1, 51 + 3 * WIDTH, dtype=float)[None, :])
    for name, width in zip(ABLATIONS, [WIDTH, 40, WIDTH + 32], strict=True):
        style, base, extra = parts(x, name)
        assert extra.shape[1] == width and base.shape[1] == style.shape[1] + 2 * WIDTH
        if name == ABLATIONS[2]:
            assert not np.isin(
                np.r_[base.data, extra.data], [9, 10, 19, 20, 29, 30, 39, 40, 49, 50]
            ).any()
    group = np.repeat(np.arange(24), 3)
    a = sparse.csr_matrix(np.ones((len(group), 2)))
    b = flip(a, group, 19228).toarray()
    assert (b < 0).any() and (b > 0).any() and np.all(b == b[::3].repeat(3, axis=0))
    assert (a.data == 1).all()
    return True


def run(w, name, dest, check):
    started = time.monotonic()
    assert fixture() and name in ABLATIONS
    weights = w / "cards/TP228-votes/weights.npz"
    parent = lane.read(weights.with_name("result.json"))
    assert lane.pin(weights) == parent["weights"]
    x, m = design(w, check)
    y, turns, _, group, clipped, _ = m.T
    style, main, extra = parts(x, name)
    del x
    pin = lane.pin(__file__)
    out, timings, decisions = [], {}, {}
    for kind, tr, dev, te in splits(m):
        check()
        if name == ABLATIONS[2]:
            # Both baseline candidates must also lose the finished mark.
            candidates = [fit(a, y, tr, dev, check) for a in (style, main)]
            rival = int(candidates[1][0] < candidates[0][0])
            ref = candidates[rival][-1]
        else:
            old = [
                r
                for r in parent["rows"]
                if r[0] == kind and r[1] in ("style", "pooled")
            ]
            assert [r[1] for r in old] == ["style", "pooled"]
            rival = int(old[1][5] < old[0][5])
            with np.load(weights, allow_pickle=False) as z:
                ref = z[kind + "scores"][:, rival]
            assert abs(float(loss(y[te], ref[te]).mean()) - old[rival][6]) < 1e-10
        masks = [
            ("all", te),
            ("single", te & (turns == 1)),
            ("multi", te & (turns > 1)),
            ("over 2048", te & (clipped == 1)),
            ("at most 2048", te & (clipped == 0)),
            ("unseen prompt", te & ~np.isin(group, group[tr | dev])),
        ]
        masks = [(label, t) for label, t in masks if len(np.unique(group[t])) >= 11]

        def measure(j, masks=masks, tr=tr, dev=dev, ref=ref):
            start = time.monotonic()
            focal = extra if j == -4 else flip(extra, group, 19228040 + j)
            added = sparse.hstack([main, focal], format="csr")
            val, penalty, scale, z = fit(added, y, tr, dev, check)
            gains = {}
            for label, t in masks if j == -4 else masks[:1]:
                old_loss, new_loss = loss(y[t], ref[t]), loss(y[t], z[t])
                gains[label] = [
                    int(t.sum()),
                    len(np.unique(group[t])),
                    float(old_loss.mean()),
                    float(new_loss.mean()),
                    *paired(old_loss - new_loss, group[t]),
                ]
            return {
                "dev": val,
                "lambda": penalty,
                "scale": scale,
                "gains": gains,
                "seconds": time.monotonic() - start,
            }

        pilots, passes = [], 0
        for j in [-3, -2, -1, -4, *range(200)]:
            check()
            trial = artifact(
                dest / f"{kind}-{j}.json",
                digest([name, pin, parent["weights"], kind, j]),
                lambda j=j, measure=measure: measure(j),
            )
            if j == -4:
                observed = trial
            elif j < 0:
                pilots.append(trial["seconds"])
                if (
                    j == -1
                    and time.monotonic()
                    - started
                    + 1.25 * max(pilots) * (405 if kind == "draw" else 201)
                    + 120
                    > RUNTIME[name]
                ):
                    raise RuntimeError("Pilot exceeds the admitted ceiling")
            else:
                point, lo, _ = trial["gains"]["all"][-3:]
                passes += int(point >= 0.005 and lo > 0)
            lane.write(
                dest / "progress.json",
                {
                    "at": lane.now(),
                    "split": kind,
                    "saved": max(0, j + 1),
                    "total": 200,
                    "pilots": pilots,
                },
            )
        for label, values in observed["gains"].items():
            out.append(
                [
                    kind,
                    label,
                    ["style", "pooled"][rival],
                    *values,
                    passes if label == "all" else None,
                ]
            )
        timings[kind] = pilots
        decisions[kind] = [observed["lambda"], observed["scale"]]
    return {
        "columns": [
            "split",
            "subset",
            "rival",
            "decisions",
            "groups",
            "rival nats",
            "added nats",
            "gain",
            "lo",
            "hi",
            "false passes",
        ],
        "rows": out,
        "pilots": timings,
        "choices": decisions,
        "parent": parent["weights"],
    }
