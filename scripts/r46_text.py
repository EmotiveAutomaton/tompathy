"""TP271 paired context and response panels, with a separate frozen-direction audit."""

import json
import re
from collections import Counter, defaultdict

import numpy as np
import word_table_lane as lane
from r46_bind import HARM, checked_file, dice_rows, key, menus, old
from r46_dials import fit, fixture
from r46_features import batchwrite, encode
from r46_lock import seed


def conflict(votes):
    v = Counter(votes)
    n = sum(v.values())
    assert n >= 2
    return 1 - sum(t * (t - 1) for t in v.values()) / (n * (n - 1))


def components(keys):
    prev = {}
    parents = list(range(len(keys)))

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for i, parts in enumerate(keys):
        for val in parts:
            j = prev.setdefault(val, i)
            a, b = root(i), root(j)
            if a != b:
                parents[max(a, b)] = min(a, b)
    return np.array([root(i) for i in range(len(keys))])


def dice():
    items = {}
    for item, _, p, t, y in dice_rows():
        row, col = items.setdefault(item, ((p, t), []))
        assert row == (p, t)
        col.append(y)
    assert len(items) == 350
    rows = [x[0] for x in items.values()]
    g = components([(("prompt", key(p)), ("reply", key(t))) for p, t in rows])
    return (
        rows,
        {
            arm: np.array(
                [conflict(v[j] for v in votes) for _, votes in items.values()]
            )
            for j, arm in enumerate(HARM)
        },
        g,
        None,
    )


def community(check):
    a = list(menus(check))
    assert len(a) == 2928
    rows = [u for u, _ in a]
    g = components(
        [(("prompt", key(p)), ("set", tuple(sorted(map(key, t))))) for p, *t in rows]
    )
    return (
        rows,
        {
            "choice": np.array(
                [conflict(v[0] for v in votes.values()) for _, votes in a]
            )
        },
        g,
        None,
    )


def cmv_panel(w, root, check):
    from r45_sources import cmv

    opening = {g: t for _, g, t, _ in cmv(w, check, True)}
    f = old(root) / "258-appraisal.npz"
    assert (
        lane.pin(f)
        == "c5167c61acbbb774dd6c2eb046d462b4c2187c7c5076c569140491eb6faf8874"
    )
    with np.load(f, allow_pickle=False) as z:
        ids, g = z["index"], z["groups"]
    roster = {(j, t): v for j, t, v, _ in cmv(w, check)}
    rows = [(opening[t], roster[j, t]) for j, t in zip(ids, g)]
    f = w / "cards/TP137-intake/rows.npz"
    assert (
        lane.pin(f)
        == "db6229b8e48093b645371406f816b9b629141bc8988eb753cdd30e6b64182f27"
    )
    with np.load(f, allow_pickle=False) as z:
        assert np.array_equal(z["thread"][ids], g)
        y = z["award"][ids].astype(float)
        turns = z["rank"][ids]
    assert len(rows) == 6369
    return rows, {"award": y}, g, turns


def prism(check):
    from r45_sources import checked

    p = next(x for x in checked("prism") if x.stem == "utterances")
    turns = defaultdict(list)
    with p.open("rb") as f:
        for i, x in enumerate(map(json.loads, f)):
            if i % 3000 == 0:
                check()
            if isinstance(x["score"], (float, int)):
                turns[x["conversation_id"], x["turn"]].append(
                    (x["score"], x["user_prompt"], x["model_response"], x["user_id"])
                )
    rows = []
    y = []
    groups = []
    for (c, t), vals in turns.items():
        if (c, t - 1) in turns:
            continue
        vals = [z for z in vals if z[1] and z[2] and z[3]]
        if len(vals) < 2:
            continue
        # Select the first two distinct responses by hash, without examining the scores.
        first = sorted(vals, key=lambda z: key(z[2]))
        a = first[0]
        b = next((z for z in first if key(z[2]) != key(a[2])), None)
        if b is None or a[0] == b[0] or a[1] != b[1] or a[3] != b[3]:
            continue
        rows.append((a[1], a[2], b[2]))
        groups.append((("author", a[3]), ("context", key(a[1]))))
        y.append(float(a[0] > b[0]))
    return rows, {"firstPreferred": np.array(y)}, components(groups), None


def multi(check):
    from r46_panels import multi as voters

    groups = []
    rows = []
    y = []
    source = checked_file("multipref", "MultiPref-Train.jsonl")
    # Reuse the evaluator conflict exclusion as registered, and bind both responses
    # to the same eligible input row, even for repeated prompt IDs.
    for j, (p, v) in enumerate(voters(check, with_row=True)):
        pid, a, b, t = p
        if not a or not b or not a.strip() or not b.strip():
            continue
        rows.append((t, a, b))
        groups.append(
            (
                ("prompt", key(t) if t else pid),
                ("id", pid),
                ("set", tuple(sorted([key(a), key(b)]))),
            )
        )
        y.append(conflict(v.values()))
    assert source.is_file()
    return rows, {"preference": np.array(y)}, components(groups), None


def wiki(root, check):
    from r45_tp258_ext_wiki38 import isolated, roster
    from r45_tp258_wiki import openings

    rows = openings(check)
    assert len(rows) == 3428
    rec = lane.read(old(root) / "results/TP258-wiki.json")["result"]
    f = old(root) / "wiki-pair-keys.npz"
    assert (
        lane.pin(f)
        == lane.read(old(root) / "results/TP258-wiki-audit.json")["result"]["pin"]
    )
    with np.load(f, allow_pickle=False) as z:
        y, fold = z["y"], z["fold"]
        assert z["order"].item() == rec["order"] and np.array_equal(
            z["indices"], 2 * np.arange(1714)
        )
    mask = isolated(roster(fold, y, rec, check))
    return (
        [(p, t) for _, _, p, t in rows],
        {"attack": y.astype(float)},
        np.arange(len(y)),
        (fold, mask),
    )


def plain(text):
    return [
        np.log1p(len(text)),
        np.log1p(len(text.split())),
        np.log1p(sum(c in ".?!,;" for c in text)),
        float(
            bool(
                re.search(
                    r"\b(please|thanks?|thank you|would you|sorry)\b",
                    text,
                    re.IGNORECASE,
                )
            )
        ),
    ]


def build(rows, x, h, d, pairwise, turns):
    p = np.asarray([[plain(t) for t in row] for row in rows])
    r = x[:, 1:]
    q = h[:, 1:]

    def combine(a):
        if pairwise:
            return a[:, 0] - a[:, 1]
        return np.column_stack((a.mean(1), a.std(1))) if a.shape[1] > 1 else a[:, 0]

    l = np.column_stack((p[:, 0], combine(p[:, 1:])))
    if turns is not None:
        l = np.column_stack((l, np.log1p(turns)))
    avg = q[:, 0] - q[:, 1] if pairwise else q.mean(1)
    solo = np.column_stack((h[:, 0], avg))
    door = (0.5 * x[:, 0] + 0.5 * r.mean(1)) @ d.T
    # For menus use both mean and dispersion of reply embeddings. No rater features.
    hidden = np.column_stack((x[:, 0], combine(r)))
    return l, solo, door, hidden


def run_panel(w, root, host, name, inputs, check):
    rows, labels, g, turns = inputs
    if name == "wiki":
        folds, mask = turns
        turns = None
    else:
        folds = np.array([seed("TP271/" + name + "/" + str(k)) % 5 for k in g])
    assert set(folds) == set(range(5)) and min(np.bincount(folds)) >= 11
    x, h, d, meta = encode(w, root, host, name, rows, check)
    parts = build(rows, x, h, d, name == "prism", turns)
    if name == "wiki":
        parts = tuple(a[::2] - a[1::2] for a in parts)
    dest = root / "glass" / name
    reports = {}
    for target, y in labels.items():
        for view in ("main", "isolated") if name == "wiki" else ("main",):
            check()
            k = target + "-" + view
            ix = mask if view == "isolated" else np.ones(len(y), bool)
            assert len(y) == len(g) and (view == "main" or ix.sum() == 445)
            path = dest / (k + ".npz")
            note = dest / (k + ".json")
            if note.is_file():
                z = lane.read(note)
                assert z["pin"] == lane.pin(path) and z["features"] == meta["features"]
            else:
                z, logits = fit(
                    tuple(a[ix] for a in parts),
                    y[ix],
                    folds[ix],
                    g[ix],
                    name + k,
                    check,
                )
                batchwrite(path, y=y[ix], groups=g[ix], folds=folds[ix], logits=logits)
                z["pin"] = lane.pin(path)
                z["features"] = meta["features"]
                lane.write(note, z)
            reports[k] = z
    return {"models": meta, "scores": reports}


def evaluate(w, root, host, tail, check, prior):
    if host == "B":
        assert (
            tail == "spark"
            and prior("TP271-cal")["eligible"]
            and prior("TP271-bind")["eligible"]
        )
        panels = {
            "dices": dice,
            "community": lambda: community(check),
            "cmv": lambda: cmv_panel(w, root, check),
            "prism": lambda: prism(check),
        }
    else:
        assert host == "W" and tail in ("wiki", "multi")
        gate = lane.read(root / "TP271-proof.json")
        assert gate == {
            "eligible": True,
            "bank": "a770cfe6dfdc372fb576927f6c99544f23f89c0674f668f4043dc450cdd89d44",
            "pin": "9534a419bd543929de8a194307fe91febab3696fb42565466574f87489de0aa1",
        }
        panels = {
            tail: (lambda: wiki(root, check))
            if tail == "wiki"
            else (lambda: multi(check))
        }
    f = fixture()
    results = {}
    for name, get in panels.items():
        check()
        results[name] = run_panel(w, root, host, name, get(), check)
    return {
        "instrument": "fixed opposing reference directions only",
        "primary": False,
        "fixture": f,
        "panels": results,
    }
