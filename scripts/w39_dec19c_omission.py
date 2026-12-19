"""Conditional value of whole feature families on the frozen Arena panels, Spark only."""

import time

import numpy as np
import word_table_lane as lane
from scipy import sparse
from w39_dec19c import OMISSIONS, RUNTIME, artifact, digest
from w39_dec19c_ablation import fit, flip
from w39_dec19c_policy import WIDTH, design, loss, paired, splits


def partition(x, name):
    # The first 50 columns are 10 style differences and four prompt products of each.
    style, lexical = OMISSIONS[name]
    assert x.shape[1] == 50 + 3 * WIDTH
    mask = np.r_[
        np.isin(np.arange(50) % 10, style),
        np.repeat(np.isin(np.arange(3), lexical), WIDTH),
    ]
    return x[:, ~mask].tocsr(), x[:, mask].tocsr()


def fixture():
    a = sparse.csr_matrix(np.arange(1.0, 51 + 3 * WIDTH)[None, :])
    seen = set()
    for k, (style, lexical) in OMISSIONS.items():
        base, focal = partition(a, k)
        assert focal.nnz == 5 * len(style) + WIDTH * len(lexical)
        assert len(np.intersect1d(base.data, focal.data)) == 0
        assert np.array_equal(np.sort(np.r_[base.data, focal.data]), a.data)
        seen.add(tuple(focal.data))
    assert len(seen) == len(OMISSIONS)
    # Every appearance of completion and missingness must disappear together.
    assert partition(a, "TP228-completion")[1].data.tolist() == [
        9,
        10,
        19,
        20,
        29,
        30,
        39,
        40,
        49,
        50,
    ]
    assert partition(a, "TP228-words")[1].nnz == 2 * WIDTH
    assert partition(a, "TP228-diction")[0].shape[1] == 50
    who = np.repeat(np.arange(24), 2)
    block = sparse.csr_matrix(np.ones((len(who), 3)))
    shifted = flip(block, who, 2401).toarray()
    assert np.array_equal(shifted[::2], shifted[1::2]) and len(np.unique(shifted)) == 2
    return True


def masks(m, train, dev, test):
    _, turns, _, group, clipped, _ = m.T
    items = [
        ("all", test),
        ("single", test & (turns == 1)),
        ("multi", test & (turns > 1)),
        ("over 2048", test & (clipped == 1)),
        ("at most 2048", test & (clipped == 0)),
        ("unseen prompt", test & ~np.isin(group, group[train | dev])),
    ]
    return [(label, use) for label, use in items if len(np.unique(group[use])) >= 11]


def compare(y, group, left, right, subsets):
    return {
        label: [
            int(use.sum()),
            len(np.unique(group[use])),
            float(left[use].mean()),
            float(right[use].mean()),
            *paired(left[use] - right[use], group[use]),
        ]
        for label, use in subsets
    }


def panel(name, kind, slots, data, parent, dest, check, started):
    import os

    def rss():
        if os.name == "nt":
            import psutil

            return psutil.Process().memory_info().rss
        import resource

        return 1024 * resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    tr, dev, te = slots
    m, main, extra, full = data
    y, _, _, group, _, _ = m.T
    use = masks(m, tr, dev, te)
    assert use[0][0] == "all"
    old = next(row for row in parent["rows"] if row[:2] == [kind, "context"])
    full_loss = loss(y, full)
    assert [int(sel.sum()) for sel in slots] == old[2:5]
    assert abs(float(full_loss[te].mean()) - old[6]) < 1e-10
    stamp = [name, lane.pin(__file__), parent["weights"], kind]

    def reduced():
        tic = time.monotonic()
        val, penalty, scale, pred = fit(main, y, tr, dev, check)
        return {
            "dev": val,
            "lambda": penalty,
            "scale": scale,
            "logits": pred[te].tolist(),
            "seconds": time.monotonic() - tic,
        }

    baseline = artifact(dest / f"{kind}-rival.json", digest(stamp + ["rival"]), reduced)
    rival = np.zeros(len(m))
    rival[te] = loss(y[te], np.array(baseline["logits"]))
    assert np.isfinite(rival).all()

    def measure(j):
        tic = time.monotonic()
        if j == -4:
            # Never refit or retune the earned full forecast.
            value, penalty, scale = old[5], old[8], old[9]
            candidate = full_loss
        else:
            shuffled = flip(extra, group, 19122900 + j)
            control = sparse.hstack((main, shuffled), format="csr")
            value, penalty, scale, z = fit(control, y, tr, dev, check)
            candidate = loss(y, z)
        gains = compare(y, group, rival, candidate, use if j == -4 else use[:1])
        return {
            "gains": gains,
            "dev": value,
            "lambda": penalty,
            "scale": scale,
            "seconds": time.monotonic() - tic,
        }

    passed = 0
    pilots = []
    records = []
    for j in [-3, -2, -1, -4, *range(200)]:
        check()
        tic = time.monotonic()
        path = dest / f"{kind}-{j}.json"
        trial = artifact(path, digest(stamp + [j]), lambda j=j: measure(j))
        records.append(lane.pin(path))
        if j == -4:
            observed = trial
        elif j < 0:
            pilots.append(max(time.monotonic() - tic, trial["seconds"]))
            if (
                j == -1
                and time.monotonic()
                - started
                + max(pilots) * 1.25 * (405 if kind == "draw" else 201)
                + 120
                > RUNTIME[name]
            ):
                raise RuntimeError("Excluded timing trials exceed the admitted window")
        else:
            point, lower, _ = trial["gains"]["all"][-3:]
            passed += int(point >= 0.005 and lower > 0)
        lane.write(
            dest / "progress.json",
            {
                "at": lane.now(),
                "split": kind,
                "saved": max(j + 1, 0),
                "total": 200,
                "pilots": pilots,
                "rssBytes": rss(),
            },
        )
    rows = [
        [kind, scope, *values, passed if scope == "all" else None]
        for scope, values in observed["gains"].items()
    ]
    return rows, {
        "pilots": pilots,
        "reducedSeconds": baseline["seconds"],
        "penalty": baseline["lambda"],
        "scale": baseline["scale"],
        "rivalPin": lane.pin(dest / f"{kind}-rival.json"),
        "shardsPin": digest(records),
    }


def run(w, name, dest, check):
    assert name in OMISSIONS and fixture()
    started = time.monotonic()
    path = w / "cards/TP228-votes/weights.npz"
    parent = lane.read(path.with_name("result.json"))
    assert lane.pin(path) == parent["weights"]
    x, m = design(w, check)
    main, extra = partition(x, name)
    del x
    table, details = [], {}
    with np.load(path, allow_pickle=False) as z:
        for kind, tr, dev, te in splits(m):
            check()
            data = m, main, extra, z[kind + "scores"][:, 2]
            rows, details[kind] = panel(
                name, kind, (tr, dev, te), data, parent, dest, check, started
            )
            table.extend(rows)
    return {
        "rows": table,
        "columns": [
            "split",
            "subset",
            "decisions",
            "groups",
            "reduced nats",
            "full nats",
            "gain",
            "lo",
            "hi",
            "false passes",
        ],
        "parent": parent["weights"],
        "diagnostics": details,
    }
