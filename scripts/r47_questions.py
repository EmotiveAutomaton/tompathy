"""TP279 B4. Decide when to ask and which question resolves a missing constraint."""

import csv
import hashlib
import math
import re
from collections import Counter

import numpy as np
import r47_inquiry as q
import word_table_lane as lane
from r46_archive import staged
from r47_clarify import act, logistic
from r47_lock import seed


def tokens(s):
    return re.findall(r"[^\W_]+", s.casefold())


def attributes(menu):
    """Use only fields of the blind problem. Neither menu order nor key availability."""
    terms = Counter(tokens(" ".join(menu.context)))
    seen = set(terms)
    goal = set(tokens(menu.context[-1]))
    given = set(tokens(" ".join(menu.context[:-1]))) if len(menu.context) > 1 else seen
    define = {k.casefold(): v for k, v in menu.definitions}
    questions = []
    for opt in menu.choices:
        keys = set(tokens(opt))
        gloss = " ".join(define[x] for x in sorted(keys & define.keys()))
        questions.append((keys, set(tokens(gloss)), opt))
    count = Counter(t for k, g, _ in questions for t in k | g)
    m = len(questions)
    rows = []
    for k, g, opt in questions:
        text = k | g
        n = max(1, len(text))
        overlap = len(text & seen) / math.sqrt(n * max(1, len(seen)))
        # Binary term presence under a uniform prior over the visible alternatives.
        entropy = 0.0
        rarity = 0.0
        for t in sorted(text):
            p = count[t] / m
            rarity -= math.log(p)
            if p < 1:
                entropy -= p * math.log(p) + (1 - p) * math.log1p(-p)
        row = [
            overlap,
            entropy / n,
            rarity / n,
            n,
            len(opt),
            len(g),
            len(k & define.keys()),
            int(not g),
            len(text - seen),
            len(text & (goal - given)),
            len(k & seen),
            len(g & seen),
            sum(terms[t] for t in text),
            len(k - seen),
            len((k & define.keys()) - seen),
            int(opt.casefold() in " ".join(menu.context).casefold()),
        ]
        for pool in (seen, given, goal, goal - given):
            j = len(text & pool)
            row.extend((j, j / n, j / max(1, len(text | pool)), float(text <= pool)))
        rows.append(row)
    return rows


def winners(z):
    assert np.isfinite(z).all() and len(z)
    return np.flatnonzero(z >= max(z) - 1e-12).tolist()


def score(needed, correct, selected):
    # Credit one uniformly drawn top candidate in expectation. Empty means direct.
    asking = bool(selected)
    resolved = (
        (sum(int(i in correct) for i in selected) / len(selected)) if asking else 0.0
    )
    return (
        float(asking == needed),
        resolved if needed else float(not asking),
        resolved,
    )


def rank(features, y, ix, folds, need, check):
    """Train on other groups' incomplete examples. Never peek at held need flags."""
    candidate_folds = folds[ix]
    output = np.full(len(ix), np.nan)
    for k in range(5):
        check()
        test = candidate_folds == k
        train = ~test & need[ix]
        assert test.any() and train.any()
        assert set(y[train]) == {0, 1}
        sub = features[train]
        mu, sd = sub.mean(0), sub.std(0)
        scale = np.where(sd > 1e-10, sd, 1.0)

        def matrix(a, mu=mu, scale=scale):
            return np.column_stack(((a - mu) / scale, np.ones(len(a))))

        fitted = logistic(matrix(sub), y[train])
        output[test] = matrix(features[test]) @ fitted
    assert np.isfinite(output).all()
    return output


def project(name, menus, keys, groups, saved, check):
    need = np.asarray([q.ACT not in ks for ks in keys])
    lengths = np.asarray([len(m.choices) for m in menus])
    assert min(lengths) > 0 and all(q.ACT not in m.choices for m in menus)
    folds = np.asarray([seed("TP279-cal:group:" + str(g)) % 5 for g in groups])
    if saved is not None:
        assert folds.tolist() == saved["fold"] and saved["groups"] == groups
        asks = [act(p, len(m.choices)) for p, m in zip(saved["p"], menus, strict=True)]
        assert asks == saved["ask"]
    else:
        # The other three tables require one question in every training group.
        asks = []
        for k in range(5):
            train = need[folds != k]
            assert train.all() and len(train)
        asks = [True] * len(need)
    ix = np.repeat(np.arange(len(need)), lengths)
    features = None
    actual = np.zeros(len(ix), dtype=int)
    offset = 0
    for i, (menu, target) in enumerate(zip(menus, keys, strict=True)):
        if i % 128 == 0:
            check()
        x = attributes(menu)
        if features is None:
            features = np.empty((len(ix), len(x[0])))
        nxt = offset + len(x)
        features[offset:nxt] = x
        actual[offset:nxt] = [a in target for a in menu.choices]
        assert actual[offset:nxt].sum() == len(target) * int(need[i])
        offset = nxt
    assert offset == len(ix) and np.isfinite(features).all()
    value = rank(features, actual, ix, folds, need, check)
    rows = []
    offset = 0
    for i, length in enumerate(lengths.tolist()):
        if i % 512 == 0:
            check()
        s = slice(offset, offset + length)
        lexical = features[s, 0]
        chosen = [
            winners(value[s]) if asks[i] else [],
            [],
            winners(features[s, 1]),
            winners(lexical) if max(lexical) > 0 else [],
        ]
        hit = np.flatnonzero(actual[s]).tolist()
        rows.append(
            [
                name,
                groups[i],
                int(folds[i]),
                length,
                hit,
                chosen,
                any(not desc for _, desc in menus[i].definitions),
            ]
        )
        offset += length
    return rows


def summarize(rows, check, draws=2000):
    groups, idx = np.unique([x[1] for x in rows], return_inverse=True)
    z = np.asarray(
        [
            [score(bool(y), set(y), opts) for opts in chosen]
            for _, _, _, _, y, chosen, _ in rows
        ]
    )
    need = np.array([bool(x[4]) for x in rows])
    assert need.any()
    counts = np.array([len(rows), len(rows), need.sum()])
    scorecard = z.sum(0) / counts
    paired = z[:, 0:1, :] - z[:, 1:, :]
    delta = scorecard[0] - scorecard[1:]
    bank = np.zeros((len(groups), 11))
    np.add.at(
        bank,
        idx,
        np.column_stack((np.ones(len(rows)), need, paired.reshape(len(rows), 9))),
    )
    simulated = []
    for i in range(draws):
        if i % 100 == 0:
            check()
        rng = np.random.default_rng(seed("TP279-quest:clusters:" + str(i)))
        sums = (
            np.bincount(
                rng.integers(0, len(groups), len(groups)), minlength=len(groups)
            )
            @ bank
        )
        assert min(sums[:2]) > 0
        simulated.append(sums[2:].reshape(3, 3) / sums[[0, 0, 1]])
    simulated = np.asarray(simulated)
    lo, hi = np.quantile(simulated, [0.025, 0.975], axis=0)
    return {
        "n": len(rows),
        "groups": len(groups),
        "need": int(need.sum()),
        "scores": scorecard.tolist(),
        "delta": delta.tolist(),
        "low": lo.tolist(),
        "high": hi.tolist(),
        "draws": draws,
        "passed": ((lo > 0) & (delta >= 0.03)).all(0).tolist(),
    }


def run(root, plan, check):
    bind = root / "dec28a-b03/components/TP279-bind.json"
    gate = root / "dec28a-b06/components/TP279-cal.json"
    held = root / "dec28a-b06/planning-forecast.json"
    assert lane.pin(bind) == plan["b03"]["TP279-bind"] and lane.pin(gate) == plan["b06"]
    study = lane.read(bind)["result"]["quest"]
    entry = lane.read(gate)["result"]["control"]
    assert (
        study["eligible"]
        and entry["directPassed"]
        and lane.pin(held) == entry["forecast"]
    )
    saved = lane.read(held)
    files = staged("B4", plan["open"]["B4"])
    csv.field_size_limit(32 * 1024 * 1024)
    joined = q.Joined()
    problems = {}
    for name, size in q.ROWS.items():
        first = len(joined.parent)
        inputs, keys = hashlib.sha256(), hashlib.sha256()
        menus, truth = [], []
        with files["raw/" + name + ".csv"].open(encoding="utf-8-sig", newline="") as f:
            for i, p in enumerate(csv.DictReader(f, strict=True)):
                if i % 128 == 0:
                    check()
                menu = q.visible(name, p)
                try:
                    target, opts = q.key(name, p, menu)
                except ValueError as exc:
                    if name == "Logic-Q" and str(exc) == "no-askable-answer":
                        continue
                    raise
                inputs.update(
                    bytes.fromhex(
                        q.digest([i, menu.context, menu.choices, menu.definitions])
                    )
                )
                keys.update(bytes.fromhex(q.digest([i, target, opts])))
                joined.link(name, p, menu)
                menus.append(menu)
                truth.append(target)
        t = study["tables"][name]
        assert (
            i + 1 == size
            and t["pass"]
            and inputs.hexdigest() == t["inputs"]
            and keys.hexdigest() == t["keys"]
        )
        if name == "Planning-Q":
            assert saved["inputs"] == t["inputs"]
        problems[name] = (first, menus, truth)
    roots = [joined.find(i) for i in range(len(joined.parent))]
    assert (
        q.digest(roots) == study["groupPin"]
        and len(roots) == 38878
        and len(set(roots)) == 10988
    )
    output, stats, hashes = [], {}, {}
    for name, (start, menus, truth) in problems.items():
        local = roots[start : start + len(menus)]
        assert len(set(local)) == study["tables"][name]["groups"]
        forecast = saved if name == "Planning-Q" else None
        groups = [g - start for g in local] if forecast is not None else local
        dest = root / plan["block"] / (name + "-decisions.json")
        assert not dest.exists()
        rows = project(name, menus, truth, groups, forecast, check)
        if forecast is not None:
            for row in rows:
                row[1] += start
        lane.write(dest, rows)
        assert lane.read(dest) == rows
        hashes[name] = lane.pin(dest)
        output.extend(rows)
        stats[name] = summarize(rows, check)
    stats["all"] = summarize(output, check)
    stats["completeGlosses"] = summarize([x for x in output if not x[-1]], check)
    assert stats["completeGlosses"]["n"] == 38848 and stats["all"]["need"] == 34195
    return {
        "arms": ["inquiry", "act", "entropy", "lexical"],
        "metrics": ["askAct", "resolved", "sufficient"],
        "groups": study["groupPin"],
        "source": lane.pin(bind),
        "gate": lane.pin(gate),
        "forecast": lane.pin(held),
        "decisions": hashes,
        "panels": stats,
        "live": False,
    }
