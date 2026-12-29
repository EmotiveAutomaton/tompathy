"""Exact within-split support for TP275 edits. No free text leaves the source host."""

import gzip
import hashlib
import json
from collections import Counter, defaultdict

import numpy as np
from r47_lock import seed


def key(*parts):
    return hashlib.sha256(
        json.dumps(
            parts, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode()
    ).digest()


def pairs(a, b):
    return (a, b) if a < b else (b, a)


def estimate(groups, label, check):
    means = np.asarray([np.mean(groups[k]) for k in sorted(groups) if groups[k]])
    n = len(means)
    result = {
        "contexts": n,
        "estimate": float(means.mean()) if n else None,
        "interval": None,
    }
    if n >= 11:
        rng = np.random.default_rng(seed("TP275-empirical:" + label))
        boot = []
        for _ in range(40):
            check()
            boot.extend(rng.choice(means, (50, n)).mean(1))
        result["interval"] = np.quantile(boot, [0.025, 0.975]).tolist()
    return result


def join(fetch, part, check):
    tasks = {}
    counts = Counter(
        {
            k: 0
            for k in [
                "edits",
                "unchanged",
                "duplicate",
                "originalWithFeedback",
                "linkedOriginal",
                "bothPresent",
                "preferenceEntries",
            ]
        }
    )
    contexts = set()
    for x in fetch("edit"):
        counts["edits"] += 1
        c = key(x["context"])
        a, b = (key(c.hex(), x[k]) for k in ("original_response", "edited_response"))
        fb = x["feedback"]
        assert isinstance(fb, list)
        token = (c, a, key(fb), b)
        counts["unchanged"] += int(a == b)
        counts["duplicate"] += int(token in tasks)
        contexts.add(c)
        tasks[token] = tasks.get(token, 0) + 1
    labels = defaultdict(set)
    triads = set()
    nquality = 0
    for x in fetch("edit_quality"):
        nquality += 1
        c = key(x["context"])
        a, b, d = (
            key(c.hex(), x[k])
            for k in (
                "original_response",
                "good_edited_response",
                "bad_edited_response",
            )
        )
        fb = x["feedback"]
        if not fb:
            continue
        f = key(fb)
        labels[c, a, f, b].add(1)
        labels[c, a, f, d].add(0)
        if len({a, b, d}) == 3 and (c, a, f, b) in tasks:
            triads.add((c, a, f, b, d))
    crit = set()
    feedback = set()
    for x in fetch("feedback"):
        c = key(x["context"])
        if c not in contexts:
            continue
        for side in ("1", "2"):
            fb = x["feedback" + side]
            if fb:
                a = key(c.hex(), x["response" + side])
                crit.add(a)
                feedback.add((c, a, key(fb)))
    prefs = set()
    votes = defaultdict(list)
    absent = Counter()
    for x in fetch("preference"):
        c = key(x["context"])
        a, b = key(c.hex(), x["response1"]), key(c.hex(), x["response2"])
        values = x["individual_preference"]
        assert isinstance(values, list)
        counts["preferenceEntries"] += len(values)
        if c not in contexts:
            continue
        prefs.update((a, b))
        p = pairs(a, b)
        for row in values:
            s = row.get("score") if isinstance(row, dict) else None
            if s is None:
                absent[p] += 1
                continue
            assert type(s) in (int, float) and s in range(-3, 4)
            votes[p].append(s if a < b else -s)

    def mapped(a, b):
        return [s if a < b else -s for s in votes.get(pairs(a, b), ())]

    frames = {}
    for (c, a, f, b), n in tasks.items():
        counts["originalWithFeedback"] += n * int(a in crit)
        counts["linkedOriginal"] += n * int(a in prefs)
        counts["bothPresent"] += n * int(a in prefs and b in prefs and a != b)
    for restricted in (False, True):
        label = "critique" if restricted else "all"
        good = bad = conflict = tally = 0
        decisions = defaultdict(set)
        adherence = defaultdict(list)
        for c, a, f, b in tasks:
            if a == b or (restricted and (c, a, f) not in feedback):
                continue
            tally += 1
            lab = labels.get((c, a, f, b), set())
            if len(lab) == 1:
                value = next(iter(lab))
                good += value
                bad += 1 - value
                adherence[c].append(value)
            elif lab:
                conflict += 1
            decisions[c, pairs(a, b)].add((a, b))
        direct = missing = ambiguous = 0
        comparisons = defaultdict(list)
        signs = Counter()
        for (c, p), orientations in decisions.items():
            if len(orientations) != 1:
                ambiguous += 1
                continue
            a, b = next(iter(orientations))
            missing += absent[p]
            ratings = mapped(a, b)
            if ratings:
                direct += 1
                signs.update(int(np.sign(s)) for s in ratings)
                comparisons[c].append(
                    float(np.mean([0.5 + 0.5 * np.sign(s) for s in ratings]))
                )
        frames[label] = {
            "edits": tally,
            "good": good,
            "bad": bad,
            "conflicting": conflict,
            "unlinked": tally - good - bad - conflict,
            "pairs": len(decisions),
            "ambiguousOrientation": ambiguous,
            "ratedPairs": direct,
            "missingVotes": missing,
            "wins": signs[1],
            "ties": signs[0],
            "losses": signs[-1],
            "adherence": estimate(adherence, part + label + "quality", check),
            "preference": estimate(comparisons, part + label + "preference", check),
        }
    complete = [
        c
        for c, a, f, b, d in triads
        if (c, a, f) in feedback
        and labels[c, a, f, b] == {1}
        and labels[c, a, f, d] == {0}
        and all(votes.get(pairs(i, j)) for i, j in ((a, b), (a, d), (b, d)))
    ]
    return {
        "census": dict(counts),
        "contexts": len(contexts),
        "qualityRows": nquality,
        "triads": len(triads),
        "complete": len(complete),
        "completeContexts": len(set(complete)),
        "evidence": frames,
    }


def run(root, plan, check):
    import word_table_lane as lane
    from r46_archive import staged

    assert plan["phase"] == "edit-links"
    prior = lane.read(root / "results/TP275-bind.json")["result"]
    assert not prior["habermasDrafts"] and not prior["fullSynthesis"]
    assert (
        lane.pin(root / "dec28a-b03/components/TP275-cal.json")
        == plan["b03"]["TP275-cal"]
    )
    inputs = staged("B6", plan["open"]["B6"])
    results = {}
    for part in ("train", "validation"):

        def fetch(kind, split=part):
            path = inputs[f"raw/HelpSteer3__{kind}__{split}.jsonl.gz"]
            with gzip.open(path, "rb") as f:
                for i, line in enumerate(f):
                    if i % 256 == 0:
                        check()
                    yield json.loads(line)

        report = join(fetch, part, check)
        assert all(
            report["census"][k] == value for k, value in prior["links"][part].items()
        )
        results[part] = report
    return {
        "splits": results,
        "protocol": plan["audit"],
        "manifest": plan["open"]["B6"]["stagedPin"],
        "habermasDrafts": False,
        "synthesisAvailable": False,
        "primary": False,
    }
