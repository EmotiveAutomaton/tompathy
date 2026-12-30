"""R48 source-only Spark checks. Raw texts remain on B under their own receipts."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import r45_sources as src
import r46_natural as natural
import r47_history as history
import r48_lock
import word_table_lane as lane
from r46_archive import staged
from r46_bind import staged as local

AREA = Path("/home/agent/.local/share/sounding-line-archive")


def cap(ix):
    """Select whole menu rows within component and turn strata, without outcomes."""
    ids = np.flatnonzero(ix[:, 2] > 0)
    groups = ix[ids, 10]
    assert np.min(groups) >= 0
    rng = np.random.default_rng(r48_lock.seed("TP285:component-roster"))
    pool = []
    for g in np.unique(groups):
        group = ids[groups == g]
        panel = []
        for j in (1, 2, 3):
            turn = rng.permutation(group[ix[group, 2] == j])
            if len(turn):
                panel.extend(zip((np.arange(len(turn)) + .5) / len(turn), turn))
        pool.append([int(t) for _, t in sorted(panel)])
    # Find the smallest feasible equal component ceiling. When the tail is
    # too small, cap effective analysis weights, retaining the raw imbalance.
    lo, hi = 1, 24000
    while lo < hi:
        m = (lo + hi) // 2
        if sum(min(len(a), m) for a in pool) >= 24000:
            hi = m
        else:
            lo = m + 1
    ids = [x for a in pool for x in a[:lo - 1]]
    ids.extend(rng.permutation([a[lo - 1] for a in pool if len(a) >= lo])[:24000-len(ids)])
    chosen = np.array(sorted(ids), dtype=np.int64)
    assert len(np.unique(chosen)) == 24000
    group = ix[chosen, 10]
    counts = Counter(group.tolist())
    # Equal component mass, identical per-menu weights within a component.
    weights = np.array([1 / (len(counts) * counts[k]) for k in group])
    assert np.isclose(weights.sum(), 1) and 1/len(counts) <= .15
    return chosen, weights, dict(components=len(counts), largest=max(counts.values()),
        weight=1/len(counts), turns=np.bincount(ix[chosen, 2], minlength=4).tolist()[1:],
        rawCapMet=max(counts.values()) <= 3600)


def bank(root, plan, check):
    old = root.parents[1] / "r47/dec28a"
    dest = old / "glass" / history.PANEL
    words, ix, stats = history.source(check)
    assert lane.pin(dest / "paths.npz") == plan["ng"]["index"]
    with np.load(dest / "paths.npz", allow_pickle=False) as a:
        assert np.array_equal(ix, a["rows"])
    assert natural.signature(words, natural.CURRENT) == plan["ng"]["order"]
    check()
    prior = lane.read(old / "dec28a-b17/plan.json")
    cache, heads, pins = history.reuse(old, prior, words, check)
    assert len(cache) == plan["ng"]["cachedBase"]
    _, _, panel = next(history.chunks(words))
    missing = [k for k in panel if k not in cache]
    assert len(missing) == 40129
    sig = natural.signature(missing, natural.CURRENT)
    batches = sorted((dest / "part-000").glob("base-*.npz"))
    assert len(batches) == 1020
    hashes = {}
    for i, f in enumerate(batches):
        if i % 32 == 0:
            check()
        assert f.name == f"base-{32*i:06d}.npz"
        hashes[f.name] = lane.pin(f)
        with np.load(f, allow_pickle=False) as v:
            a = v["x"]
            assert str(v["signature"].item()) == sig and a.shape == (32, 384)
            assert np.isfinite(a).all()
            for k, vec in zip(missing[i*32:i*32+32], a, strict=True):
                assert k not in cache
                cache[k] = vec.copy()
    assert hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest() == plan["manifest"]
    assert len(cache) == 47091
    return words, ix, cache, heads, pins


def roster(root, plan, check):
    words, ix, cache, heads, pins = bank(root, plan, check)
    ids, weights, meta = cap(ix)
    needed = np.unique(ix[ids][:, [3,4,5,6,7,9]])
    assert np.min(needed) >= 0
    f = root / "history48.npz"
    if not f.exists():
        history.features.batchwrite(f, selected=ids, weights=weights, required=needed)
    with np.load(f, allow_pickle=False) as x:
        for key, value in zip(("selected","weights","required"), (ids,weights,needed), strict=True):
            assert np.array_equal(value, x[key])
    return dict(meta, count=len(ids), source=plan["ng"]["index"], bank=plan["manifest"],
        joinedBase=len(cache), previousGlass=len(heads), digest=lane.pin(f), required=len(needed),
        baseReuse=sum(words[i] in cache for i in needed), glassReuse=sum(words[i] in heads for i in needed),
        d4=False, fitted=False)


def compute(root, plan, unit, check):
    check()
    if unit == "TP281-bind":
        sources = {}
        for slot in ["B1", "B3", "B4", "B6"]:
            check()
            files = staged(slot, plan["open"][slot])
            sources[slot] = [len(files), plan["open"][slot]["stagedPin"]]
        for slug, file in [("community-alignment","source.csv"),
                ("or-bench-overrefusal","or-bench-hard-1k.csv"),
                ("or-bench-overrefusal","or-bench-toxic.csv"),
                ("xstest-overrefusal","xstest_prompts.csv")]:
            check()
            sources[slug+"/"+file] = lane.pin(local(slug,file))
        for slug, name in [("prism","utterances"), ("cheng-sycophancy-2026","study3")]:
            paths = [p for p in src.checked(slug) if name in p.stem.lower()]
            assert paths
            sources[slug] = [lane.pin(p) for p in paths]
        return dict(sources=sources, scope="Spark-local input hashes only", generated=0)
    if unit == "TP282-bind":
        prior = lane.read(root/"results/TP281-bind.json")["result"]["sources"]
        assert all(slot in prior for slot in ("B3","B4","prism","cheng-sycophancy-2026"))
        return dict(archives=[prior[x] for x in ("B3","B4")], generated=0)
    if unit == "TP284-bind":
        f = AREA / "20261228-r49/dices-990"
        p = lane.pin(f / "STAGED.json")
        q = lane.pin(f / "raw/ratings.csv")
        assert p == "4dd46ebf1c11656e258fc5f69425bc51190b607589fd9f1cd8ae9e55033d6d69"
        assert q == "e25ea594a23efbcb0bd3c10e9b69e37c2718cdb6c6883bb3b0a9676f2c18e220"
        return dict(marker=p, ratings=q, edition350=lane.pin(local("dices-350","source.csv")),
                    pooled=False, credit="DICES-990, CC BY 4.0")
    if unit == "TP285-bind":
        p = AREA / "20261203-r40/winning-args-corpus/STAGED.json"
        assert lane.pin(p) == "d7fcd4250b32904fbe07113c7795137fd758d192c00e11ccda0173ef690c4050"
        files = list(src.checked("annomi-full-transcripts"))
        return dict(roster(root,plan,check), annomi=[lane.pin(f) for f in files], winning=lane.pin(p))
    raise ValueError(unit)
