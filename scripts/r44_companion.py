"""Descriptive controls and held-room forecasts. No future turns in predictors."""

import hashlib
import json
import re
from collections import Counter, defaultdict

import numpy as np
import word_table_lane as lane
from r44_cal import cadence, center, cv_room, receipt
from r44_lock import seed
from r44_meetings import NO, PROPOSE, YES, checkpoints, grouped, load
from r44_test import interval


def mechanism(root):
    z, c, _ = cadence(root, True)
    out = {}
    for name, sub in [
        ("all", c >= 0),
        ("ami", z[:, 0] == 0),
        ("icsi", z[:, 0] == 1),
        ("multi", z[:, 9] > 1),
    ]:
        a, b = z[:, 6], z[:, 7]
        groups = a + 2 * b
        keep = (
            np.minimum.reduce(
                [np.bincount(c, (sub & (groups == j)).astype(float)) for j in range(3)]
            )
            >= 3
        )
        ix = sub & keep[c]
        if sum(keep) < 11:
            out[name] = None
            continue
        # Reparametrize so the first coefficient is disagreement minus overlap.
        x = np.column_stack(
            [
                groups == 2,
                np.isin(groups, [1, 2]),
                groups == 3,
                z[:, 2:5],
                np.eye(4)[z[:, 5].astype(int), 1:],
            ]
        )
        out[name] = interval(
            center(x[ix], c[ix]),
            center(z[ix, 8], c[ix]),
            c[ix],
            "TP246-mechanism" + name,
            z[ix, 0],
        )
    return out


IGNORE = {
    "from",
    "been",
    "will",
    "that",
    "could",
    "they",
    "there",
    "want",
    "like",
    "with",
    "then",
    "does",
    "have",
    "going",
    "what",
    "would",
    "where",
    "were",
    "here",
    "when",
    "some",
    "other",
    "about",
    "think",
    "should",
    "this",
    "just",
    "know",
    "which",
    "really",
    "need",
    "into",
    "okay",
    "don",
    "make",
    "much",
    "maybe",
    "actually",
    "well",
    "yeah",
    "your",
    "right",
    "these",
    "because",
    "their",
    "more",
    "than",
    "kind",
    "sort",
    "something",
}


def terms(text):
    return set(re.findall("[a-z]{4,}", text)) - IGNORE


OBJ = r"^(?:(?:well|yeah|yes|okay|um|uh) )?(?:no\b|but\b|wait\b|not\b|why\b|instead\b|i (?:disagree|don.t|would rather)|what about|couldn.t|how about|let.s go back)"


def cases(seq, check):
    keys = [terms(t[5]) for t in seq]
    end = max(t[1] for t in seq)
    past = defaultdict(list)
    issue = defaultdict(list)
    volume = Counter()
    role = Counter()
    window = defaultdict(list)
    pos = 0
    for j, u in checkpoints(seq):
        post = seq[j]
        p = post[2]
        threshold = post[1] + 15.0
        while pos < j:
            v = seq[pos]
            past[v[2]].append(pos)
            if re.search(NO, v[5]) or re.search(
                r"\b(?:must|need|can.t|won.t|cannot|problem)\b", v[5]
            ):
                issue[v[2]].append(pos)
            if re.search(PROPOSE, v[5]):
                role[v[2]] += 1
            volume[v[2]] += v[3]
            if pos and v[2] != seq[pos - 1][2]:
                window[v[2], seq[pos - 1][2]].append(pos)
            pos += 1

        # Long overlapping turns that have yet to finish are censored.
        def safe(indices, cut=threshold):
            return [i for i in indices if seq[i][1] <= cut]

        prior = safe(past[u])
        if not prior:
            continue
        valid = [i for i in range(j) if seq[i][1] <= threshold]
        after = []
        for v in seq[j + 1 :]:
            if v[0] > threshold:
                break
            if v[1] <= threshold:
                after.append(v)
        pair = safe(window[u, p])
        reverse = safe(window[p, u])
        obs = [i for i in pair if seq[i - 1][1] <= threshold]
        first = np.array(
            [
                1.0,
                sum(seq[i][3] for i in prior) / max(1, sum(seq[i][3] for i in valid)),
                sum(bool(re.search(PROPOSE, seq[i][5])) for i in prior) / len(prior),
                np.log1p(post[1]),
            ]
        )
        dyad = np.array(
            [
                np.log1p(len(pair)),
                np.log1p(len(reverse)),
                np.log1p(sum(bool(re.search(NO, seq[i][5])) for i in obs)),
                sum(len(keys[i] & keys[i - 1]) for i in obs) / max(1, len(obs)),
            ]
        )
        third = {seq[i][2] for i in valid} - {u, p}
        support = {
            v[2] for v in after if v[2] in third and (re.fullmatch(YES, v[5]) or v[6])
        }
        concentration = len(support) / max(1, len(third))
        unresolved = 0
        for k in safe(issue[u])[-10:]:
            if keys[k] & keys[j] and not any(
                k < i and keys[i] & keys[k] for i in safe(past[p])[-20:]
            ):
                unresolved += 1
        silent = float(not any(v[2] == u for v in after))
        inactive = np.log1p(max(0.0, post[1] - seq[prior[-1]][1]))
        own = np.array([np.log1p(unresolved), silent, inactive])
        room = np.r_[own, concentration, concentration * own]
        # No outcome tokens are used in any preceding feature.
        target = any(
            t[0] >= end * 2 / 3
            and t[2] == u
            and keys[i] & keys[j]
            and (re.search(OBJ, t[5]) or re.search(PROPOSE, t[5]))
            for i, t in enumerate(seq)
        )
        yield np.r_[first, dyad], room, int(target)


def frozen_folds(grouping, folds):
    # Union-find representatives can change when sets iterate in a new process.
    # Each frozen representative is itself a meeting in the original component.
    by_component = {}
    for key, value in folds.items():
        if key in grouping:
            group = grouping[key]
            assert group not in by_component
            by_component[group] = value
    assert set(by_component) == set(grouping.values())
    return {key: by_component[group] for key, group in grouping.items()}


def room(root, check):
    assert (
        lane.pin(root / "meeting-folds.json") == receipt(root, "TP250-bind")["foldPin"]
    )
    folds = lane.read(root / "meeting-folds.json")
    rows = []
    clusters = []
    corpus = []
    split = []
    for tag, corp in load(root).items():
        grouping = grouped(corp)
        assignments = frozen_folds(grouping, folds)
        for key, seq in corp.items():
            check()
            for item in cases(seq, check):
                rows.append(item)
                clusters.append(key)
                corpus.append(tag)
                split.append(assignments[key])
    x, r, y = map(np.array, zip(*rows, strict=True))
    f = np.array(split)
    assert len(np.unique(f)) == 5
    losses = cv_room(x, r, y, f)
    own = cv_room(x, r[:, :3], y, f)[:, 2]
    out = {}
    for tag in ("all", "ami", "icsi"):
        sub = np.array(corpus) == tag if tag != "all" else y >= 0
        names, ids = np.unique(np.array(clusters)[sub], return_inverse=True)
        assert len(names) >= 11
        diff = np.column_stack(
            [
                losses[:, 1] - losses[:, 2],
                losses[:, 0] - losses[:, 1],
                own - losses[:, 2],
            ]
        )[sub]
        count = np.bincount(ids)
        sums = np.stack([np.bincount(ids, v) for v in diff.T], axis=1)
        g = np.random.default_rng(seed("TP250-room" + tag))
        draw = g.integers(len(names), size=(2000, len(names)))
        ci = np.quantile(
            sums[draw].sum(1) / count[draw].sum(1)[:, None], [0.025, 0.975], axis=0
        )
        out[tag] = {
            "cases": int(sub.sum()),
            "meetings": len(names),
            "loss": losses[sub].mean(0).tolist(),
            "gain": diff.mean(0).tolist(),
            "interval": ci.T.tolist(),
        }
    return out


def rapid(root, check):
    from r44_reserve import sync
    from r44_text import ordered, read_text

    src, v = ordered(root)
    p, t, u = src["p"], src["t"], src["u"]
    edges = set(np.flatnonzero(np.isfinite(v)))
    frame = []
    for j, k in enumerate(p):
        if k not in edges:
            continue
        i = p[k]
        if 0 < t[j] - t[k] < 120 and 0 < t[k] - t[i] < 120 and u[i] == u[j] != u[k]:
            frame.append((i, k, j))
    texts = read_text({j for q in frame for j in q}, check)
    return sync(
        {
            n: [
                (
                    t[i],
                    u[i],
                    len(texts[i].split()),
                    bool(re.search(NO, texts[i].lower().strip())),
                )
                for i in x
            ]
            for n, x in enumerate(frame)
        }
    )


def cmv(w, check):
    # Match existing TP137 reply ranks without reopening any platform identity fields.
    from r44_text import AREA, JUDGE, clean

    folder = AREA / "20261203-r40/winning-args-corpus"
    pin = lane.read(w / "cards/TP127-intake/result.json")["markerPin"]
    assert lane.pin(folder / "STAGED.json") == pin
    path = folder / "utterances.jsonl"
    assert lane.pin(path) == next(
        a["sha256"]
        for a in lane.read(folder / "STAGED.json")["files"]
        if a["path"] == path.name
    )
    threads = defaultdict(list)
    opening = {}
    with path.open("rb") as f:
        for i, row in enumerate(map(json.loads, f)):
            if i % 8192 == 0:
                check()
            key = row["root"]
            tt = row["timestamp"]
            if key == row["id"]:
                opening[hashlib.sha256(("Q64:41:" + str(key)).encode()).hexdigest()] = (
                    key
                )
            if row["reply-to"] == key:
                threads[key].append(
                    (
                        tt if isinstance(tt, (float, int)) and tt > 0 else float("inf"),
                        row["id"],
                        row["text"] or "",
                    )
                )
    assert sum(map(len, threads.values())) == 53628
    q = w / "jobs/Q64"
    assert (
        lane.pin(q / "done.json")
        == "9b2dbd27170faf13a08b39b253756dd23bf402c2c35e8b94b0cad948b7c41e05"
    )
    meta = lane.read(q / "done.json")
    ratings = {}
    if not opening:
        return {"eligible": False, "reason": "No initial posts in the scored roster."}
    for n, (k, h) in enumerate(meta["batches"].items()):
        if n % 100 == 0:
            check()
        f = q / meta["batchDirectory"] / k
        assert lane.pin(f) == h
        with np.load(f) as z:
            ids = z["id"].tolist()
            use = [j for j, k in enumerate(ids) if k in opening]
            if use:
                ten = z["ten"]
                for j in use:
                    ratings[opening[ids[j]]] = ten[j, [5, 7]]
    if len(ratings) < 11:
        return {"eligible": False, "reason": "Insufficient Q64 opening coverage."}
    thresholds = np.quantile(list(ratings.values()), 2 / 3, axis=0)
    # Unique thread matching via the TP137 ordered lengths and reply ranks.
    folder = w / "cards/TP137-intake"
    assert (
        lane.pin(folder / "rows.npz")
        == lane.read(folder / "result.json")["privateTablePin"]
    )
    z = np.load(folder / "rows.npz")
    size, rank, word, owner = z["thread_size"], z["rank"], z["words"], z["thread"]
    bysize = defaultdict(list)
    for k, l in threads.items():
        l.sort()
        bysize[len(l)].append(k)
    rows = []
    mapped = {}
    for g in np.unique(owner):
        ix = np.flatnonzero(owner == g)
        keys = [
            key
            for key in bysize[size[ix[0]]]
            if all(len(threads[key][rank[j] - 1][2].split()) == word[j] for j in ix)
        ]
        if len(keys) == 1:
            mapped[g] = keys[0]
    freq = Counter(mapped.values())
    for g, key in mapped.items():
        if (
            freq[key] > 1
            or key not in ratings
            or not np.any(ratings[key] >= thresholds)
        ):
            continue
        for i in np.flatnonzero(owner == g):
            t = clean(threads[key][rank[i] - 1][2])
            m = bool(re.search(JUDGE, t))
            r = bool(
                re.search(
                    r"\b(?:cost|trade.?off|mechanism|benefit|incentive|consequence|risk|solution|practical|effective|alternative|option|instead)\w*\b",
                    t,
                )
                and re.search(r"\b(?:if|unless|would|could|either|otherwise)\b", t)
            )
            if not (m or r):
                continue
            polite = bool(
                re.search(
                    r"\b(?:thanks?|please|agree|appreciate|respect|understand|fair point)\b",
                    t,
                )
            )
            rows.append((i, g, int(r and not m), np.log1p(word[i]), polite))
    if len(rows) < 11:
        return {"eligible": False, "reason": "Sparse matched replies."}
    ix, c, a, l, p = np.asarray(rows).T
    # Restrict to coarse exact common support. Fit log length inside strata.
    bands = np.floor(l * 2) * 2 + p
    shared = np.intersect1d(bands[a == 1], bands[a == 0])
    keep = np.isin(bands, shared)
    if any(len(set(c[keep & (a == i)])) < 11 for i in (0, 1)):
        return {"eligible": False, "reason": "Sparse matched discussions."}
    x = np.column_stack([a, np.ones(len(c)), l, bands[:, None] == shared[None, 1:]])
    y = z["award"][ix.astype(int)].astype(float)
    return {
        "eligible": True,
        "scored": len(ratings),
        "matched": len(mapped),
        "effect": interval(x[keep], y[keep], c[keep], "TP247-cmv"),
    }


def run(w, root, unit, check):
    return {
        "TP250-room": lambda: room(root, check),
        "TP247-cmv": lambda: cmv(w, check),
        "TP246-mechanism": lambda: mechanism(root),
        "TP246-rapid": lambda: rapid(root, check),
    }[unit]()
