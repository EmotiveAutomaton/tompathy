"""Spark TP276 history inputs. Local arrays only. No fit or generation."""

import csv
import hashlib
import shutil
from collections import Counter, defaultdict

import numpy as np
import r45_sources as src
import r46_features as features
import r46_natural as natural
import r47_objective as objective
import r47_prism as prism
import word_table_lane as lane
from r46_archive import staged
from r46_bind import key
from r46_bind import staged as local

PANEL = "TP276-community"
PART = 49152
TURNS = ("first", "second", "third", "fourth")


def paths(rows, check):
    """Stop each path at the first missing or ambiguous menu."""
    found = set()
    for i, r in enumerate(rows):
        if i % 1024 == 0:
            check()
        assert len(r) == 26
        cid, who = r[:2]
        if not who.strip():
            continue
        for j in range(4):
            row = r[2 + 6 * j : 8 + 6 * j]
            ans = row[5].strip().removeprefix("response_")
            if not all(s.strip() for s in row) or len(ans) != 1 or ans not in "abcd":
                break
            if len({key(s) for s in row[:5]}) != 5:
                break
            if not j:
                assert cid.strip() and key(cid) not in found
                found.add(key(cid))
            yield i, key(who), j, row[:5], "abcd".index(ans)


def connected(who, templates, keep):
    """All turns and assessors sharing a prompt in this panel stay together."""
    parent = {x: x for x in keep}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for group in templates.values():
        it = iter(sorted(group.intersection(keep)))
        first = next(it, None)
        for k in it:
            parent[root(k)] = root(first)
    return np.array([root(x) if x in keep else -1 for x in who], dtype=np.int64)


def roster(rows, check):
    actors = {}
    texts = {}
    ids = []
    prompt = defaultdict(set)
    for i, r, j, menu, c in paths(rows, check):
        who = actors.setdefault(r, len(actors))
        ix = [texts.setdefault(x, len(texts)) for x in menu]
        prompt[key(menu[0])].add(who)
        prev = -1
        if j:
            earlier = ids[-1]
            assert earlier[:3] == [i, who, j - 1]
            prev = earlier[4 + earlier[8]]
        ids.append([i, who, j, *ix, c, prev])
    a = np.asarray(ids, dtype=np.int64)
    later = a[:, 2] > 0
    eligible = set(a[later, 1].tolist())
    g = connected(a[:, 1], prompt, eligible)
    g0 = connected(a[:, 1], prompt, set(actors.values()))
    counts = Counter(g[later].tolist())
    stats = {
        "paths": np.bincount(a[:, 2], minlength=4).tolist(),
        "assessors": len(eligible),
        "later": int(later.sum()),
        "groups": len(counts),
        "largest": max(counts.values()),
        "openingGroups": len(set(g0.tolist())),
    }
    check()
    return list(texts), np.column_stack([a, g, g0]), stats


def source(check):
    csv.field_size_limit(32 * 1024 * 1024)
    f = local("community-alignment", "source.csv")
    fields = ["conversation_id", "annotator_id"] + [
        t + "_turn_" + k
        for t in TURNS
        for k in [
            "prompt",
            "response_a",
            "response_b",
            "response_c",
            "response_d",
            "preferred_response",
        ]
    ]
    words, ix, stats = roster(src.project(f, fields), check)
    assert stats["paths"] == [89440, 82221, 39906, 18963]
    assert stats["later"] == 141090 and stats["assessors"] == 3374
    assert stats["groups"] == 135 and stats["largest"] == 68580
    assert (ix[:, 2] == 0).sum() == len(np.unique(ix[:, 0])) and ix.shape == (
        230530,
        12,
    )
    stats["file"] = lane.pin(f)
    return words, ix, stats


def reuse(root, plan, words, check):
    full = {}
    cache, pins, _ = objective.known(root, plan, words, check, full=full)
    assert cache.keys() == full.keys()
    f = root / "results/TP276-anchors.json"
    assert lane.pin(f) == plan["b16"]
    prior = lane.read(f)["result"]
    bind = root / "dec28a-b03/components/TP279-bind.json"
    assert lane.pin(bind) == plan["b03"]["TP279-bind"]
    binding = lane.read(bind)["result"]["quest"]
    tasks = objective.questions(staged("B4", plan["open"]["B4"]), binding, check)
    original = lane.read(root / "results/TP279-bind.json")["result"]["prefix"]
    tasks.extend(objective.prefixes(staged("B3", plan["open"]["B3"]), original))
    keys = sorted(dict.fromkeys(s for _, s, _ in tasks), key=len)
    assert natural.signature(keys, natural.CURRENT) == prior["base"]["ordered"]
    inputs = root / "glass" / objective.PANEL / "inputs.npz"
    assert lane.pin(inputs) == prior["base"]["inputs"]
    pins["tasks"] = prior["base"]["inputs"]
    needed = set(words)
    with np.load(inputs, allow_pickle=False) as z:
        for text, v in zip(keys, z["base"], strict=True):
            if text in needed and text not in cache:
                cache[text] = v.copy()
    return cache, full, pins


def chunks(words):
    for i in range(0, len(words), PART):
        ids = sorted(range(i, min(i + PART, len(words))), key=lambda k: len(words[k]))
        yield i // PART, ids, [words[j] for j in ids]


def run(root, plan, check, *, audit=False):
    assert plan["units"] == ["TP276-rooms-b"] and plan["phase"] == "history-inputs"
    assert plan["component"] == "pre-score-audit"
    check()
    words, ix, note = source(check)
    cache, heads, pins = reuse(root, plan, words, check)
    dest = root / "glass" / PANEL
    if not audit:
        dest.mkdir(parents=True, exist_ok=True)
    index = dest / "paths.npz"
    if not audit and not index.exists():
        features.batchwrite(index, rows=ix)
    with np.load(index, allow_pickle=False) as z:
        assert np.array_equal(z["rows"], ix)
    note.update(
        index=lane.pin(index),
        order=natural.signature(words, natural.CURRENT),
        unique=len(words),
        cachedBase=len(cache),
        cachedGlass=len(heads),
        partSize=PART,
    )
    f = dest / "roster.json"
    if not audit and not f.exists():
        lane.write(f, note)
    assert lane.read(f) == note
    del ix
    check()
    w = root.parents[1] / "week-20261129"
    parts = []
    for j, ids, panel in chunks(words):
        check()
        assert audit or shutil.disk_usage(dest).free > 8 * 2**30
        part = dest / f"part-{j:03d}"
        if not audit:
            part.mkdir(exist_ok=True)
        code = f"{PANEL}-{j:03d}"
        saved = {k: cache[k] for k in panel if k in cache}
        full = {k: heads[k] for k in panel if k in heads}
        pairs = list(zip(panel, panel, strict=True))
        design, meta = natural.encode_pairs(
            w, root, part, code, pairs, check, (saved, pins), audit=audit
        )
        assert len(design) == len(panel) and meta["fresh"] == len(panel) - len(saved)
        del design
        check()
        if len(panel) > len(full):
            extra, readings = prism.complete(
                w, root, part, panel, full, check, audit=audit, panel=code
            )
        else:
            g = np.stack([full[k] for k in panel]).astype(float)
            p = part / "readings.npz"
            if not audit and not p.exists():
                features.batchwrite(p, glass=g, fresh=np.array([], dtype=int))
            with np.load(p, allow_pickle=False) as z:
                assert np.array_equal(z["glass"], g) and not len(z["fresh"])
            extra, readings = {"rows": 0}, lane.pin(p)
        assert extra["rows"] == len(panel) - len(full)
        for stage, n in [("base", meta["fresh"]), ("worry", extra["rows"])]:
            assert sorted(part.glob(stage + "-*.npz")) == [
                part / f"{stage}-{i:06}.npz" for i in range(0, n, 32)
            ]
        record = {
            "code": code,
            "positions": hashlib.sha256(
                np.asarray(ids, dtype="<i8").tobytes()
            ).hexdigest(),
            "size": len(ids),
            "base": meta,
            "worry": extra,
            "readings": readings,
        }
        f = part / "complete.json"
        if not audit and not f.exists():
            lane.write(f, record)
        assert lane.read(f) == record
        parts.append(lane.pin(f))
    check()
    return {"inputs": note, "parts": parts, "protocol": plan["audit"], "scored": False}
