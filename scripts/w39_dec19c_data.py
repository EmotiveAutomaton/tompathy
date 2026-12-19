"""Project only writer keys, order and text. Keep outcomes out of the blind assay."""

import gzip
import json
import re
import sqlite3

import numpy as np
import word_table_lane as lane
from w39_dec19c import digest

SOURCES = ["events", "isear"]
EVENT = "../rapid-20261127/inputs/envent.jsonl.gz"
CB = "../person-teacher/cb/"
LEX = re.compile(
    r"\b(?:happy|happiness|sad(?:ly|ness)?|ang(?:er|ry)|fear(?:ed|ful|s)?|afraid|scared|joy(?:ful)?|disgust(?:ed|ing)?|ashamed|shame(?:ful)?|guilt(?:y)?|surpris(?:e|ed|ing)|proud|pride|embarrass(?:ed|ing|ment)|worr(?:y|ied|ies)|anxious|anxiety|upset|depress(?:ed|ing|ion)|frustrat(?:ed|ing|ion)|no longer (?:happy|afraid)|not (?:happy|angry|afraid))\b",
    re.IGNORECASE,
)


def inputs(which, vectors=True):
    if which == "events":
        return [EVENT, "copies/events.npz"] + (
            ["copies/carry/envent-ids.npy", "copies/carry/envent-mark.npz"]
            if vectors
            else []
        )
    if which != "isear":
        raise ValueError(which)
    return [
        CB + "isear-meta.json",
        CB + "isear.json",
        "cards/TP175-bind/result.json",
        "cards/TP175-event/result.json",
    ] + (
        [f"cards/TP175-event/vectors/{i:07d}.npz" for i in range(0, 7666, 128)]
        if vectors
        else []
    )


def roster(w, which):
    if which == "events":
        with gzip.open(w / EVENT, "rt", encoding="utf8") as stream:
            table = {r["id"]: r["text"] for r in map(json.loads, stream)}
        with np.load(w / "copies/events.npz", allow_pickle=False) as z:
            ids = z["id"].tolist()
            people = z["writer"].tolist()
        texts = [table[k] for k in ids]
        assert len(ids) == len(table) == 6600 and len(set(people)) == 2379
    else:
        meta = w / CB / "isear-meta.json"
        stories = w / CB / "isear.json"
        assert (
            lane.pin(meta) == lane.read(w / "cards/TP175-bind/result.json")["sourcePin"]
        )
        assert (
            lane.pin(stories)
            == lane.read(w / "cards/TP175-event/result.json")["pins"]["reports"]
        )
        with sqlite3.connect(":memory:") as db:
            rows = db.execute(
                "SELECT json_extract(value,'$[0]'),json_extract(value,'$[1]') FROM json_each(?) ORDER BY key",
                (meta.read_text(encoding="utf8"),),
            ).fetchall()
        ids, people = map(list, zip(*rows, strict=True))
        rec = lane.read(stories)
        assert (
            [r["id"] for r in rec] == ids
            and len(ids) == 7666
            and len(set(people)) == 1096
        )
        texts = [r["text"] for r in rec]
    assert len(ids) == len(set(ids))
    return ids, people, texts


def groups(people, texts):
    parent = {who: who for who in people}

    def root(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    seen = {}
    for who, text in zip(people, texts, strict=True):
        for s in (text, LEX.sub("MASK", text)):
            key = " ".join(re.findall(r"\w+", s.casefold()))
            other = seen.setdefault(key, who)
            parent[root(who)] = root(other)
    return np.array(
        [int(digest(["dec19c", str(root(x))])[:14], 16) for x in people], dtype=np.int64
    )


def matrix(w, which, check):
    ids, people, texts = roster(w, which)
    if which == "events":
        assert (
            np.load(w / "copies/carry/envent-ids.npy", allow_pickle=False).tolist()
            == ids
        )
        with np.load(w / "copies/carry/envent-mark.npz", allow_pickle=False) as z:
            x = z["x"]
    else:
        pins = []
        parts = []
        for i in range(0, len(ids), 128):
            check()
            file = w / f"cards/TP175-event/vectors/{i:07d}.npz"
            pins.append(lane.pin(file))
            with np.load(file, allow_pickle=False) as z:
                assert z["ids"].tolist() == ids[i : i + 128]
                parts.append(z["vectors"])
        assert (
            lane.string_pin("|".join(pins))
            == lane.read(w / "cards/TP175-event/result.json")["pins"]["batchManifest"]
        )
        x = np.vstack(parts)
    assert x.shape == (len(ids), 384) and np.isfinite(x).all()
    return x.astype(np.float32), groups(people, texts)


def tap_files(w):
    from w39_dec19c import CACHE

    receipt = lane.read(w / CACHE / "W173.json")
    if not receipt["state"]["released"] or not receipt["gpuFreeAtVerification"]:
        raise ValueError("Unverified device release")
    refs = []
    for job, src, size in [("G73", "events", 6600), ("G74", "isear", 7666)]:
        done = f"jobs/{job}/done.json"
        if lane.pin(w / done) != receipt["results"][job]["pin"]:
            raise ValueError("Device receipt changed")
        refs.extend([*inputs(src, False), done])
        refs.extend(
            f"jobs/{job}/cap512-{i:05d}.{ext}"
            for i in range(0, size, 256)
            for ext in ("npz", "json")
        )
    return refs


def tapped(w, which, check, view, layer=4, pool=0):
    """Validate full paired taps and restore source order before folding."""
    assert pool in (0, 1) and layer in (2, 4, 5)
    assert view in (0, 1, 2) and which in SOURCES
    ids, people, texts = roster(w, which)
    base = w / "jobs" / ("G73" if which == "events" else "G74")
    done = lane.read(base / "done.json")
    order = sorted(range(len(ids)), key=lambda j: digest(["dec19c", ids[j]]))
    assert done["source"] == which and digest(order) == done["orderPin"]
    assert done["views"][:3] == ["raw", "mask", "length-control"] and done["taps"] == [
        2,
        4,
        5,
    ]
    expected = done["devicePasses"][1]
    assert expected["cap"] == 512
    receipts = []
    x = np.full((len(ids), 384), np.nan, dtype=np.float32)
    for i in range(0, len(ids), 256):
        check()
        f = base / f"cap512-{i:05d}.npz"
        rec = lane.read(f.with_suffix(".json"))
        part = order[i : i + 256]
        assert lane.pin(f) == rec["pin"] and rec["rows"] == len(part)
        with np.load(f, allow_pickle=False) as z:
            assert z["order"].tolist() == part
            if z["flags"][:, :3, 1].any():
                raise ValueError(
                    "Unusable item in a paired view. Rebind the common roster."
                )
            x[part] = z["x"][:, view, done["taps"].index(layer), pool]
        receipts.append(rec)
    assert digest(receipts) == expected["pin"] and np.isfinite(x).all()
    return x, groups(people, texts)
