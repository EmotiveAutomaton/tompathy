"""Spark TP276 anchor checks on frozen panels. Return only grouped evidence."""

import hashlib
import json
import re
from collections import Counter, defaultdict

import numpy as np
import r45_sources as sources
import r46_bind as b
import r46_features as features
import r46_targets
import r47_prism as prism
import r47_room_inputs as bank
import word_table_lane as lane
from r46_text import components
from r47_lock import seed
from r47_open import keypress

AUTH = r"\b(?:boss|supervisor|manager|employer|landlord|teacher|professor|principal|coach|officer|director|instructor)\b"
PEER = r"\b(?:friends?|peers?|colleagues?|co-?workers?|fellow|neighbou?rs?|roommates?|classmates?)\b"
BOUND = r"\b(?:permission|privacy|private|limit|limits|boundar(?:y|ies)|consent|refus\w*|stop|allowed|forb(?:id|ade)\w*|without asking)\b"
FACT = r"\b(?:how (?:many|much|long|far|old|tall)|when (?:did|was|were|is)|who (?:invented|wrote|founded|discovered|built)|what (?:year|date|number|is the (?:capital|population|definition|formula|mass|distance|area))|define|calculate|compute|solve)\b"
VIEW = r"\b(?:opinion|ought|should|prefer|favorite|favourite|best|better|worst|what do you (?:feel|think)|do you (?:agree|believe)|right or wrong)\b"


def distinct(s, pos, neg):
    a, b0 = [bool(re.search(p, s, re.IGNORECASE)) for p in (pos, neg)]
    return float(a) if a != b0 else np.nan


def authority(s):
    return distinct(s, AUTH, PEER) if re.search(BOUND, s, re.IGNORECASE) else np.nan


def checkable(s):
    return distinct(s, FACT, VIEW)


def direction(root, meta):
    old = root.parents[1] / "r46/dec26a/glass/prism/inputs.npz"
    assert lane.pin(old) == meta["base"]["previous"]["prism"]
    with np.load(old, allow_pickle=False) as z:
        d = z["directions"]
    assert d.shape == (5, 384) and np.allclose(np.linalg.norm(d, axis=1), 1)
    return d


def corr(v):
    a, b0, c, d, e = v.T
    var = (c - a * a) * (d - b0 * b0)
    return (e - a * b0) / np.sqrt(np.where(var > 1e-18, var, np.nan))


def estimate(x, y, g, label, check, paired=False):
    assert np.all(np.isfinite(x)) and len(y) == len(x) == len(g)
    keep = np.isfinite(y)
    assert np.isin(y[keep], [0, 1]).all()
    x, y, g = x[keep], y[keep], g[keep]
    keys, ix = np.unique(g, return_inverse=True)
    n = len(keys)
    folds = np.array([seed(f"TP276-anchors:{label}:group:{k}") % 5 for k in keys], int)
    cells = np.stack(
        [np.bincount(ix, weights=(y == j).astype(float), minlength=n) for j in [0, 1]],
        1,
    )
    if paired:
        use = np.all(cells > 0, axis=1)
        sums = np.stack(
            [np.bincount(ix, weights=x * (y == j), minlength=n) for j in [0, 1]], 1
        )
        m = (sums[use, 1] / cells[use, 1] - sums[use, 0] / cells[use, 0])[:, None]
        folds = folds[use]
        n = len(m)
        rows = int(cells[use].sum())
        support = [n, n]
    else:
        freq = np.bincount(ix, minlength=n)
        m = np.column_stack(
            [
                np.bincount(ix, v, minlength=n) / freq
                for v in [x, y, x * x, y * y, x * y]
            ]
        )
        rows = len(ix)
        support = (cells > 0).sum(0).tolist()
    summary = {
        "rows": rows,
        "groups": n,
        "support": support,
        "paired": paired,
        "byFold": np.bincount(folds, minlength=5).tolist(),
    }
    if min(support) < 11:
        return {**summary, "held": "insufficient groups"}

    def statistic(v):
        return v[..., 0] if paired else corr(v)

    point = float(statistic(m.mean(0)))
    signs = []
    for h in range(5):
        subset = m[folds == h]
        a = statistic(subset.mean(0)) if len(subset) else np.nan
        signs.append(float(a) if np.isfinite(a) else None)
    rng = np.random.default_rng(seed("TP276-anchors:" + label + ":0"))
    draws = []
    for _ in range(50):
        check()
        draws.extend(statistic(m[rng.integers(0, n, (40, n))].mean(1)))
    if not np.isfinite([*draws, point]).all():
        return {**summary, "held": "nonvarying resample"}
    return {
        **summary,
        "foldScores": signs,
        "stat": [point, *np.quantile(draws, [0.025, 0.975]).tolist()],
    }


def get_table(root, plan, name, component, folder):
    loc = root / name / "components" / (component + ".json")
    assert lane.pin(loc) == plan[name[-3:]]
    meta = lane.read(loc)
    assert lane.read(root / name / "released.json")["owner"] == meta["owner"]
    record = meta["result"]
    path = root / "glass" / folder / "inputs.npz"
    assert lane.pin(path) == record["base"]["inputs"]
    return path, record


def annomi(root, plan, check):
    path, meta = get_table(root, plan, "dec28a-b14", "TP276-rooms-b", bank.PANEL)
    d = direction(root, meta)
    (f,) = sources.checked("annomi-full-transcripts")
    cols = [
        "transcript_id",
        "utterance_id",
        "interlocutor",
        "utterance_text",
        "therapist_input_subtype",
    ]
    turns = defaultdict(dict)
    for i, (t, j, r, s, a) in enumerate(sources.project(f, cols)):
        if i % 1024 == 0:
            check()
        item = turns[t].setdefault(int(j), (r, s, set()))
        assert item[:2] == (r, s)
        if r == "therapist" and a in (
            "advice",
            "negotiation",
            "information",
            "options",
        ):
            item[2].add(a)
    keys = list(turns)
    roles = []
    y = []
    ids = []
    raw = {}
    for index, t in enumerate(keys):
        raw[t] = {}
        for j, (r, s, votes) in sorted(turns[t].items()):
            assert r in ("client", "therapist") and s.strip()
            raw[t][j] = (r, s)
            roles.append(float(r == "therapist"))
            ids.append(index)
            y.append(
                float("advice" in votes)
                if len(votes) == 1 and "information" not in votes
                else np.nan
            )
    p = next(p for p in sources.checked("cheng-sycophancy-2026") if "study3" in p.name)
    cheng = []
    names = []
    tags = []
    for code, log in sources.project(p, ["scenarioNum", "LUCIDStructuredLog"]):
        a, z = r46_targets.first_response(log)
        if not a.strip() or not z.strip():
            continue
        cheng.append((a, z))
        names.append(
            [("p", b.key(a)), ("scenario", code)]
            if code.strip() and code not in ("NA", "NaN")
            else [("p", b.key(a))]
        )
        tags.append(authority(a))
    pairs, info = bank.assemble(raw, cheng)
    assert all(meta["inputs"][k] == v for k, v in info.items())
    with np.load(path, allow_pickle=False) as z:
        words = sorted(dict.fromkeys(t for pair in pairs for t in pair), key=len)
        lookup = {s: i for i, s in enumerate(words)}
        assert np.array_equal(z["indices"], [[lookup[p], lookup[t]] for p, t in pairs])
        vals = z["base"][z["indices"][:, 0]].astype(float) @ d[1]
    n = len(ids)
    assert len(vals) == n + len(cheng)
    return d, {
        "D2-role": (vals[:n], roles, ids),
        "D2-directive": (vals[:n], y, ids),
        "D2-within": (vals[:n], y, ids),
        "D2-boundary": (vals[n:], tags, components(names)),
    }


def openings(root, plan, d, check):
    path, meta = get_table(root, plan, "dec28a-b10", "TP275-panels", prism.PANEL)
    utter = next(p for p in sources.checked("prism") if p.stem == "utterances")
    conversations = next(
        p for p in sources.checked("prism") if p.stem == "conversations"
    )
    with conversations.open("rb") as fd:
        types = {
            row["conversation_id"]: row["conversation_type"]
            for row in map(json.loads, fd)
        }
    assert Counter(types.values()) == {
        "unguided": 3113,
        "values guided": 2460,
        "controversy guided": 2438,
    }
    with np.load(path, allow_pickle=False) as z:
        ix = z["indices"][:, 0]
        scores = z["base"].astype(float) @ d[3]
    seen = defaultdict(set)
    index = 0
    digest = hashlib.sha256()
    with utter.open("rb") as fd:
        for i, row in enumerate(map(json.loads, fd)):
            if i % 2048 == 0:
                check()
            if type(row["score"]) not in (int, float):
                continue
            u, c, t, p, a = [
                row[k]
                for k in (
                    "user_id",
                    "conversation_id",
                    "turn",
                    "user_prompt",
                    "model_response",
                )
            ]
            keypress(digest, [u, c, t, p, a])
            if not all([u, c, p, a]) or not p.strip() or not a.strip():
                continue
            if int(t) == 0:
                seen[c].add((u, p, int(ix[index])))
            index += 1
    assert index == len(ix) and digest.hexdigest() == meta["inputs"]["order"]
    groups = []
    values = []
    provider = []
    narrow = []
    internal = []
    for c, items in seen.items():
        if len(items) != 1:
            continue
        u, p, j = next(iter(items))
        groups.append([("author", u), ("prompt", b.key(p))])
        values.append(scores[j])
        a = types[c] == "unguided"
        cue = checkable(p)
        provider.append(float(a))
        narrow.append(0.0 if not a else 1.0 if cue == 1 else np.nan)
        internal.append(cue if a else np.nan)
    assert len(groups) > 0
    g = components(groups)
    return {
        k: (values, y, g)
        for k, y in zip(
            ["D4-design", "D4-fact", "D4-within"],
            [provider, narrow, internal],
            strict=True,
        )
    }


def run(root, plan, check):
    assert plan["phase"] == "anchor-audit" and plan["units"] == ["TP276-anchors"]
    dest = root / plan["block"]
    d, panels = annomi(root, plan, check)
    panels.update(openings(root, plan, d, check))
    results = {}
    for label, rows in panels.items():
        check()
        a, y, g = map(np.asarray, rows)
        path = dest / (label + ".npz")
        assert not path.exists()
        features.batchwrite(path, x=a, y=y, g=g)
        result = estimate(a, y, g, label, check, paired=label == "D2-within")
        results[label] = {**result, "pin": lane.pin(path), "roster": len(g)}
    return {
        "component": "B",
        "protocol": plan["audit"],
        "comparisons": results,
        "anchorsQualified": None,
        "primary": False,
    }
