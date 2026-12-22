"""Round 43 Spark binds. TP236 alone opens the reserved answers."""

import hashlib
import json
import zipfile
from bisect import bisect_right
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r43_spark import panel, require
from rapid_gpu import require_pin


def archive(w, check):
    from day_archive_jobs import AREA, FILES, WIKI, opaque
    from w39_standing_inputs import Q33_RECEIPT
    from w39_talk_order import SALT_PIN
    from w39_week41_gpu import talk_reader_key

    old = w.parent / "day-20261128/archive-b/jobs/Q33"
    require_pin(old / "receipt.json", Q33_RECEIPT)
    path = AREA / WIKI
    require_pin(path, FILES[WIKI])
    salt = w.parent / "day-20261128/archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    secret = salt.read_bytes()
    ids = []
    people = []
    prev = []
    rooms = []
    blank = []
    ts = []
    keys = []
    scores = []
    with zipfile.ZipFile(path) as z, z.open("wiki-corpus/utterances.jsonl") as src:
        for f, pin in sorted(lane.read(old / "receipt.json")["artifacts"].items()):
            if not f.startswith("frozen/from-") or not f.endswith(".npz"):
                continue
            check()
            require_pin(old / f, pin)
            with np.load(old / f, allow_pickle=False) as q:
                people.extend(q["speaker"].tolist())
                rooms.extend(q["conversation"].tolist())
                prev.extend(q["reply"].tolist())
                blank.extend(q["blank"].tolist())
                scores.append(q["ten"])
                for k in q["id"].tolist():
                    raw = json.loads(next(src))
                    require(opaque(secret, "message", raw["id"]) == k, "Message key")
                    keys.append(talk_reader_key(raw["id"]))
                    ids.append(k)
                    ts.append(float(raw["timestamp"]))
    require(
        len(ids) == len(set(ids)) == 391294 and np.isfinite(ts).all(), "Talk census"
    )
    lookup = {key: i for i, key in enumerate(ids)}
    parent = np.array([lookup[k] if k else -1 for k in prev])
    ordered = sorted(
        set(rooms), key=lambda k: hashlib.sha256(("TP79:23:" + k).encode()).digest()
    )
    held = set(ordered[len(ordered) // 2 :])
    edges = np.array(
        [
            i
            for i, j in enumerate(parent)
            if j >= 0
            and rooms[i] == rooms[j]
            and people[i] != people[j]
            and not blank[i]
            and not blank[j]
        ]
    )
    mask = np.array([rooms[i] in held for i in edges])
    return {
        "u": np.unique(people, return_inverse=True)[1],
        "room": np.unique(rooms, return_inverse=True)[1],
        "p": parent,
        "t": np.array(ts),
        "ten": np.vstack(scores).astype(float),
        "e": edges[mask],
        "other": edges[~mask],
        "keys": keys,
    }


def triples(d, rev, check, restrict=True, other=False):
    # TP208's next45 with index pointers retained for the paired analyses.
    u, p = d["u"], d["p"]
    clock = (-1 if rev else 1) * d["t"]
    rage = d["ten"][:, 5]
    outgoing = defaultdict(list)
    incoming = defaultdict(list)
    for i in np.argsort(clock, kind="stable"):
        outgoing[u[i]].append(i)
        if p[i] >= 0 and u[p[i]] != u[i]:
            incoming[u[p[i]]].append(i)
    top = (
        {k: np.quantile(rage[z], 0.8) for k, z in outgoing.items()} if restrict else {}
    )

    def next_one(ii, i):
        j = bisect_right(ii, clock[i], key=clock.__getitem__)
        if j == len(ii) or clock[ii[j]] - clock[i] > 604800:
            return None
        if j + 1 < len(ii) and clock[ii[j + 1]] == clock[ii[j]]:
            return -1
        return ii[j]

    out = []
    for n, i in enumerate(d["other" if other else "e"]):
        if n % 2048 == 0:
            check()
        b = u[i]
        if restrict and rage[i] < top[b]:
            continue
        j = next_one(outgoing[b], i)
        k = next_one(incoming[b], i)
        if j is None or k is None or j < 0 or k < 0 or clock[k] >= clock[j]:
            continue
        out.append((i, k, j, int(u[k] == u[p[i]])))
    return np.array(out, dtype=int).T


def group_table(d, ix, scores):
    i, k, _, same = ix
    v = scores[k]
    return [
        [int(mask.sum()), len(np.unique(d["u"][i[mask]]))]
        for z in [v >= 4, v < 4, ~np.isfinite(v)]
        for mask in [(same == 1) & z, (same == 0) & z]
    ]


def bind236(w, root, d, check):
    from w39_event import FEATURES
    from w39_week42_r45_q93 import ROSTER
    from w39_week42_r45_talk import next45

    f = w / "week42/part-two-20261216/Q93-order.json"
    require_pin(f, ROSTER)
    idx = {k: i for i, k in enumerate(d["keys"])}
    require(len(d["e"]) == 90905, "Evaluation census")
    early = np.full(len(idx), np.nan)
    for job in ["Q80", "Q81"]:
        for r in panel(w, job, "features"):
            if r["values"] is not None:
                early[idx[r["id"]]] = r["values"][FEATURES.index("pleasantness")]
    mask = np.zeros(len(idx), bool)
    mask[d["e"]] = True
    early[~mask] = np.nan
    require(np.isfinite(early).sum() == 46689, "Earlier coverage")
    ix = triples(d, False, check)
    orig, _ = next45(
        d["e"], d["u"], d["p"], d["t"], d["ten"][:, 5], early, False, check
    )
    old = group_table(d, ix, early)
    require(
        orig["cut"] == 4
        and [z[0] for z in old] == [537, 169, 1550, 444, 1761, 840]
        and old == [z[1:3] for z in orig["cells"][:6]],
        "Earlier TP208 cells differ",
    )
    later = np.full(len(idx), np.nan)
    for key, r in zip(lane.read(f), panel(w, "Q93", "features"), strict=True):
        h = idx[key]
        require(key == r["id"] and mask[h] and np.isnan(early[h]), "Reserved overlap")
        if r["values"] is not None:
            later[h] = r["values"][FEATURES.index("pleasantness")]
    require(np.isfinite(later).sum() == 44173, "Reserved coverage")
    new = group_table(d, ix, later)[:4]
    i, k, _j, _same = ix
    overlap = len(set(d["u"][i[early[k] >= 4]]) & set(d["u"][i[later[k] >= 4]]))
    path = root / "tp236.npz"
    save = {
        "early": early,
        "new": later,
        "forward": ix,
        "reverse": triples(d, True, check),
    }
    with path.open("xb") as stream:
        np.savez(stream, **save)
    return {
        "order": ["same pleasant", "other pleasant", "same rest", "other rest"],
        "earlier": old[:4],
        "reserved": new,
        "overlap": overlap,
        "fields": list(FEATURES),
        "cut": 4,
        "eligible": all(n >= 150 and p >= 80 for n, p in new[:2]),
        "pin": lane.pin(path),
        "missing": int(np.sum(~np.isfinite(early[k] + 0) & ~np.isfinite(later[k]))),
    }


def describe(u, t):
    counts = np.bincount(u)
    order = np.lexsort((t, u))
    dt = np.diff(t[order])[np.diff(u[order]) == 0]
    return {
        "floors": [
            [m, int(np.sum(counts >= m)), int(counts[counts >= m].sum())]
            for m in (20, 40, 80)
        ],
        "gapHours": np.quantile(dt / 3600, [0, 0.25, 0.5, 0.75, 0.95, 1]).tolist(),
        "sameStamp": int((dt == 0).sum()),
        "n": len(u),
        "writers": len(counts),
    }


def bind238(w, root, d, check):
    p = w / "cards/TP233-opening/panel.npz"
    require_pin(p, lane.read(p.with_name("result.json"))["panel"])
    with np.load(p, allow_pickle=False) as z:
        u = z["u"]
        t = z["d"].astype(float) * 86400
        require(len(u) == 138829 and len(np.unique(u)) == 852, "Priority panel")
    import importlib.util

    return {
        "talk": describe(d["u"], d["t"]),
        "blogs": describe(u, t),
        "blogPrecision": "day",
        "blogPin": lane.pin(p),
        "libraries": [
            n for n in ("ssm", "dynamax", "pylds") if importlib.util.find_spec(n)
        ],
    }


def bind239(w, check):
    dest = w / "cards/TP228-arena"
    require_pin(dest / "parts.json", lane.read(dest / "result.json")["manifest"])
    meta = []
    for i, v in enumerate(lane.read(dest / "parts.json")):
        check()
        p = dest / f"part-{i * 500}.npz"
        require_pin(p, v[0])
        with np.load(p, allow_pickle=False) as z:
            meta.append(z["m"])
    m = np.vstack(meta)
    require(m.shape == (40000, 6), "Ballot order")
    draws = []
    for g in (m[:20000], m[20000:]):
        eligible = (g[:, 0] >= 0) & (g[:, 1] > 0) & (g[:, 2] == 0)
        draws.append(
            {
                "decisive": int(eligible.sum()),
                "withBothFinished": int((eligible & (g[:, 5] == 0)).sum()),
                "ballots": len(g),
                "ties": int((g[:, 0] < 0).sum()),
            }
        )

    def count(path):
        done = lane.read(path / "done.json")
        require_pin(path / "rows.jsonl", done["rowsPin"])
        require_pin(path / "protocol.json", done["protocolPin"])
        return done["valid"]

    for kind in ["r42_finished", "r42_learn"]:
        draws[0][kind] = sum(
            count(w / f"jobs/Q84/to-{n}/B-{kind}") for n in [5000, 20000]
        )
        draws[1][kind] = count(w / f"jobs/Q90/B-{kind}")
    draws[0]["asks_back"] = count(w / "jobs/Q78/B-r42_battle")
    draws[1]["asks_back"] = count(w / "jobs/Q90/B-r43_asks_back")
    return {"draws": draws, "source": lane.pin(dest / "parts.json")}


cache = {}


def compute(w, root, unit, check):
    if unit.startswith("TP239-") and unit != "TP239-bind":
        import r43_ballot

        return r43_ballot.compute(w, root, unit, check)
    if unit.startswith("TP242-") or unit in (
        "TP237-fields",
        "TP237-other-A",
        "TP238-lengths",
    ):
        import r43_follow

        return r43_follow.run(w, root, unit, check)
    if unit in ("TP238-cal", "TP238-cal-deep"):
        import r43_modes

        return r43_modes.run(root, check, unit.endswith("deep"))
    if unit in (
        "TP237-person",
        "TP237-cal-person",
        "TP237-cal-person-deep",
        "TP237-other-early",
    ):
        import r43_person

        return r43_person.compute(w, root, unit, check)
    if unit.startswith("TP237-"):
        import r43_incidents

        return r43_incidents.compute(w, root, unit, check)
    if unit.startswith("TP236-") and unit != "TP236-bind":
        import r43_reserved

        return r43_reserved.compute(root, unit, check)
    if unit == "TP239-bind":
        return bind239(w, check)
    if "archive" not in cache:
        cache["archive"] = archive(w, check)
    d = cache["archive"]
    if unit == "TP236-bind":
        data = bind236(w, root, d, check)
        path = root / "talk.npz"
        with path.open("xb") as f:
            np.savez(f, **{k: v for k, v in d.items() if k != "keys"})
        return dict(data, talkPin=lane.pin(path))
    if unit == "TP238-bind":
        return bind238(w, root, d, check)
    raise ValueError("Unknown unit")
