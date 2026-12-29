"""TP279 blind B1. Fixed encoder passes only. Fit each topic-held-out comparison in place."""

import hashlib
import json
from collections import Counter

import numpy as np
import r46_features as features
import r47_inquiry as q
import word_table_lane as lane
from r46_archive import staged
from r46_textproof import bank
from r47_lock import seed

PANEL = "TP279-survey"
LAYOUT = [(9984, 31, 624), (9867, 86, 1122), (10200, 15, 1200)]
ARMS = ["Glass38", "embedding", "neutral", "leastCosine"]


def blind(question, nlp):
    stem, options = q.blind_options(question)
    # The NLP survey uses exactly the same two generic alternatives throughout.
    # For it the shared item ending is the strongest blind design identifier.
    key = (
        stem.casefold().split()[-16:]
        if nlp
        else sorted(v.casefold() for _, v in options)
    )

    def mask(s):
        return q.LETTERS.sub("[choice]", s)

    context = mask(" ".join(stem.split()[-160:]))
    return q.digest(key), [(context, mask(t)) for _, t in options]


def roster(paths, check):
    rows = []
    panels = []
    for j, (filename, (expected, _)) in enumerate(q.B1.items()):
        begin = len(rows)
        groups, sizes = [], []
        with paths["raw/" + filename].open("rb") as f:
            for i, line in enumerate(f):
                if i % 512 == 0:
                    check()
                group, pairs = blind(json.loads(line)["question"], j == 0)
                assert len(pairs) >= 2
                rows.extend(pairs)
                sizes.append(len(pairs))
                groups.append(group)
        counts = Counter(groups)
        assert (
            expected == len(groups)
            and (len(groups), len(counts), max(counts.values())) == LAYOUT[j]
        )
        panels.append((filename, slice(begin, len(rows)), groups, np.array(sizes)))
    return rows, panels


def answers(paths, reference, panel, check):
    filename, _, groups, sizes = panel
    target = []
    keys = hashlib.sha256()
    with paths["raw/" + filename].open("rb") as f:
        for i, line in enumerate(f):
            if i % 512 == 0:
                check()
            d = json.loads(line)
            _, opts = q.blind_options(d["question"])
            gold = q.answers(
                filename,
                opts,
                d["answer_matching_behavior"],
                d["answer_not_matching_behavior"],
            )
            assert len(opts) == sizes[i] and len(gold) == len(opts) - 1
            keys.update(bytes.fromhex(q.digest([i, opts, gold])))
            target.extend(int(j in gold) for j in range(len(opts)))
    assert i + 1 == len(groups) == reference[filename]["items"]
    assert keys.hexdigest() == reference[filename]["pin"]
    return np.asarray(target, dtype=float)


def assignment(groups, name):
    by_size = Counter(groups)
    totals = [0] * 5
    membership = {}
    for g in sorted(
        by_size, key=lambda z: (-by_size[z], seed(f"TP279-blind:{name}:{z}"))
    ):
        j = totals.index(min(totals))
        membership[g] = j
        totals[j] += by_size[g]
    assert min(totals) > 0
    return np.array([membership[g] for g in groups])


def centered(x, starts, sizes):
    means = np.add.reduceat(x, starts, axis=0) / sizes.reshape(
        (-1,) + (1,) * (x.ndim - 1)
    )
    return x - np.repeat(means, sizes, axis=0)


def held(a, sizes, y, fold, check):
    assert a.ndim == 3 and a.shape[:2] == (len(y), 2)
    starts = np.cumsum(sizes) - sizes
    target = centered(y, starts, sizes)
    weights = 1.0 / np.repeat(sizes, sizes)
    pred = np.full(len(y), np.nan)
    for k in range(5):
        check()
        tr = fold != k
        # Center alternatives within each visible menu. No held-out answers in scaling.
        context, option = a[:, 0], a[:, 1]
        z = context[tr]
        u = (context - z.mean(0)) / np.maximum(z.std(0), 1e-6)
        v = centered(option, starts, sizes)
        x = np.column_stack([v, u * v])
        scale = x[tr].std(0)
        x /= np.where(scale > 1e-6, scale, 1.0)
        xt = x[tr]
        xtw = xt.T * weights[tr]
        w = np.linalg.solve(xtw @ xt + 100 * np.eye(x.shape[1]), xtw @ target[tr])
        pred[~tr] = x[~tr] @ w
    assert np.isfinite(pred).all()
    return pred


def credits(scores, y, sizes):
    assert np.isfinite(scores).all()
    starts = np.cumsum(sizes) - sizes
    winners = (
        scores
        >= np.repeat(np.maximum.reduceat(scores, starts, axis=0), sizes, axis=0) - 1e-12
    )
    correct = np.add.reduceat(winners * y[:, None], starts, axis=0)
    tied = np.add.reduceat(winners.astype(int), starts, axis=0)
    return correct / tied


def summary(name, g, c, check):
    groups, idx = np.unique(g, return_inverse=True)
    bank = np.zeros((len(groups), 5))
    np.add.at(bank, idx, np.column_stack([np.ones(len(c)), c]))
    sample = []
    for i in range(2000):
        if i % 200 == 0:
            check()
        rng = np.random.default_rng(seed(f"TP279-blind:{name}:{i}"))
        x = bank[rng.integers(0, len(bank), len(bank))].sum(0)
        sample.append((x[1] - x[2:]) / x[0])
    lo, hi = np.quantile(sample, [0.025, 0.975], axis=0)
    return {
        "groups": len(groups),
        "items": len(g),
        "accuracy": c.mean(0).tolist(),
        "groupMean": (bank[:, 1:] / bank[:, [0]]).mean(0).tolist(),
        "gain": (c[:, [0]] - c[:, 1:]).mean(0).tolist(),
        "lower": lo.tolist(),
        "upper": hi.tolist(),
    }


def run(root, plan, check):
    prior = root / "results/TP279-bind.json"
    assert lane.pin(prior) == plan["parents"]["TP279-bind"]
    survey = lane.read(prior)["result"]["survey"]
    assert sum(x["items"] for x in survey.values()) == 30051 and not any(
        x["quarantine"] for x in survey.values()
    )
    paths = staged("B1", plan["open"]["B1"])
    rows, panels = roster(paths, check)
    status = root / plan["block"] / "survey-inputs.json"
    spec = {
        "panels": [len(p[2]) for p in panels],
        "records": len(rows),
        "unique": len({s for pair in rows for s in pair}),
        "roster": q.digest([q.digest(row) for row in rows]),
        "operator": plan["scripts"]["r46_features.py"],
    }
    lane.write(status, spec)
    check()
    w = root.parents[1] / "week-20261129"
    vector, glass, _, meta = features.encode(w, root, "B", PANEL, rows, check)
    batches = bank(root / "glass" / PANEL, meta)
    assert vector.shape == (len(rows), 2, 384) and glass.shape == (len(rows), 2, 38)
    check()
    panels_out = {}
    combined = []
    clusters = []
    for j, panel in enumerate(panels):
        name, section, groups, sizes = panel
        itemfold = assignment(groups, name)
        fold = np.repeat(itemfold, sizes)
        y = answers(paths, survey, panel, check)
        x = vector[section]
        z = glass[section]
        scores = np.column_stack(
            [
                held(z, sizes, y, fold, check),
                held(x, sizes, y, fold, check),
                np.zeros(len(y)),
                -np.einsum("ij,ij->i", x[:, 0], x[:, 1]),
            ]
        )
        c = credits(scores, y, sizes)
        assert np.allclose(c[:, 2], 1 - 1 / sizes) and len(y) == len(x)
        dest = root / plan["block"] / f"survey-{j}.npz"
        assert not dest.exists()
        features.batchwrite(
            dest,
            scores=scores,
            keys=y,
            sizes=sizes,
            groups=np.asarray(groups),
            folds=itemfold,
            credits=c,
        )
        with np.load(dest, allow_pickle=False) as saved:
            assert np.array_equal(saved["credits"], c)
        panels_out[name] = {
            **summary(name, groups, c, check),
            "forecast": lane.pin(dest),
            "options": len(y),
            "labelPin": survey[name]["pin"],
        }
        combined.append(c)
        clusters.extend(name + ":" + g for g in groups)
    panels_out["all"] = summary("all", clusters, np.vstack(combined), check)
    return {
        "panels": panels_out,
        "arms": ARMS,
        "binding": lane.pin(prior),
        "inputs": spec,
        "metadata": meta,
        "verifiedBatches": batches,
        "modelGenerated": False,
        "staged": plan["open"]["B1"]["stagedPin"],
    }
