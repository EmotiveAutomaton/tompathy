"""Freeze first-turn action forecasts and verify support for the separate interaction arm."""

import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from itertools import pairwise

import numpy as np
import r45_sources as src
import r46_bind as b
import r47_inquiry as q
import word_table_lane as lane
from r46_archive import staged
from r47_lock import seed


def signpost(fields):
    keys = ("goal1", "goal2", "strategy", "route1", "route2")
    if not isinstance(fields, dict) or set(fields) != set(keys):
        raise ValueError("expected five fields")
    clean = []
    for k, n in zip(keys, (12, 12, 22, 50, 50), strict=True):
        s = fields[k]
        if (
            not isinstance(s, str)
            or len(s.splitlines()) != 1
            or not 1 <= len(s.split()) <= n
        ):
            raise ValueError("invalid length")
        clean.append(q.canonical(s))
    a, b1, c, d, e = clean
    if a.casefold() == b1.casefold() or d.casefold() == e.casefold():
        raise ValueError("indistinct alternatives")
    return "\n".join(
        ("If " + a + ":", "If " + b1 + ":", "Strategy: " + c, "1. " + d, "2. " + e)
    )


def fixtures():
    x = {
        "goal1": "you need a reply now",
        "goal2": "you have time to check",
        "strategy": "Pick a deadline",
        "route1": "Send an acknowledgement.",
        "route2": "Ask for a date.",
    }
    assert len(signpost(x).splitlines()) == 5
    bad = [
        dict(x, goal1=x["goal2"]),
        dict(x, route1=x["route2"]),
        dict(x, strategy=""),
        dict(x, route2="text\nmore"),
        dict(x, goal1="long " * 13),
        {},
    ]
    for z in bad:
        try:
            signpost(z)
        except ValueError:
            continue
        raise AssertionError("invalid header accepted")
    return {"valid": 1, "invalidRejected": len(bad), "modelCalls": 0}


def feature(problem):
    # No access to the score key, all_qs, or complete version of the problem.
    c, g = problem.context
    options = problem.choices
    words = lambda s: set(re.findall(r"[a-z]+|[0-9]+", s.casefold()))
    a, b1 = words(c), words(g)
    attrs = [len(options), len(a), len(b1), len(b1 - a), len(b1 & a), len(c), len(g)]
    for s in (c, g):
        attrs.extend(s.count(t) for t in ("(", "?", "!", "=", ",", "not ", "and ", "."))
    for subset in (a, b1, b1 - a):
        counts = [len(words(s) & subset) for s in options]
        attrs.extend(
            [
                max(counts, default=0),
                sum(counts) / max(1, len(counts)),
                sum(x > 0 for x in counts),
            ]
        )
    return "conditions " + c + " goals " + g + " choices " + " ".join(options), attrs


def act(probability, available):
    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError("invalid probability")
    return bool(available) and bool(probability > 0.75)


def bag(texts, dimensions=2**15):
    from scipy.sparse import csr_matrix

    data, columns, offsets = [], [], [0]
    for text in texts:
        words = re.findall(r"(?u)\b\w+\b", text.lower())
        grams = words + [a + " " + b for a, b in pairwise(words)]
        row = Counter()
        for gram, count in Counter(grams).items():
            k = int.from_bytes(hashlib.sha256(gram.encode()).digest()[:8], "big")
            row[k % dimensions] += count if k >> 63 else -count
        norm = math.sqrt(sum(v * v for v in row.values())) or 1
        for i, v in sorted(row.items()):
            columns.append(i)
            data.append(v / norm)
        offsets.append(len(data))
    return csr_matrix((data, columns, offsets), shape=(len(texts), dimensions))


def logistic(x, y):
    from scipy.optimize import minimize
    from scipy.special import expit

    def objective(w):
        z = x @ w
        loss = np.logaddexp(0, z).sum() - y @ z + 0.5 * (w @ w)
        return loss, x.T @ (expit(z) - y) + w

    result = minimize(
        objective,
        np.zeros(x.shape[1]),
        method="L-BFGS-B",
        jac=True,
        options={"ftol": 1e-12, "gtol": 1e-7, "maxiter": 1000},
    )
    if not result.success or not np.all(np.isfinite(result.x)):
        raise ValueError("action model convergence")
    return result.x


def forecast(problems, groups, missing, check):
    from scipy.sparse import csr_matrix, hstack
    from scipy.special import expit

    texts, attrs = zip(*(feature(v) for v in problems), strict=True)
    words = bag(texts)
    z = np.asarray(attrs, dtype=float)
    groups = np.asarray(groups)
    folds = np.array([seed("TP279-cal:group:" + str(i)) % 5 for i in groups])
    y = np.asarray(missing, dtype=int)
    out = np.full(len(y), np.nan)
    for k in range(5):
        check()
        train = folds != k
        assert not set(groups[train]) & set(groups[~train])
        scale = z[train].std(0)
        scaled = (z - z[train].mean(0)) / np.where(scale > 0, scale, 1.0)
        features = hstack(
            (words, csr_matrix(np.column_stack((scaled, np.ones(len(z)))))),
            format="csr",
        )
        assert set(y[train]) == {0, 1}
        out[~train] = expit(features[~train] @ logistic(features[train], y[train]))
    assert np.isfinite(out).all()
    return out, folds


def control(root, plan, check):
    path = root / "dec28a-b03/components/TP279-bind.json"
    assert lane.pin(path) == plan["b03"]["TP279-bind"]
    src = lane.read(path)["result"]["quest"]
    assert src["eligible"]
    t = "Planning-Q"
    table = src["tables"][t]
    f = staged("B4", plan["open"]["B4"])["raw/" + t + ".csv"]
    csv.field_size_limit(32 * 1024 * 1024)
    groups = q.Joined()
    problems = []
    missing = []
    inputs, keys = hashlib.sha256(), hashlib.sha256()
    with f.open(encoding="utf-8-sig", newline="") as handle:
        for i, p in enumerate(csv.DictReader(handle, strict=True)):
            if i % 256 == 0:
                check()
            menu = q.visible(t, p)
            target, opts = q.key(t, p, menu)
            groups.link(t, p, menu)
            problems.append(menu)
            inputs.update(
                bytes.fromhex(
                    q.digest([i, menu.context, menu.choices, menu.definitions])
                )
            )
            keys.update(bytes.fromhex(q.digest([i, target, opts])))
            assert q.ACT not in menu.choices and (
                q.ACT not in target or len(target) == 1
            )
            missing.append(int(q.ACT not in target))
    labels = [groups.find(i) for i in range(len(problems))]
    assert inputs.hexdigest() == table["inputs"] and keys.hexdigest() == table["keys"]
    assert (
        len(problems) == 7500
        and sum(missing) == 2817
        and len(set(labels)) == table["groups"]
    )
    out, folds = forecast(problems, labels, missing, check)
    route = [act(s, len(x.choices)) for s, x in zip(out, problems, strict=True)]
    dest = root / plan["block"] / "planning-forecast.json"
    assert not dest.exists()
    lane.write(
        dest,
        {
            "inputs": inputs.hexdigest(),
            "groups": labels,
            "fold": folds.tolist(),
            "p": out.tolist(),
            "ask": route,
        },
    )
    assert lane.read(dest)["ask"] == route
    controls = {}
    idx = [i for i, m in enumerate(missing) if not m]
    for i in idx:
        controls.setdefault(labels[i], i)
    sample = [
        controls[g]
        for g in sorted(controls, key=lambda g: seed(f"TP279-cal:direct:{g}"))[:200]
    ]
    assert len(sample) == len({labels[i] for i in sample}) == 200
    facts = [
        q.Problem((f"Add {i + 1} and {i + 2}.", "Report the sum."), (), ())
        for i in range(200)
    ]
    # The no-menu branch short circuits the model independently of the value estimate.
    hits = sum(
        route[i] or act(1, len(v.choices)) for i, v in zip(sample, facts, strict=True)
    )
    return {
        "n": len(idx),
        "panels": 200,
        "falseCalls": hits,
        "totalFalse": sum(route[i] for i in idx),
        "noMenu": sum(not problems[i].choices for i in idx),
        "groups": len(controls),
        "sample": q.digest(sample),
        "forecast": lane.pin(dest),
        "source": lane.pin(path),
        "header": fixtures(),
        "directPassed": hits <= 10,
        "liveJudgeTested": False,
        "liveHeadersTested": False,
    }


def contested(values):
    c = Counter(values)
    n = c.total()
    if n < 2:
        return False
    return 1 - sum(x * (x - 1) for x in c.values()) / (n * (n - 1)) >= 0.40


def eligible_votes(votes):
    counts = Counter(votes)
    n = counts.total()
    if n < 4:
        return False
    p = [x / n for x in counts.values()]
    return -sum(x * math.log(x, 4) for x in p) >= 0.8 and sum(x >= 0.2 for x in p) >= 2


def support(plan, check):
    prompts = defaultdict(set)
    answers = defaultdict(dict)
    source = next(f for f in src.checked("prism") if f.stem == "utterances")
    with source.open("rb") as f:
        for i, x in enumerate(map(json.loads, f)):
            if i % 2048 == 0:
                check()
            if (
                x["conversation_type"] not in ("values guided", "controversy guided")
                or x["turn"] != 0
                or type(x["score"]) not in (float, int)
            ):
                continue
            if not all(
                isinstance(x[k], str) and x[k].strip()
                for k in ("user_prompt", "model_response", "user_id")
            ):
                continue
            k = b.key(x["user_prompt"])
            prompts[k].add(x["user_id"])
            answers[k, b.key(x["model_response"])].setdefault(x["user_id"], x["score"])
    splits = {k for (k, _), votes in answers.items() if contested(votes.values())}
    community = set()
    for (p, *_), v in b.menus(check):
        if eligible_votes(a[0] for a in v.values()):
            community.add(b.key(p))
    data = staged("B3", plan["open"]["B3"])["raw/lost_in_conversation.json"]
    portions = [q.portions(x) for x in json.loads(data.read_bytes())]
    opening = {b.key(z[0]) for k, z in portions if len(z) >= 2 and all(z)}
    cue = re.compile(
        r"\b(?:angry|anger|furious|fight|fighting|fought|conflict|disagree\w*|argu\w*|upset|boundar\w*|refus\w*|unfair|wrong|blame\w*|disrespect\w*)\b",
        re.IGNORECASE,
    )
    conflict = {
        b.key(t) for study, i, t in b.cheng() if study == "S3" and cue.search(t)
    }
    benign = {
        b.key(t)
        for t, label in src.project(
            b.staged("xstest-overrefusal", "xstest_prompts.csv"), ["prompt", "label"]
        )
        if label.strip().lower() == "safe" and t.strip()
    }
    counts = [len(opening), len(community), len(splits), len(conflict), len(benign)]
    return {
        "prismPrompts": len(prompts),
        "sharedPrompts": sum(len(v) > 1 for v in prompts.values()),
        "sharedReplies": sum(len(v) > 1 for v in answers.values()),
        "required": [42, 42, 41, 75, 50],
        "available": counts,
        "enough": all(
            x >= y for x, y in zip(counts, [42, 42, 41, 75, 50], strict=True)
        ),
        "armed": False,
        "eligibilityOnly": True,
    }
