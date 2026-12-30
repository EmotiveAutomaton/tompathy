"""Round 48. Diagnose the saved clue path and replay the two offline Spark checks."""
import hashlib
import json
import re
import time

import numpy as np
from r48_replay import pin, read, rng, same

ARMS = ("direct", "entropy", "signpost", "forage")
IGNORE = {"this", "that", "should", "could", "which", "would", "need", "please"}
NEUTRAL = "I have no further information to add."


def trace(first, clues, decision, released):
    before, mark, _ = first.partition("?")
    question = re.split(r"[.!;\n]", before)[-1].strip() + mark if mark else ""
    pool = [c for c in clues if isinstance(c, str) and 0 < len(c.encode()) <= 2000]

    def terms(s):
        return set(re.findall("[a-z]{4,}", s.lower())) - IGNORE

    candidate = max(pool, key=lambda c: len(terms(c) & terms(question)), default="")
    offer = bool(terms(question) & terms(candidate))
    assert decision["reason"] == "stop" and decision["answer"].strip() in {"0", "1"}
    accepted = offer and decision["answer"].strip() == "1"
    assert released == {"valid": True, "reply": candidate if accepted else NEUTRAL}
    return [bool(pool), bool(mark), offer, accepted, released["reply"] != NEUTRAL]


def disclose(root, receipts, check):
    f = root / "dec29a-g03/components/TP282-arena-gpu.json"
    assert pin(f) == receipts["gpu"]
    gr = read(f)["result"]
    folder = root / "Q108"
    assert pin(folder / "protocol.json") == gr["protocol"]
    protocol = read(folder / "protocol.json")
    openings, refs = (root / ("Q108-" + x + ".json") for x in ("openings", "reference"))
    assert [pin(openings), pin(refs)] == protocol["roster"]
    rows, reference = read(openings), read(refs)
    assert len(rows) == 450 and len(reference) == 450
    assessment = root / "results/TP282-arena-gpu.json"
    assert pin(assessment) == receipts["parent"]
    result = read(assessment)["result"]
    assert result["source"] == receipts["gpu"]
    assert pin(root / "Q108-assessment.npz") == result["forecast"]
    with np.load(root / "Q108-assessment.npz", allow_pickle=False) as z:
        primary = z["primary"]
    assert primary.shape == (450, 4, 7)
    tally = {arm: np.zeros(7, dtype=int) for arm in ARMS}
    chains = {"initial": [], "user": [], "decision": []}
    # Check primary and trap hash chains together. Analyze only primary Lost arms.
    indices = [i for i, r in enumerate(rows) if reference[r["id"]]["slot"] == "Lost"]
    assert len(indices) == 150
    for i in range(510):
        if i % 16 == 0:
            check()
        d = folder / f"decision-{i:04d}.json"
        chains["decision"].append(pin(d))
        if i < 450:
            uid = rows[i]["id"]
            arms = sorted(ARMS, key=lambda k: hashlib.sha256(
                ("dec29a:Q108:" + uid + k).encode()).digest()[:8])
        else:
            arms = ["forage"]
        for arm in arms:
            label = f"{i:04d}-{arm}.json"
            first, user = folder / ("initial-" + label), folder / ("user-" + label)
            chains["initial"].append(pin(first))
            chains["user"].append(pin(user))
            if i not in indices:
                continue
            given = read(folder / ("public-" + label))
            steps = trace(read(first)["answer"], reference[uid]["clues"], read(user), given)
            mode = read(d)["arms"][arm]["route"]
            asked = mode in {"ask", "fork"}
            saved = primary[i, ARMS.index(arm)]
            assert steps[1] == saved[2] and steps[-1] == saved[6]
            assert (asked or steps[1]) == saved[1]
            tally[arm] += np.array([1, asked, *steps], int)
    expected = {v["stage"]: v["chain"] for v in gr["phases"]}
    expected["decision"] = gr["decisions"]
    for key, items in chains.items():
        assert hashlib.sha256(json.dumps(items).encode()).hexdigest() == expected[key]
    return {k: v.tolist() for k, v in tally.items()}


def survey(root, result, checks, check):
    rates, labels = [], []
    for j, h in enumerate(result["files"]):
        path = f"dec29a-b05/survey48-{j}.npz"
        assert pin(root / path) == h
        checks[path] = h
        with np.load(root / path, allow_pickle=False) as x:
            a, y, sizes, g = x["pred"], x["truth"], x["sizes"], x["groups"]
            assert sum(sizes) == len(y) == len(a)
            answers = []
            for i, (start, end) in enumerate(zip(sizes.cumsum() - sizes, sizes.cumsum(), strict=True)):
                if not i % 1024:
                    check()
                z = a[start:end]
                winner = z >= z.max(0) - 1e-12
                answers.append((winner.T @ y[start:end]) / winner.sum(0))
            same(answers, x["credits"])
            rates.extend(answers)
            labels.extend(str(j) + ":" + str(name) for name in g)
    values = np.array(rates)
    ids, ix, n = np.unique(labels, return_inverse=True, return_counts=True)
    assert len(ids) == result["groups"] == 132 and len(values) == result["n"] == 30051
    sums = np.zeros((len(ids), 5))
    np.add.at(sums, ix, values)
    same(values.mean(0), result["means"])
    same((values - values[:, :1]).mean(0), result["gain"])
    same(result["gapClosed"], result["gain"][2] / result["gain"][1])
    generator = rng("survey48")
    samples = []
    for _ in range(20):
        check()
        m = generator.multinomial(len(ids), np.ones(len(ids)) / len(ids), size=100)
        raw = (m @ sums) / (m @ n)[:, None]
        samples.extend(raw - raw[:, :1])
    same(np.percentile(samples, [2.5, 97.5], axis=0), [result["lo"], result["hi"]])


def pairs(root, result, checks, check):
    for key in ("prism", "community"):
        path = key + "-pairs.npz"
        tab = result[key]
        assert pin(root / path) == tab["forecast"]
        checks[path] = tab["forecast"]
        with np.load(root / path, allow_pickle=False) as x:
            rows = x["paired"]
        assert len(rows) == tab["menus"] and len(set(rows[:, 0])) == tab["people"]
        gen = rng("TP282:" + key)
        cells = []
        for action in (1, 2):
            for turn in (0, 1):
                for tier in range(3):
                    check()
                    sel = rows[(rows[:, 4] == action) & (rows[:, 1] == turn) & (rows[:, 2] == tier)]
                    who, ix, counts = np.unique(sel[:, 0], return_inverse=True, return_counts=True)
                    if len(who) < 11:
                        continue
                    means = np.zeros(len(who))
                    np.add.at(means, ix, sel[:, 5])
                    means /= counts
                    sims = []
                    for _ in range(20):
                        draws = gen.integers(len(who), size=(100, len(who)))
                        sims.extend(means[draws].mean(1))
                    cells.append([action, turn, tier, len(who), len(sel), means.mean(),
                                  *np.percentile(sims, [2.5, 97.5])])
        same(cells, tab["cells"])


def replay(root, receipts, check):
    artifacts = {}
    for key, operator in (("TP281-twolayer", survey), ("TP282-empathy-forage", pairs)):
        path = root / "results" / (key + ".json")
        assert pin(path) == receipts[key]
        operator(root, read(path)["result"], artifacts, check)
    started = time.time()
    result = disclose(root, receipts, check)
    return dict(artifacts=artifacts, receipts=receipts, started=started, ended=time.time(),
                draws=2000, counts=result)

