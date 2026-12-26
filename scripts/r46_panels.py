"""TP267 matched menu, pressure, decision and allocation comparisons."""

import itertools
import json
import re
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r46_bind import HARM, checked_file, dice_rows, hab, key, menus
from r46_fair import choice_loss, winners
from r46_lock import seed

RULES = ["sum", "Schulze", "floor", "Nash", "kind", "KS"]
FACTORS = [1.5, 2.0, 3.0, 5.0, 10.0]


def ci(x, groups, tag, raters=None):
    x = np.asarray(x, float)
    len(x)
    if x.ndim == 1:
        x = x[:, None]
    assert np.isfinite(x).all()
    ids, g = np.unique(groups, return_inverse=True)
    assert len(ids) >= 11
    rng = np.random.default_rng(seed(tag))
    if raters is not None:
        people, r = np.unique(raters, return_inverse=True)
        assert len(people) >= 11
    out = []
    for _ in range(40):
        weights = rng.multinomial(len(ids), np.ones(len(ids)) / len(ids), size=50)[
            :, g
        ].astype(float)
        if raters is not None:
            weights *= rng.multinomial(
                len(people), np.ones(len(people)) / len(people), size=50
            )[:, r]
        assert weights.sum(1).min() > 0
        out.append((weights @ x) / weights.sum(1)[:, None])
    draws = np.vstack(out)
    return np.vstack([x.mean(0), np.quantile(draws, [0.025, 0.975], axis=0)]).T.tolist()


def decide(u, mu, sd, floor, k, seat):
    u, mu, sd, floor = [np.asarray(z, float) for z in (u, mu, sd, floor)]
    choices = winners(u, mu, sd, floor, k)
    flips = []
    for factor in FACTORS:
        m = np.ones_like(mu)
        m[np.arange(len(u)), seat, :] = factor
        new = winners(mu + m * (u - mu), mu, sd * m, mu + m * (floor - mu), k)
        flips.append(new != choices)
    return choices, np.stack(flips, axis=1)


def summary(tag, counts, loss, correct, flips, groups, raters=None):
    dif = loss[:, 0] - loss[:, 3:5].mean(1)
    x = np.column_stack([loss, correct, flips[:, 2], dif])
    intervals = ci(x, groups, tag, raters)
    return {
        "items": len(loss),
        "clusters": len(set(groups)),
        "judges": len(set(raters)) if raters is not None else None,
        "arms": RULES,
        "loss": intervals[:6],
        "accuracy": intervals[6:12],
        "flip3": intervals[12:18],
        "gain": intervals[-1],
        "sweep": flips.mean(0).tolist(),
        "factors": FACTORS,
        "support": counts,
        "draws": 2000,
    }


def relate(profiles):
    m = len(profiles)
    k = np.zeros((m, m))
    for i, j in itertools.combinations(range(m), 2):
        a, b = profiles[i], profiles[j]
        ix = sorted(a.keys() & b.keys())
        if len(ix) < 2:
            continue
        x = np.array([a[t] for t in ix])
        y = np.array([b[t] for t in ix])
        k[i, j] = k[j, i] = np.clip(
            x @ y / max(1e-9, np.linalg.norm(x) * np.linalg.norm(y)), 0, 1
        )
    return k


def deliberation(root, check):
    feeds, selected, report = hab(check)
    assert report == lane.read(root / "results/TP267-bind.json")["result"]["habermas"]
    prior = defaultdict(lambda: defaultdict(list))
    pressure = defaultdict(set)
    ranks = defaultdict(dict)
    scale = [
        "STRONGLY_DISAGREE",
        "DISAGREE",
        "SOMEWHAT_DISAGREE",
        "NEUTRAL",
        "SOMEWHAT_AGREE",
        "AGREE",
        "STRONGLY_AGREE",
    ]
    for x in feeds["candidate_comparisons"]:
        for c, v in zip(
            x["candidates.metadata.id"], x["ratings.agreement"], strict=True
        ):
            prior[x["worker_hash"]][c].append(scale.index(v) - 3)
    for x in feeds["round_survey_responses"]:
        pressure[x["worker_hash"], x["candidate.metadata.id"]].add(
            x["unwanted_pressure"]
        )
    for x in feeds["final_preference_rankings"]:
        cs = x["candidates.metadata.id"]
        rank = x["numerical_ranks"]
        if len(cs) == 2 and sorted(rank) == [0, 1]:
            ranks[tuple(sorted(cs))][x["worker_hash"]] = cs[rank.index(0)]
    bundles = defaultdict(list)
    for ids in selected:
        people = sorted(ranks[ids])
        if len(people) < 3:
            continue
        tally = [sum(ranks[ids][g] == c for g in people) for c in ids]
        if tally[0] == tally[1]:
            continue
        profiles = [
            {c: np.mean(v) for c, v in prior[g].items() if c not in ids} for g in people
        ]
        x = np.array([[np.mean(prior[g][c]) for c in ids] for g in people])
        mu = np.array([np.mean(list(v.values())) if v else 0 for v in profiles])[
            :, None
        ]
        sd = np.array(
            [max(0.5, np.std(list(v.values()))) if v else 1 for v in profiles]
        )[:, None]
        lo = []
        hi = []
        for j, c in enumerate(ids):
            lower = upper = False
            for ix, g in enumerate(people):
                if x[ix, j] > -2:
                    continue
                contact = pressure[g, c]
                lower |= contact == {"YES"}
                upper |= contact != {"NO"}
            lo.append(int(lower))
            hi.append(int(upper))
        bundles[len(people)].append(
            (x, mu, sd, relate(profiles), int(np.argmax(tally)), lo, hi)
        )
    table = []
    for size, rows in bundles.items():
        check()
        u, mu, sd, k, y, lo, hi = map(np.asarray, zip(*rows))
        seat = np.random.default_rng(seed(f"H:{size}")).integers(size, size=len(u))
        pick, flips = decide(u, mu, sd, np.full_like(mu, -2), k, seat)
        lower = np.take_along_axis(lo, pick, axis=1)
        upper = np.take_along_axis(hi, pick, axis=1)
        table.extend(
            zip(
                choice_loss(pick, y, 2),
                pick == y[:, None],
                flips,
                lower,
                upper,
                k.sum((1, 2)) > 0,
            )
        )
    loss, hit, flips, lo, hi, contact = map(np.asarray, zip(*table))
    p = root / "pressure.npz"
    np.savez(p, lo=lo, hi=hi)
    groups = np.arange(len(table))
    res = summary("linked", int(sum(contact)), loss, hit, flips, groups)
    res.update(
        eligible=True,
        workers=sum(k * len(v) for k, v in bundles.items()),
        pressurePin=lane.pin(p),
        observed=ci(lo, groups, "pressure"),
        upperBound=ci(hi, groups, "hi"),
    )
    return res


def casino(w, root, check):
    from r43_w import negotiation

    original = w.parent / "r43/dec21a"
    p = original / "TP241-forecasts.npz"
    assert (
        lane.pin(p) == lane.read(original / "results/TP241-read.json")["result"]["pin"]
    )
    _, opened = negotiation(w, check)
    with np.load(p) as f:
        prediction, y, real = f["p"][-1], f["y"], f["actual"]
    keep = (real >= 0).all(1)
    assert (
        len(opened) == 396
        and int(keep.sum()) == 389
        and prediction.shape == (396, 2, 6)
    )
    weights = 5 - np.argsort(list(itertools.permutations(range(3))), axis=1)
    splits = np.array(list(itertools.product(range(4), repeat=3)))
    options = np.stack((splits, 3 - splits))
    u = np.einsum("ijk,jlk->ijl", prediction[keep] @ weights, options)
    points = np.einsum("ijk,jlk->ijl", weights[y[keep]], options)
    k = np.zeros((len(u), 2, 2))
    for i, d in enumerate(itertools.compress(opened, keep)):
        for role in [0, 1]:
            turns = [t for r, t in d["turns"][: d["first"]] if r == role]
            k[i, role, 1 - role] = (
                np.mean(
                    [
                        bool(
                            re.search(
                                r"\b(?:you need|your need|you prefer|you want|share|split|fair|both)\b",
                                t,
                                re.IGNORECASE,
                            )
                        )
                        for t in turns
                    ]
                )
                if turns
                else 0
            )
    mu = u.mean(2, keepdims=True)
    picks, flips = decide(
        u,
        mu,
        u.std(2, keepdims=True),
        np.zeros_like(mu),
        k,
        np.random.default_rng(seed("C")).integers(2, size=len(k)),
    )
    a = np.take_along_axis(points, picks[:, None, :], axis=2)
    diff = a - real[keep, :, None]
    gains = (diff.min(1) >= 0) & (diff.max(1) > 0)
    g = np.arange(len(a))
    return {
        "eligible": True,
        "arms": RULES,
        "dyads": len(a),
        "beat": ci(gains, g, "pareto"),
        "change": ci(diff.sum(1), g, "joint"),
        "flip3": ci(flips[:, 2], g, "loud"),
        "sweep": flips.mean(0).tolist(),
        "factors": FACTORS,
        "input": lane.pin(p),
        "actualBatna": False,
    }


def multi(check, with_row=False):
    levels = {
        "A-is-clearly-better": 1,
        "A-is-slightly-better": 0.5,
        "B-is-slightly-better": -0.5,
        "B-is-clearly-better": -1,
        "Tie": 0,
    }
    f = checked_file("multipref", "MultiPref-Train.jsonl")
    with f.open("rb") as rows:
        for i, z in enumerate(map(json.loads, rows)):
            if i % 200 == 0:
                check()
            ratings = defaultdict(set)
            for field in ["normal_worker_annotations", "expert_worker_annotations"]:
                block = z[field] or []
                if isinstance(block, str):
                    block = json.loads(block)
                if isinstance(block, dict):
                    block = list(block.values())
                for b in block:
                    if b["evaluator"] is not None and b["overall_pref"] in levels:
                        ratings[str(b["evaluator"])].add(levels[b["overall_pref"]])
            v = {g: next(iter(t)) for g, t in ratings.items() if len(t) == 1}
            if len(v) >= 2:
                if with_row:
                    yield (
                        (
                            str(z["prompt_id"]),
                            z["completion_a"],
                            z["completion_b"],
                            z["text"] or "",
                        ),
                        v,
                    )
                else:
                    yield key(z["text"] or str(z["prompt_id"])), v


def panel(rows, tag, check, c=2):
    # Hold one judge by digest. All historical estimates exclude the current item fold.
    rows = list(rows)
    folds = np.array([seed(tag + k) % 5 for k, v in rows])
    batches = defaultdict(list)
    for f in range(5):
        check()
        profiles = defaultdict(dict)
        for i, (_, ratings) in enumerate(rows):
            if folds[i] != f:
                for g, t in ratings.items():
                    profiles[g][i] = t
        scales = {g: max(0.2, np.std(list(z.values()))) for g, z in profiles.items()}
        means = {g: np.mean(list(z.values())) for g, z in profiles.items()}
        dense = c == 2 and tag != "MultiPref"
        if dense:
            active = sorted(profiles)
            loc = {g: j for j, g in enumerate(active)}
            similarity = relate([profiles[g] for g in active])
        for i in np.flatnonzero(folds == f):
            group, ratings = rows[i]
            ordered = sorted(ratings, key=lambda s: seed(f"{tag}{i}:{s}"))
            judge, *group_r = ordered
            truth = ratings[judge]
            if c == 2 and truth == 0:
                continue
            if c == 2:
                u = np.array([[ratings[g], -ratings[g]] for g in group_r])
                y = int(truth < 0)
            else:
                u = np.eye(c)[[ratings[g] for g in group_r]]
                y = truth
            if dense:
                ix = [loc[g] for g in group_r]
                k = similarity[np.ix_(ix, ix)]
            elif c == 2:
                k = relate([profiles[g] for g in group_r])
            else:
                k = np.zeros((len(group_r), len(group_r)))
                for ia, ib in itertools.combinations(range(len(group_r)), 2):
                    av, bv = profiles[group_r[ia]], profiles[group_r[ib]]
                    both = av.keys() & bv.keys()
                    if len(both) >= 2:
                        k[ia, ib] = k[ib, ia] = np.mean([av[t] == bv[t] for t in both])
            scale = np.array([scales.get(g, 1) for g in group_r])[:, None]
            mu = (
                np.array([means.get(g, 0.0) for g in group_r])[:, None]
                * np.array([1.0, -1.0])
                if c == 2
                else np.ones_like(u) / c
            )
            batches[len(group_r)].append((group, judge, u, scale, y, k, mu))
    points = []
    for m, items in sorted(batches.items()):
        g, raters, u, sd, y, k, mu = map(np.asarray, zip(*items))
        if c == 4:
            sd = np.full_like(sd, np.sqrt(0.25 * 0.75))
        pick, flips = decide(
            u,
            mu,
            sd,
            np.full_like(mu, -0.5 if c == 2 else 0),
            k,
            np.random.default_rng(seed(tag + str(m))).integers(m, size=len(items)),
        )
        points.extend(
            zip(
                g,
                raters,
                choice_loss(pick, y, c),
                pick == y[:, None],
                flips,
                k.sum((1, 2)) > 0,
            )
        )
    g, raters, l, a, f, k = map(np.asarray, zip(*points))
    return summary(tag, int(sum(k)), l, a, f, g, raters)


def compare(w, root, tail, check):
    if tail == "habermas":
        return deliberation(root, check)
    if tail == "casino":
        return casino(w, root, check)
    if tail == "multipref":
        return {"eligible": True, "table": panel(multi(check), "MultiPref", check)}
    if tail == "panels":
        menus4 = [(key(p[0]), {g: t[0] for g, t in v.items()}) for p, v in menus(check)]
        out = {"community": panel(menus4, "community", check, 4)}
        data = list(dice_rows())
        for j, k in enumerate(HARM):
            items = defaultdict(dict)
            for i, g, p, t, y in data:
                items[i][g] = {"No": -1, "Yes": 1, "Unsure": 0}[y[j]]
            out[k] = panel(sorted(items.items()), k, check)
        return {"eligible": True, "tables": out}
    if tail == "loud-stress":
        z = {
            k: lane.read(root / f"results/TP267-{k}.json")["result"]
            for k in ["habermas", "casino", "multipref"]
        }
        return {
            "eligible": True,
            "arms": RULES,
            "sweep": {k: (a.get("table") or a)["sweep"] for k, a in z.items()},
            "factors": FACTORS,
        }
    if tail == "ext-floor":
        p = root / "pressure.npz"
        assert (
            lane.pin(p)
            == lane.read(root / "results/TP267-habermas.json")["result"]["pressurePin"]
        )
        with np.load(p) as z:
            lo, hi = z["lo"], z["hi"]
        bounds = np.column_stack(
            [lo[:, 0] - hi[:, 3:5].mean(1), hi[:, 0] - lo[:, 3:5].mean(1)]
        )
        assert (bounds[:, 1] >= bounds[:, 0]).all()
        return {
            "eligible": True,
            "bounds": ci(bounds, np.arange(len(lo)), "floor"),
            "n": len(lo),
        }
    raise ValueError(tail)
