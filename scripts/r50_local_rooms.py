"""Local shared decisions and benchmark support. The voting model never sees a final rank."""

from collections import defaultdict
from itertools import combinations

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r46_text import components
from r49_units import cards
from r50_lock import seed
from r50_vote import POLICIES, choose, exceptions, predict, seat_models, stats
from scipy.special import softmax

UNITS = ["TP296-multipico", "TP295-rooms", "TP296-rooms"]


def check_inputs(root, check):
    src = lane.read(root / "results/TP296-bind-W.json")["result"]["sources"]
    assert src == cards(list(src), check)
    verify = lane.read(root / "jan01a-b02-verified.json")
    assert verify["ok"] and not verify["running"]
    parents = lane.read(root / "STAGE1")["parents"]
    for k in ("TP295-bind", "TP295-cal-C"):
        assert verify["results"][k][1] == parents[k]
    assert verify["results"]["TP295-cal-C"][0]["result"]["passed"]


def irony(root, out, check):
    from r45_sources import project
    from r47_ratings import checked
    from r49_units import source

    old = root.parents[1] / "r47/dec28a"
    rec = old / "results/TP280-opt-multipico.json"
    assert (
        lane.pin(rec)
        == "72dfda76e9e1f431bd40bfb6f5afd5efe211ec5fb0a09b689b29bab042d455b2"
    )
    receipt = lane.read(rec)["result"]
    data = old / "ratings/TP280-opt-multipico.npz"
    assert lane.pin(data) == receipt["pin"] and not receipt["excluded"]
    path = checked(source().parent, "multipico-perspectivist")
    assert lane.pin(path) == receipt["source"]
    counts = defaultdict(list)
    edges = []
    people = []
    labels = []
    fields = ["annotator_token", "pair_token", "conversation_token", "label"]
    for j, (person, pair, context, label) in enumerate(project(path, fields)):
        if j % 2000 == 0:
            check()
        counts[pair].append(label)
        edges.append((("person", person), ("pair", pair), ("context", context)))
        people.append(person)
        labels.append(label)
    groups = components(edges)
    with np.load(data, allow_pickle=False) as z:
        assert np.array_equal(np.unique(people, return_inverse=True)[1], z["person"])
        assert np.array_equal(np.unique(labels, return_inverse=True)[1], z["y"])
    size = np.unique(groups, return_counts=True)[1]
    assert (len(edges), len(counts), len(set(people))) == (94342, 18778, 506)
    mixed = sum(len(set(v)) > 1 for v in counts.values())
    return {
        "rows": len(edges),
        "items": len(counts),
        "annotators": len(set(people)),
        "mixed": mixed,
        "components": len(size),
        "largest": int(size.max()),
        "classes": len(set(labels)),
        "source": receipt["source"],
        "keys": receipt["pin"],
        "distinctTargets": False,
        "text": False,
        "held": True,
    }


def partition(groups, label):
    keys = sorted(set(groups), key=lambda k: seed(f"TP295:{label}:room:{k}"))
    assert len(keys) >= 5
    folds = {g: i % 5 for i, g in enumerate(keys)}
    return [folds[g] for g in groups]


def multipref(root, check):
    from r46_bind import checked_file, key
    from r46_panels import multi
    from r47_rooms import cache

    assert (
        lane.pin(checked_file("multipref", "MultiPref-Train.jsonl"))
        == "6532cdfa3e1c983d9b2541eb5c76e23d70a07acd5cb03c38306ea69c2d0eebaf"
    )
    inputs = []
    terms = []
    votes = []
    for (pid, a, b, t), seats in multi(check, with_row=True):
        if not a or not b or not a.strip() or not b.strip():
            continue
        inputs.append((t, a, b))
        terms.append(
            (("id", pid), ("q", key(t) if t else pid), ("r", key(a)), ("r", key(b)))
        )
        votes.append(seats)
    old = root.parents[1] / "r46/dec26a"
    glass, _, pin = cache(old, "multi", inputs)
    assert pin == "341cc9e3cbc547f3e19bb210f2c59cc4da5ab1348b0c4e15471e70b8d658df8f"
    ids = [i for i, row in enumerate(terms) if row[2] != row[3] and len(votes[i]) >= 3]
    keys = components([terms[i] for i in ids])
    folds = partition(keys, "multi")
    people = sorted({p for i in ids for p in votes[i]})
    lookup = {p: j for j, p in enumerate(people)}
    rooms = []
    for i, g, f in zip(ids, keys, folds, strict=True):
        names = sorted(votes[i])
        who = np.array([lookup[k] for k in names])
        v = np.array([votes[i][k] for k in names])
        a = 0.5 + 0.5 * np.sign(v)
        rooms.append((f, int(g), who, glass[i, 1:, :], np.column_stack((a, 1 - a))))
    assert all(len(t[2]) >= 3 and t[3].shape == (2, 38) for t in rooms)
    return rooms, {
        "people": len(people),
        "features": pin,
        "menus": len(inputs),
        "omitted": len(inputs) - len(ids),
    }


def reliability(profiles, ids):
    # Compare a seat's observed direction to the remaining seats' mean without that seat.
    examples = []
    for a, b in combinations(
        sorted(set().union(*(set(v) for v in profiles)) - set(ids)), 2
    ):
        x = np.array([v[a] - v[b] if a in v and b in v else np.nan for v in profiles])
        if np.isfinite(x).sum() >= 3:
            examples.append(x)
    weight = np.zeros(len(profiles))
    if not examples:
        return weight
    x = np.asarray(examples)
    eps = 1e-10
    for k in range(len(profiles)):
        ok = np.isfinite(x[:, k])
        if ok.sum() < 8:
            continue
        y = 0.5 + 0.5 * np.sign(x[ok, k])
        others = np.nanmean(np.delete(x[ok], k, axis=1), axis=1)
        majority = 1 / (1 + np.exp(-4 * others))
        assoc = others * (2 * y - 1)
        slope = (assoc.sum() - assoc) / (np.abs(others).sum() - np.abs(others) + eps)
        own = 1 / (1 + np.exp(-4 * others * slope))

        def loglik(q, y=y):
            return np.mean(y * np.log(q) + (1 - y) * np.log1p(-q))

        alt = loglik(own)
        gain = alt + np.log(2)
        if alt > loglik(majority) + 0.05 and gain > 0.03:
            weight[k] = min(1.0, gain / 0.20)
    return weight


def habermas(root, check):
    from r46_bind import hab

    feeds, selected, report = hab(check)
    assert report["rooms"] == 494
    selected = sorted(selected, key=lambda ids: seed("TP295:habermas:" + repr(ids)))[
        :446
    ]
    assert len(selected) == 446
    scale = (
        "STRONGLY_DISAGREE",
        "DISAGREE",
        "SOMEWHAT_DISAGREE",
        "NEUTRAL",
        "SOMEWHAT_AGREE",
        "AGREE",
        "STRONGLY_AGREE",
    )
    raw = defaultdict(lambda: defaultdict(list))
    for x in feeds["candidate_comparisons"]:
        for c, v in zip(
            x["candidates.metadata.id"], x["ratings.agreement"], strict=True
        ):
            raw[x["worker_hash"]][c].append(scale.index(v) / 6.0)
    prior = {
        p: {c: np.mean(values) for c, values in rows.items()} for p, rows in raw.items()
    }
    ranks = defaultdict(lambda: defaultdict(set))
    for x in feeds["final_preference_rankings"]:
        menu = x["candidates.metadata.id"]
        rank = x["numerical_ranks"]
        if len(menu) == 2 and sorted(rank) == [0, 1]:
            ranks[tuple(sorted(menu))][x["worker_hash"]].add(menu[rank.index(0)])
    people = set()
    records = []
    folds = partition(range(len(selected)), "habermas")
    for j, ids in enumerate(selected):
        if j % 10 == 0:
            check()
        seats = sorted(ranks[ids])
        if not 3 <= len(seats) <= 5 or any(len(ranks[ids][s]) != 1 for s in seats):
            continue
        assert people.isdisjoint(seats)
        people.update(seats)
        profiles = [prior[k] for k in seats]
        x = np.array([[p[c] for c in ids] for p in profiles])
        own = softmax(4 * x, axis=1)
        weight = reliability(profiles, ids)
        policies = choose(own, own, weight, np.full(len(own), 0.5))
        y = np.array([[float(c in ranks[ids][s]) for c in ids] for s in seats])
        assert (y.sum(1) == 1).all()
        records.append((folds[j], j, weight, policies, y))
    assert len(records) > 10
    return records, {
        "candidates": len(selected),
        "available": len(selected) + 48,
        "people": len(people),
        "omitted": 446 - len(records),
    }


def evaluate(out, name, records, info, check):
    ids, values, votes = [], [], []
    for j, g, w, policy, y in records:
        assert all(k in (-1, 0, 1) for k in policy)
        good = w > 0
        score = np.column_stack(
            [y[:, k] if k >= 0 else np.zeros(len(w)) for k in policy]
        )
        votes.extend(np.column_stack([np.full(len(w), len(ids)), w, score]))
        ids.append([j, g, len(w), good.sum(), *policy])
        values.append(
            np.stack(
                (
                    score.min(0),
                    score.mean(0),
                    score[good].min(0) if good.any() else np.zeros(4),
                    np.array(policy) < 0,
                )
            )
        )
    scores = np.stack(values)
    rows = np.asarray(ids, dtype=int)
    assert len(set(zip(rows[:, 1], rows[:, 0]))) == len(set(rows[:, 1])) and set(
        rows[:, 0]
    ) == set(range(5))
    arrays = {}
    estimates = {}
    for i, label in enumerate(("floor", "support", "qualifiedFloor", "deadlock")):
        mask = (rows[:, 3] > 0) if i == 2 else np.ones(len(rows), bool)
        estimates[label] = None
        if len(set(rows[mask, 1])) >= 5:
            estimates[label], arrays[label] = stats(
                rows[mask, 1], scores[mask, i], name + ":" + label, check
            )
    dest = out / (name + ".npz")
    assert not dest.exists()
    batchwrite(dest, summary=scores, rooms=rows, seats=np.stack(votes), **arrays)
    return {
        **info,
        "rooms": len(rows),
        "votes": len(votes),
        "withQualifiedSeat": int((rows[:, 3] > 0).sum()),
        "estimates": estimates,
        "pin": lane.pin(dest),
    }


def run(root, out, name, check):
    check_inputs(root, check)
    if name == "TP296-multipico":
        return irony(root, out, check)
    if name == "TP296-rooms":
        f = out / "components/TP295-rooms.json"
        result = lane.read(f)["result"]["habermas"]
        return {
            "eligible": False,
            "candidateTexts": False,
            "rooms": result["rooms"],
            "seats": result["votes"],
            "prismShared": 0,
            "votes": lane.pin(f),
            "explanation": "Numeric ranks alone cannot provide four text-based predictions.",
        }
    assert name == "TP295-rooms"
    records, meta = habermas(root, check)
    h = evaluate(out, "habermas", records, meta, check)
    bank, info = multipref(root, check)
    records = []
    for j in range(5):
        check()
        tr = [r for r in bank if r[0] != j]
        w, _gains, mass = exceptions(tr, True, info["people"], check)
        model = seat_models(tr, True, info["people"], check)
        assert np.array_equal(model[-1], mass)
        for fold, g, who, x, y in bank:
            if fold != j:
                continue
            pooled, own, neutral = predict(model, who, x, True)
            choices = choose(pooled, own, w[who], neutral[:, 0])
            records.append((fold, g, w[who], choices, y))
        lane.write(
            out / "progress.json", {"panel": "multipref", "done": j + 1, "total": 5}
        )
    assert len(records) == len(bank)
    return {
        "habermas": h,
        "multipref": evaluate(out, "multipref", records, info, check),
        "policies": POLICIES,
    }
