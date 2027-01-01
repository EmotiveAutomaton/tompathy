"""TP295-C. Separate, held-menu policy comparisons. No interaction or synthesis."""

from collections import Counter, defaultdict

import numpy as np
import r47_crossed as source
import word_table_lane as lane
from r46_features import batchwrite
from r46_text import components
from r50_lock import seed
from scipy.special import expit, softmax

POLICIES = ("mean", "hard", "soft", "bargain")


def panels(old, community, check):
    loader = source.from_community if community else source.from_dices
    x, menus, _, answer, record = loader(old, check)
    table = defaultdict(dict)
    for person, j, values, _ in answer:
        assert person not in table[j]
        table[j][person] = np.array(values) if community else float(values[1])
    choices = {}
    ballots = defaultdict(dict)
    counts = Counter()
    if community:
        for j, (q, a) in enumerate(menus):
            if len(set(a)) != 4:
                counts["duplicateOption"] += 1
                continue
            order = np.argsort(a)
            key = q, tuple(sorted(a))
            choices.setdefault(key, x[j][order])
            for person, y in table[j].items():
                existing = ballots[key].setdefault(person, y[order])
                if existing is None or not np.array_equal(existing, y[order]):
                    counts["crossConflict"] += 1
                    ballots[key][person] = None
    else:
        groups = defaultdict(dict)
        for j, (q, (a,)) in enumerate(menus):
            assert a not in groups[q]
            groups[q][a] = j
        for q, items in groups.items():
            if len(items) < 2:
                counts["singleItem"] += 1
                continue
            key = q, tuple(sorted(items))
            ix = [items[a] for a in key[1]]
            choices[key] = x[ix, 0]
            people = set.intersection(*(set(table[j]) for j in ix))
            for person in people:
                ballots[key][person] = np.asarray([table[j][person] for j in ix])
    seats = {
        k: sorted(p for p, y in votes.items() if y is not None)
        for k, votes in ballots.items()
    }
    keys = sorted(k for k, who in seats.items() if len(who) >= 3)
    counts["fewSeats"] = len(choices) - len(keys)
    labels = components([[("q", q)] + [("r", t) for t in a] for q, a in keys])
    assert len(set(labels)) >= 5
    ordered = sorted(set(labels), key=lambda k: seed(f"TP295:{community}:room:{k}"))
    split = {g: i % 5 for i, g in enumerate(ordered)}
    people = sorted({p for k in keys for p in seats[k]})
    ids = {v: i for i, v in enumerate(people)}
    rooms = []
    for k, c in zip(keys, labels, strict=True):
        a = np.asarray(choices[k], float)
        assert a.shape == (len(k[1]), 38) and np.isfinite(a).all()
        p = np.array([ids[i] for i in seats[k]])
        y = np.vstack([ballots[k][i] for i in seats[k]])
        assert y.shape == (len(p), len(a)) and np.all((0 <= y) & (y <= 1))
        rooms.append((split[c], int(c), p, a, y))
    return rooms, {**record, "omitted": dict(counts), "people": len(people)}


def seat_models(bank, community, n, check):
    # Within-menu contrasts remove item difficulty. Standardize with training rooms only.
    x = np.vstack([a - a.mean(0) for _, _, _, a, y in bank])
    sd = x.std(0).clip(1e-6)
    lhs = np.zeros((n, 38, 38))
    rhs = np.zeros((n, 38))
    counts = np.zeros(n)
    sums = np.zeros(n)
    history = np.zeros(n)
    for _, _, who, x, y in bank:
        a = ((x - x.mean(0)) / sd).clip(-5, 5)
        lhs[who] += a.T @ a
        rhs[who] += (y - y.mean(1, keepdims=True)) @ a
        counts[who] += len(x)
        sums[who] += y.sum(1)
        history[who] += 1
    check()
    pooled = np.linalg.solve(lhs.sum(0) + 20 * np.eye(38), rhs.sum(0))
    own = np.linalg.solve(lhs + 20 * np.eye(38), rhs[..., None]).squeeze(-1)
    assert len(own) == n and np.isfinite(own).all()
    base = (sums + 0.5) / (counts + 1)
    return sd, pooled, own, base, history


def predict(m, who, x, community):
    sd, pooled, own, base, _ = m
    z = ((x - x.mean(0)) / sd).clip(-5, 5)
    logits = np.stack(
        [
            np.broadcast_to(z @ pooled, (len(who), len(x))),
            own[who] @ z.T,
            np.zeros((len(who), len(x))),
        ]
    )
    if community:
        return softmax(4 * logits, axis=-1)
    b = base[who]
    return expit(4 * logits + np.log(b / (1 - b))[:, None])


def exceptions(train, community, n, check):
    gain = np.zeros((n, 2))
    mass = np.zeros(n)
    for j in sorted({r[0] for r in train}):
        model = seat_models([r for r in train if r[0] != j], community, n, check)
        for fold, _, who, x, y in train:
            if fold != j:
                continue
            pred = predict(model, who, x, community).clip(1e-10, 1 - 1e-10)
            ll = y * np.log(pred)
            ll = ll.sum(-1) if community else (ll + (1 - y) * np.log1p(-pred)).mean(-1)
            gain[who] += np.column_stack([ll[1] - ll[0], ll[1] - ll[2]])
            mass[who] += 1
    gain /= mass.clip(1)[:, None]
    ok = (mass >= 8) & (gain[:, 0] > 0.05) & (gain[:, 1] > 0.03)
    return ok * np.clip(gain[:, 1] / 0.20, 0, 1), gain, mass


def choose(mean, personal, weight, neutral):
    # Center each seat at its own neutral baseline. Preserve disagreement.
    majority = mean.mean(0)
    diff = personal - neutral[:, None]
    hard = (diff >= 0).all(0)
    soft = majority - np.max(weight[:, None] * np.maximum(0, -diff), axis=0)
    spread = np.ptp(personal, axis=1, keepdims=True)
    gain = np.divide(
        personal - personal.min(1, keepdims=True),
        spread,
        out=np.ones_like(personal),
        where=spread > 1e-12,
    )
    return [
        int(majority.argmax()),
        int(np.where(hard, majority, -np.inf).argmax()) if hard.any() else -1,
        int(soft.argmax()),
        int((gain.min(0) + 1e-10 * majority).argmax()),
    ]


def stats(groups, metrics, label, check):
    keys, g, size = np.unique(groups, return_counts=True, return_inverse=True)
    counts = len(keys)
    per = np.zeros((counts, 4))
    np.add.at(per, g, metrics)
    per /= size[:, None]
    rng = np.random.default_rng(seed("TP295:rooms:" + label))
    draws = []
    for i in range(20):
        check()
        draws.append(per[rng.integers(0, counts, (100, counts))].mean(1))
    boot = np.vstack(draws)

    def limits(x):
        return np.quantile(x, [0.025, 0.975], axis=0).T.tolist()

    return {
        "components": counts,
        "means": per.mean(0).tolist(),
        "bounds": limits(boot),
        "softGain": (per[:, 2, None] - per).mean(0).tolist(),
        "gainCI": limits(boot[:, 2, None] - boot),
    }, boot


def run(root, plan, unit, controls):
    assert unit == "TP295-rooms"
    check = controls.check
    fixture = np.array([[0.8, 0.2], [0.2, 0.8]])
    assert choose(fixture, fixture, np.ones(2), np.full(2, 0.5))[1] == -1
    assert choose(fixture, fixture, np.zeros(2), np.full(2, 0.5))[2] == 0
    out = root / plan["block"]
    result = {"policies": POLICIES}
    old = root.parents[1] / "r46/dec26a"
    for community, name in [(True, "community"), (False, "d350")]:
        rooms, meta = panels(old, community, check)
        n = meta["people"]
        records = []
        details = []
        flat = []
        eligible = []
        for j in range(5):
            check()
            train = [r for r in rooms if r[0] != j]
            w, gains, mass = exceptions(train, community, n, check)
            eligible.append([int((mass >= 8).sum()), int((w > 0).sum())])
            model = seat_models(train, community, n, check)
            assert np.array_equal(model[-1], mass)
            for fold, c, who, x, y in rooms:
                if fold != j:
                    continue
                pooled, own, base = predict(model, who, x, community)
                choices = choose(pooled, own, w[who], base[:, 0])
                valid = w[who] > 0
                vals = np.column_stack(
                    [y[:, a] if a >= 0 else np.zeros(len(who)) for a in choices]
                )
                records.append([j, c, len(who), valid.sum(), len(x), *choices])
                details.append(
                    np.stack(
                        [
                            vals.min(0),
                            vals.mean(0),
                            vals[valid].min(0) if valid.any() else np.zeros(4),
                            np.array(choices) < 0,
                        ]
                    )
                )
                flat.append(
                    np.column_stack(
                        [
                            np.full(len(who), len(records) - 1),
                            who,
                            w[who],
                            mass[who],
                            gains[who],
                            vals,
                        ]
                    )
                )
            lane.write(
                out / "progress.json", {"panel": name, "done": j + 1, "total": 5}
            )
        assert len(records) == len(rooms)
        rows = np.asarray(records, dtype=int)
        z = np.asarray(details)
        info = {}
        arrays = {}
        for col, k in enumerate(("floor", "support", "qualifiedFloor", "deadlock")):
            sel = (rows[:, 3] > 0) if col == 2 else np.ones(len(rows), bool)
            if len(set(rows[sel, 1])) < 5:
                info[k] = None
                continue
            info[k], arrays[k] = stats(rows[sel, 1], z[sel, col], name + ":" + k, check)
        f = out / (name + ".npz")
        batchwrite(f, summary=z, rooms=rows, seats=np.vstack(flat), **arrays)
        result[name] = {
            **meta,
            "estimates": info,
            "rooms": len(rows),
            "eligible": eligible,
            "withQualifiedSeat": int((rows[:, 3] > 0).sum()),
            "votes": sum(len(v) for v in flat),
            "pin": lane.pin(f),
        }
    return result
