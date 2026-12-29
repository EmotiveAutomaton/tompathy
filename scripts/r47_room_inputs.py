"""TP276. Extend only the missing room inputs on Spark, never a saved chat response."""

import hashlib
import json
from pathlib import Path

import numpy as np
import r45_sources as src
import r46_features as features
import r46_natural as natural
import r46_targets
import r47_prism
import word_table_lane as lane
from r47_open import keypress

PANEL = "TP276-rooms"
ANNO = "21f07b1ab511c4c0babf430fa1c81fcc57b3d95135c899331cd2a1ae4486e0fe"


def sessions(rows, check):
    groups = {}
    for i, (g, j, role, text) in enumerate(rows):
        if i % 1024 == 0:
            check()
        turns = groups.setdefault(g, {})
        assert turns.setdefault(int(j), (role, text)) == (role, text)
    return groups


def assemble(groups, study):
    inputs = []
    digest = hashlib.sha256()
    missing = 0
    after = 0
    for g, turns in groups.items():
        prev = None
        for j in sorted(turns):
            role, text = turns[j]
            keypress(digest, [g, j, role, text])
            after += int(prev == "therapist" and role == "client")
            prev = role
            if not text.strip():
                missing += 1
                continue
            # The duplicated index is only a two-column storage convention.
            # It does not add any votes, pairs or participants.
            inputs.append((text, text))
    n = len(inputs)
    for p, a in study:
        assert p.strip() and a.strip()
        keypress(digest, [p, a])
        inputs.append((p, a))
    return inputs, {
        "transcripts": len(groups),
        "allTurns": n + missing,
        "turns": n,
        "empty": missing,
        "rolePairs": after,
        "study3": len(study),
        "rows": len(inputs),
        "order": digest.hexdigest(),
    }


def restore(root, name, meta, pairs, put):
    file = root / "natural" / name / "inputs.npz"
    assert lane.pin(file) == meta["inputs"]
    words = sorted(dict.fromkeys(v for pair in pairs for v in pair), key=len)
    assert natural.signature(words, natural.CURRENT) == meta["ordered"]
    locations = {s: i for i, s in enumerate(words)}
    with np.load(file, allow_pickle=False) as bank:
        assert np.array_equal(
            bank["indices"], [[locations[a], locations[b]] for a, b in pairs]
        )
        put(words, bank["base"], None)
    return meta["inputs"]


def cache(root, plan, pairs, ann, study, check):
    old = root.parents[1] / "r46/dec26a"
    wanted = {x for pair in pairs for x in pair}
    prior = {}
    heads = {}
    pins = {}

    # Differences in padding can change final bits of a vector. Use the first
    # verified full producer and never splice its heads onto another base.
    def put(words, values, full):
        assert len(words) == len(values)
        if full is not None:
            assert len(full) == len(values)
        for i, word in enumerate(words):
            if word not in wanted or word in heads:
                continue
            if full is not None:
                prior[word] = values[i].copy()
                heads[word] = full[i].copy()
            elif word not in prior:
                prior[word] = values[i].copy()

    for unit, code, name, source in [
        ("TP269-human", ANNO, "AnnoMI", ann),
        ("TP268-human", r47_prism.SOURCES["TP268-human"], "S3", study),
    ]:
        check()
        path = old / "results" / (unit + ".json")
        assert lane.pin(path) == code
        rec = lane.read(path)
        assert rec["identity"] == "r46/dec26a" and rec["unit"] == unit
        assert lane.read(old / rec["block"] / "released.json")["owner"] == rec["owner"]
        meta = rec["result"]["cohorts"][name]["features"]
        pins[name] = restore(old, name, meta, source, put)
    assert len(prior) > 0
    prior_fresh = len(prior)
    bank = root / "dec28a-b10/components/TP275-panels.json"
    assert lane.pin(bank) == plan["b10"]
    meta = lane.read(bank)["result"]
    path = next(p for p in src.checked("prism") if p.stem == "utterances")
    with path.open("rb") as fd:
        original, counts = r47_prism.roster(map(json.loads, fd), check)
    assert all(meta["inputs"][k] == v for k, v in counts.items())
    words = sorted(dict.fromkeys(s for pair in original for s in pair), key=len)
    assert natural.signature(words, natural.CURRENT) == meta["base"]["ordered"]
    d = root / "glass/TP275-prism"
    assert (
        lane.pin(d / "inputs.npz") == meta["base"]["inputs"]
        and lane.pin(d / "readings.npz") == meta["readings"]
    )
    with (
        np.load(d / "inputs.npz", allow_pickle=False) as first,
        np.load(d / "readings.npz", allow_pickle=False) as second,
    ):
        put(words, first["base"], second["glass"])
    pins["extendedPrism"] = meta["readings"]
    del original, words
    check()
    from r46_text import community, dice, prism

    receipt = old / "results/TP271-spark.json"
    assert lane.pin(receipt) == r47_prism.SOURCES["TP271-spark"]
    header = lane.read(receipt)["result"]["panels"]
    signature = natural.verified_producer(old)
    for name, make in [
        ("community", lambda: community(check)),
        ("dices", dice),
        ("prism", lambda: prism(check)),
    ]:
        check()
        rows = make()[0]
        loc = old / "glass" / name / "inputs.npz"
        m = header[name]["models"]
        assert lane.pin(loc) == m["features"]
        words = sorted(
            dict.fromkeys([*features.ANCHORS, *(s for row in rows for s in row)]),
            key=len,
        )
        assert natural.signature(words, signature) == m["signature"]
        with np.load(loc, allow_pickle=False) as z:
            assert z["signature"].item() == m["signature"]
            put(words, z["base"], z["glass"])
        pins[name] = m["features"]
    return prior, heads, pins, prior_fresh


def run(root, plan, check, *, audit=False):
    assert plan["units"] == ["TP276-rooms-b"] and plan["phase"] == "room-inputs"
    assert lane.pin(Path(features.__file__)) == natural.CURRENT
    assert lane.pin(root / "results/TP276-bind.json") == plan["parents"]["TP276-bind"]
    bound = lane.read(root / "results/TP276-bind.json")["result"]
    (path,) = src.checked("annomi-full-transcripts")
    groups = sessions(
        src.project(
            path, ["transcript_id", "utterance_id", "interlocutor", "utterance_text"]
        ),
        check,
    )
    # Reconstruct only the producers' ordered text keys. Ratings are discarded.
    ann = [(p, t) for p, t, *_ in r46_targets.annomi(check)]
    study = [(p, t) for p, t, *_ in r46_targets.cheng("S3", check)]
    pairs, census = assemble(groups, study)
    assert census["allTurns"] == bound["utterances"] == 9699
    assert census["transcripts"] == bound["transcripts"] == 133
    census.update(transitions=len(ann))
    prior, heads, pins, count = cache(root, plan, pairs, ann, study, check)
    words = sorted(dict.fromkeys(s for pair in pairs for s in pair), key=len)
    census.update(
        unique=len(words),
        cachedBase=len(prior),
        cachedGlass=len(heads),
        targetCache=count,
    )
    assert 0 <= len(heads) <= len(prior) <= len(words)
    dest = root / "glass" / PANEL
    w = root.parents[1] / "week-20261129"
    note = dest / "roster.json"
    if not audit:
        dest.mkdir(parents=True, exist_ok=True)
        if not note.exists():
            lane.write(note, census)
    assert lane.read(note) == census
    check()
    design, meta = natural.encode_pairs(
        w, root, dest, PANEL, pairs, check, (prior, pins), audit=audit
    )
    assert design.shape == (len(pairs), 770) and meta["fresh"] == len(words) - len(
        prior
    )
    del design, prior
    check()
    extra, feature_pin = r47_prism.complete(
        w, root, dest, words, heads, check, audit=audit, panel=PANEL
    )
    assert extra["rows"] == len(words) - len(heads)
    for stage, n in [("base", meta["fresh"]), ("worry", extra["rows"])]:
        assert sorted(dest.glob(stage + "-*.npz")) == [
            dest / f"{stage}-{i:06}.npz" for i in range(0, n, 32)
        ]
    return {
        "inputs": census,
        "base": meta,
        "worry": extra,
        "readings": feature_pin,
        "scored": False,
        "anchorsQualified": None,
    }
