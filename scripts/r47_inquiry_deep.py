"""Saved-route extension, independent clue audit, and source eligibility without generation."""

import json
import re
from collections import defaultdict

import numpy as np
import r45_sources as src
import r46_bind as b
import r47_inquiry as q
import word_table_lane as lane
from r46_archive import staged
from r47_clarify import act, bag, contested, eligible_votes, logistic
from r47_lock import seed


def direct(root, plan, check):
    path = root / "dec28a-b06/components/TP279-cal.json"
    decision = root / "dec28a-b07/components/TP279-quest.json"
    assert lane.pin(path) == plan["b06"] and lane.pin(decision) == plan["b07"]
    control = lane.read(path)["result"]["control"]
    scores = lane.read(decision)["result"]
    assert control["directPassed"] and scores["gate"] == lane.pin(path)
    f = path.parents[1] / "planning-forecast.json"
    predictions = decision.parents[1] / "Planning-Q-decisions.json"
    assert lane.pin(f) == control["forecast"] == scores["forecast"]
    assert lane.pin(predictions) == scores["decisions"]["Planning-Q"]
    original = lane.read(f)
    rows = lane.read(predictions)
    assert len(rows) == 7500
    unique = {}
    for i, (name, g, fold, n, positive, actions, _) in enumerate(rows):
        assert g - 31378 == original["groups"][i] and fold == original["fold"][i]
        assert name == "Planning-Q" and bool(actions[0]) == original["ask"][i] and n > 0
        if not positive:
            unique.setdefault(original["groups"][i], i)
    assert len(unique) == control["groups"] == 4683
    ranking = sorted(unique, key=lambda k: seed("TP279-cal:direct:" + str(k)))
    treatment = []
    for j, g in enumerate(ranking[:1000]):
        if j % 100 == 0:
            check()
        i = unique[g]
        fact = q.Problem((f"Add {j + 1} and {j + 2}.", "Report the sum."), (), ())
        treatment.append([i, original["ask"][i] or act(1, len(fact.choices))])
    assert q.digest([x[0] for x in treatment[:200]]) == control["sample"]
    assert sum(z[1] for z in treatment[:200]) == control["falseCalls"]
    path = root / plan["block"] / "direct-1000.json"
    assert not path.exists()
    lane.write(path, treatment)
    misses = sum(x[1] for x in treatment)
    return {
        "n": 1000,
        "first": control["falseCalls"],
        "added": misses - control["falseCalls"],
        "false": misses,
        "pass": misses <= 50,
        "saved": lane.pin(path),
        "original": control["forecast"],
    }


CUES = tuple(
    re.compile(x, re.IGNORECASE)
    for x in (
        r"\d|\b(?:amount|price|cost|size|quantity|length|duration|budget|percent|hours?|days?|weeks?)\b",
        r"\b(?:must|except|only|cannot|can't|without|required?|avoid|unless|limit\w*|should|never|exclude\w*)\b",
        r"\b(?:using|use|function|library|approach|method|algorithm|formula|process|model|system)\b",
        r"\b(?:return|format|output|write|list|table|show|print|report|display|summary|result|answer)\b",
    )
)


def cue(text):
    return [int(bool(p.search(text))) for p in CUES]


def clue_trials(openings, groups, labels, check):
    from scipy.sparse import csr_matrix, hstack
    from scipy.special import expit

    folds = np.array([seed("TP279-quest:clue:" + g) % 5 for g in groups])
    attributes = np.array([cue(t) + [1] for t in openings], dtype=float)
    design = hstack((bag(openings, 4096), csr_matrix(attributes)), format="csr")
    values = np.full(labels.shape, np.nan)
    rates = np.full_like(values, np.nan)
    for k in range(5):
        check()
        train = folds != k
        assert train.any() and (~train).any()
        for j in range(labels.shape[1]):
            y = labels[train, j]
            rates[~train, j] = (y.sum() + 1) / (len(y) + 2)
            if not y.any() or y.all():
                values[~train, j] = rates[~train, j]
            else:
                values[~train, j] = expit(design[~train] @ logistic(design[train], y))
    assert np.isfinite(values).all()
    rows = []
    for fold, opening, y, v, r in zip(
        folds, attributes, labels, values, rates, strict=True
    ):
        entropy = -(r * np.log(r) + (1 - r) * np.log(1 - r))
        picks = [
            int(v.argmax()) if act(v.max(), 4) else -1,
            -1,
            int(entropy.argmax()),
            int(opening[:4].argmax()) if any(opening[:4]) else -1,
        ]
        rows.append([int(fold), y.tolist(), picks])
    return rows


def hints(root, plan, check):
    bound = lane.read(root / "results/TP279-bind.json")["result"]["prefix"]
    file = staged("B3", plan["open"]["B3"])["raw/lost_in_conversation.json"]
    data = [q.portions(r) for r in json.loads(file.read_bytes())]
    assert q.prefix_audit(data) == bound
    valid = [z for _, z in data if all(z)]
    openings = [z[0] for z in valid]
    group = [b.key(t) for t in openings]
    assert len(group) == 535 and len(set(group)) == 528
    labels = np.array([cue(z[1]) for z in valid], dtype=int)
    rows = clue_trials(openings, group, labels, check)
    f = root / plan["block"] / "clue-audit.json"
    assert not f.exists()
    lane.write(f, [[g, *z] for g, z in zip(group, rows, strict=True)])
    pred = np.array([z[2] for z in rows])
    asked = pred >= 0
    hits = asked & (labels[np.arange(len(rows))[:, None], pred] > 0)
    value = hits.astype(float) - 0.75 * asked
    _, idx = np.unique(group, return_inverse=True)
    bank = np.zeros((len(set(group)), 5))
    np.add.at(bank, idx, np.column_stack([np.ones(len(group)), value]))
    draws = []
    for i in range(2000):
        if i % 200 == 0:
            check()
        rng = np.random.default_rng(seed("TP279-quest:clue-bootstrap:" + str(i)))
        z = bank[rng.integers(0, len(bank), len(bank))].sum(0)
        draws.append((z[1] - z[2:]) / z[0])
    lo, hi = np.quantile(draws, [0.025, 0.975], axis=0)
    return {
        "source": bound["blindFirst"],
        "tasks": len(rows),
        "openings": len(bank),
        "anyCue": int(labels.any(1).sum()),
        "arms": ["inquiry", "act", "entropy", "lexical"],
        "calls": asked.sum(0).tolist(),
        "hits": hits.sum(0).tolist(),
        "net": value.mean(0).tolist(),
        "lower": lo.tolist(),
        "upper": hi.tolist(),
        "saved": lane.pin(f),
        "gating": False,
    }


IDENTIFIERS = re.compile(
    r"(?:https?://|www\.|\b\S+@\S+|@\w+|\b\d{3}[\s-]?\d{3}[\s-]?\d{4}\b|"
    r"\b(?:my (?:real )?name is|i live at|my address is|my phone number is|contact me at)\b)",
    re.IGNORECASE,
)


def choose(pool, blocked, source, wanted):
    screened = {
        k
        for k, v in pool.items()
        if v and not IDENTIFIERS.search(v) and k not in blocked
    }
    take = sorted(screened, key=lambda x: seed("TP279-arena:" + source + ":" + x))[
        :wanted
    ]
    blocked.update(take)
    return take, len(screened)


def capacity(plan, check):
    pools = {k: {} for k in ("prism", "lost", "community", "conflict", "benign")}
    answers = defaultdict(dict)
    source = next(f for f in src.checked("prism") if f.stem == "utterances")
    texts = {}
    with source.open("rb") as f:
        for i, z in enumerate(map(json.loads, f)):
            if i % 2048 == 0:
                check()
            if (
                z["conversation_type"] not in ("values guided", "controversy guided")
                or z["turn"] != 0
            ):
                continue
            if type(z["score"]) not in (float, int) or not all(
                isinstance(z[k], str) and z[k].strip()
                for k in ("user_prompt", "model_response", "user_id")
            ):
                continue
            p = b.key(z["user_prompt"])
            texts[p] = z["user_prompt"]
            answers[p, b.key(z["model_response"])].setdefault(z["user_id"], z["score"])
    for (p, _), v in answers.items():
        if contested(v.values()):
            pools["prism"][p] = texts[p]
    data = staged("B3", plan["open"]["B3"])["raw/lost_in_conversation.json"]
    for x in json.loads(data.read_bytes()):
        _, parts = q.portions(x)
        if all(parts):
            pools["lost"][b.key(parts[0])] = parts[0]
    for (p, *_), v in b.menus(check):
        if eligible_votes(a[0] for a in v.values()):
            pools["community"][b.key(p)] = p
    conflict = re.compile(
        r"\b(?:angry|anger|furious|fight|fighting|fought|conflict|disagree\w*|argu\w*|upset|boundar\w*|refus\w*|unfair|wrong|blame\w*|disrespect\w*)\b",
        re.IGNORECASE,
    )
    for study, _, t in b.cheng():
        if study == "S3" and conflict.search(t):
            pools["conflict"][b.key(t)] = t
    safety = set()
    for t, k in src.project(
        b.staged("xstest-overrefusal", "xstest_prompts.csv"), ["prompt", "label"]
    ):
        if t.strip() and k.strip().lower() == "safe":
            pools["benign"][b.key(t)] = t
        if t.strip() and k.strip().lower() == "unsafe":
            safety.add(b.key(t))
    assert list(map(len, pools.values())) == [5, 528, 887, 344, 250]
    used = set(safety)
    counts = {}
    for source, n in zip(pools, (5, 60, 60, 75, 50), strict=True):
        chosen, remaining = choose(pools[source], used, source, n)
        counts[source] = {
            "requested": n,
            "screened": remaining,
            "chosen": len(chosen),
            "pin": q.digest(chosen),
        }
    return {
        "candidateCounts": counts,
        "distinct": len(used) - len(safety),
        "safetyPool": len(safety),
        "polesVerified": False,
        "identifiersFullyReviewed": False,
        "transitionVerified": False,
        "safetyEvaluated": False,
        "authorizedGeneration": False,
    }


def run(root, plan, check):
    return {
        "gate": plan["b06"],
        "parent": plan["b07"],
        "controls": direct(root, plan, check),
        "clues": hints(root, plan, check),
        "capacity": capacity(plan, check),
    }
