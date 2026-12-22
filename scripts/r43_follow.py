"""Round 43 reserve comparisons. Job A is exclusive to the other-conversation panel."""

import hashlib
import json
import zipfile
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r43_lock import seed
from rapid_gpu import require_pin
from scipy.special import expit

DAY = 86400
A_BINDING = "a575f8cacdb7d9797aeeae7f387db0926fa600cc98996ae0cecf54d6a5bc366a"
A_PROTOCOL = "2dc4b1011ecc700eade1625001605ff06b4f09e171f4632bd158c0667f5bd812"
A_FIRST_HOUR = "da5c8c4ce43c6a5b953c3424112b41f78bb444ae51ac564387d2242c46f22b36"


def positions(u, t):
    order = np.lexsort((np.arange(len(t)), t, u))
    return [p for p in np.split(order, np.cumsum(np.bincount(u))[:-1]) if len(p) >= 20]


def bind(root, d, b, z, check):
    # Onset, reply and response must all precede or coincide with the 20th
    # message. Count only incoming replies at or before that boundary.
    u, t, parent = d["u"], d["t"], d["p"]
    i, k, j, _ = z["ix"]
    provoked = defaultdict(list)
    for m in np.flatnonzero(d["rating"][k] <= b["cut"]):
        provoked[u[i[m]]].append(m)
    incoming = defaultdict(list)
    for m in np.flatnonzero(parent >= 0):
        if u[m] != u[parent[m]] and t[m] > t[parent[m]]:
            incoming[parent[m]].append(m)
    clear = three = 0
    data = []
    stop = t.max()
    for n, seq in enumerate(positions(u, t)):
        if n % 150 == 0:
            check()
        at = t[seq[19]]
        if at + 360 * DAY > stop:
            continue
        clear += 1
        early = set(seq[:20])
        idx = [
            m
            for m in provoked[u[seq[0]]]
            if i[m] in early and j[m] in early and t[k[m]] <= at
        ]
        if len(idx) < 3:
            continue
        three += 1
        diff = z["tempo"][j[idx], 0] - z["tempo"][i[idx], 0]
        if not np.isfinite(diff).any():
            continue
        rise = d["ten"][j[idx], 5] - d["ten"][i[idx], 5]
        replies = [m for q in early for m in incoming[q] if t[m] <= at]
        rated = d["rating"][replies]
        rated = rated[np.isfinite(rated)]
        assert len(rated) >= 3
        delay = (t[seq[20:]] - at) / DAY
        data.append(
            [
                np.log(140 * DAY / max(1, at - t[seq[0]])),
                len(replies),
                np.mean(rated <= b["cut"]),
                np.mean(rise),
                np.nanmean(diff),
                np.any((delay >= 180) & (delay <= 360)),
            ]
        )
    data = np.asarray(data, dtype=float).reshape(-1, 6)
    assert np.isfinite(data).all()
    f = root / "TP242-early.npy"
    with f.open("xb") as stream:
        np.save(stream, data, allow_pickle=False)
    n = len(data)
    small = min(data[:, -1].sum(), n - data[:, -1].sum())
    return {
        "days": float(np.ptp(t) / DAY),
        "atRisk": clear,
        "three": three if three >= 11 else None,
        "usable": n if n >= 11 else None,
        "withinWindow": float(data[:, -1].mean()) if small >= 11 else None,
        "smaller": int(small) if small >= 11 else None,
        "passed": bool(n >= 500 and small >= 80),
        "pin": lane.pin(f),
    }


def fit(x, y, fold):
    losses = []
    for end in (3, 5):
        logits = np.empty(len(y))
        for f in range(5):
            tr = fold != f
            a = x[:, :end]
            a = (a - a[tr].mean(0)) / a[tr].std(0).clip(1e-8)
            a = np.column_stack([np.ones(len(y)), a])
            v = a[tr]
            c = np.zeros(end + 1)
            penalty = np.diag([0.0] + [1.0] * end)
            for _ in range(50):
                p = expit(v @ c)
                h = (v.T * (p * (1 - p))) @ v + penalty
                step = np.linalg.solve(h, v.T @ (p - y[tr]) + penalty @ c)
                c -= step
                if np.max(np.abs(step)) < 1e-8:
                    break
            else:
                raise ValueError("Unconverged logistic fit")
            logits[~tr] = a[~tr] @ c
        losses.append(np.logaddexp(0, logits) - y * logits)
    return np.array(losses)


def compare(x, y, label):
    rng = np.random.default_rng(seed(label))
    fold = np.random.default_rng(seed("TP242-fold")).permutation(len(x)) % 5
    loss = fit(x, y, fold)
    diff = loss[0] - loss[1]
    samples = np.concatenate(
        [diff[rng.integers(len(x), size=(50, len(x)))].mean(1) for _ in range(40)]
    )
    assert np.isfinite(samples).all()
    return {
        "n": len(y),
        "loss": loss.mean(1).tolist(),
        "gain": [float(diff.mean()), *np.quantile(samples, [0.025, 0.975]).tolist()],
        "screen": bool(diff.mean() >= 0.005 and np.quantile(samples, 0.025) > 0),
    }, loss


def calibrate(x, unit, check):
    z = (x - x.mean(0)) / x.std(0).clip(0.00001)
    extra = z[:, 3] + z[:, 4]
    extra /= max(extra.std(), 1.0e-8)
    n = 100 if unit.endswith("-deep") else 20
    tab = []
    for h in (0, 0.1, 0.25, 0.5):
        passed = 0
        for j in range(n):
            check()
            tag = f"{unit}/{h}/{j}"
            y = np.random.default_rng(seed(tag)).binomial(
                1, expit(0.5 * z[:, 0] + h * extra)
            )
            passed += int(compare(x, y, tag + "/draw")[0]["screen"])
        tab.append([h, n, passed])
    scores = [r[2] for r in tab]
    return {
        "table": tab,
        "passed": scores == sorted(scores)
        and scores[0] <= n // 10
        and scores[-1] > scores[1],
        "sMin": next((h for h, _, p in tab if h and p >= 0.8 * n), None),
    }


def follow(root, unit, check):
    p = root / "results"
    info = lane.read(p / "TP242-bind.json")["result"]
    if not info["passed"]:
        return {"closed": "bind floor"}
    file = root / "TP242-early.npy"
    require_pin(file, info["pin"])
    x = np.load(file, mmap_mode="r", allow_pickle=False)[:, :5]
    if unit in ("TP242-cal", "TP242-cal-deep"):
        return calibrate(x, unit, check)
    assert unit == "TP242-follow"
    if not lane.read(p / "TP242-cal.json")["result"]["passed"]:
        return {"closed": "calibration"}
    y = np.load(file, allow_pickle=False)[:, 5]
    stats, loss = compare(x, y, unit)
    dest = root / "TP242-loss.npy"
    with dest.open("xb") as out:
        np.save(out, loss, allow_pickle=False)
    hits = 0
    for index in range(200):
        check()
        tag = f"242-shuffle-{index}"
        perm = np.random.default_rng(seed(tag)).permutation(len(y))
        hits += int(compare(np.c_[x[:, :3], x[perm, 3:]], y, tag)[0]["screen"])
    return dict(stats, pin=lane.pin(dest), falsePasses=hits, void=hits >= 21)


def fields(w, root, d, z, b, check):
    from day_archive_jobs import AREA, FILES, WIKI
    from r43_incidents import estimate, prepare
    from r43_spark import panel
    from w39_week41_gpu import talk_reader_key

    k = z["ix"][1]
    lookup = {
        r["id"]: r["values"]
        for job in ("Q80", "Q81", "Q93")
        for r in panel(w, job, "features")
        if r["values"] is not None
    }
    # Q80/81 also rated messages outside the evaluation replies.
    assert len(lookup) == 391294 - 158929
    assert np.isfinite(d["rating"][d["e"]]).sum() == 90862
    seen = set(k)
    data = {}
    require_pin(AREA / WIKI, FILES[WIKI])
    with (
        zipfile.ZipFile(AREA / WIKI) as archive,
        archive.open("wiki-corpus/utterances.jsonl") as f,
    ):
        for i, line in enumerate(f):
            if i % 4096 == 0:
                check()
            if i in seen:
                data[i] = lookup[talk_reader_key(json.loads(line)["id"])]
    vals = np.asarray([data[q] for q in k], float)
    assert vals.shape == (len(k), 8) and np.array_equal(vals[:, 0], d["rating"][k])
    u, x, y, _, _, gap = prepare(d, z, b["cut"])
    bands = np.eye(3)[(gap >= 1).astype(int) + (gap > 24).astype(int)]
    tab = []
    for j in range(8):
        xx = x.copy()
        xx[:, 0] = vals[:, j]
        name = "TP237-fields" + str(j)
        matrix = np.c_[
            bands * xx[:, 0, None],
            bands[:, 1:],
            xx[:, 1],
            bands * xx[:, 2, None],
            xx[:, 3],
        ]
        c = np.eye(matrix.shape[1])[:3]
        tab.append(
            {
                "overall": estimate(u, xx, y[:, 0], name, check),
                "bands": estimate(
                    u,
                    matrix,
                    y[:, 0],
                    name + "-bands",
                    check,
                    np.vstack([c, c[0] - c[2]]),
                ),
            }
        )
    return {"perOnePoint": tab}


def reply_prefix(arm, keys, replies, check):
    """Freeze the saved reply tier once, even if later rows arrive during the fit."""
    progress = lane.read(arm / "progress.json")
    if not 20000 <= progress["rows"] <= progress["total"] == len(keys):
        raise ValueError("A must have at least 20,000 saved rows on its bound roster")
    n = min(replies, progress["rows"])
    if n < 20000:
        raise ValueError("Fewer than 20,000 replies in A")
    lookup = {}
    h = hashlib.sha256()
    with (arm / "rows.jsonl").open("rb") as f:
        for j in range(n):
            if j % 2048 == 0:
                check()
            line = f.readline()
            h.update(line)
            rec = json.loads(line)
            if (
                rec["id"] != keys[j]
                or rec["index"] != j
                or rec["binding"] != A_PROTOCOL
            ):
                raise ValueError("Job A reply order or protocol changed")
            if j == 2945 and h.hexdigest() != A_FIRST_HOUR:
                raise ValueError("Job A first-hour ledger changed")
            values = rec["values"]
            if values is not None:
                if len(values) != 8 or not np.isfinite(values).all():
                    raise ValueError("Unexpected appraisal vector")
                lookup[keys[j]] = values[0]
    if n == progress["rows"] and len(lookup) != progress["valid"]:
        raise ValueError("Reply coverage differs from the checkpoint")
    return lookup, {"prefix": n, "pin": h.hexdigest(), "valid": len(lookup)}


def other(root, d, b, check):
    import r43_tempo
    from day_archive_jobs import AREA, FILES, WIKI
    from r43_b import triples
    from r43_incidents import estimate, prepare
    from w39_week41_gpu import talk_reader_key

    folder = root / "reader/A"
    require_pin(folder / "binding.json", A_BINDING)
    require_pin(folder / "arm/protocol.json", A_PROTOCOL)
    bind_a = lane.read(folder / "binding.json")
    keys = lane.read(folder / "roster.json")
    assert len(keys) == len(set(keys)) == bind_a["count"]
    assert bind_a["order"] == hashlib.sha256("\n".join(keys).encode()).hexdigest()
    lookup, proof = reply_prefix(folder / "arm", keys, bind_a["replies"], check)
    index = triples(d, False, check, restrict=False, other=True)
    require_pin(AREA / WIKI, FILES[WIKI])
    needed = set(index[:3].ravel())
    tempo = np.full((len(d["u"]), 4), np.nan)
    d["rating"] = np.full(len(d["u"]), np.nan)
    with zipfile.ZipFile(AREA / WIKI) as z, z.open("wiki-corpus/utterances.jsonl") as f:
        for i, line in enumerate(f):
            if i % 2048 == 0:
                check()
            if i in needed:
                r = json.loads(line)
                d["rating"][i] = lookup.get(talk_reader_key(r["id"]), np.nan)
                tempo[i] = r43_tempo.measure(r["text"])
    ix = index[:, np.isfinite(d["rating"][index[1]])]
    if not ix.shape[1]:
        return {**proof, "closed": "no complete incidents"}
    u, x, y, *_ = prepare(
        d, {"ix": ix, "tempo": tempo, "h": np.zeros(len(d["u"]))}, b["cut"]
    )
    return {
        **proof,
        "fit": estimate(u, x, y[:, 0], "TP237-other-A", check),
    }


def sampled_lengths(lengths, tag):
    # Mirror data(), simulate() and comparison() exactly up to the roster
    # draw and split only. No forecasts, training or decisions are repeated.
    sizes = np.minimum(200, lengths[lengths >= 40])
    dev = np.random.default_rng(seed("238-talk-roster")).permutation(len(sizes))[
        : len(sizes) // 2
    ]
    slots = np.random.default_rng(seed(tag)).integers(len(dev), size=500)
    held = np.random.default_rng(seed(tag + ":split")).permutation(500)[250:]
    return np.bincount(sizes[dev][slots][held], minlength=201)[40:]


def lengths(root, check):
    primary = lane.read(root / "results/TP238-cal.json")
    a = primary["result"]
    b = root / primary["block"]
    require_pin(b / "plan.json", primary["plan"])
    code = lane.read(b / "plan.json")["scripts"]["r43_modes.py"]
    f = root / "talk.npz"
    require_pin(f, lane.read(root / "results/TP236-bind.json")["result"]["talkPin"])
    with np.load(f, allow_pickle=False) as raw:
        counts = np.bincount(raw["u"])
    assert (counts >= 40).sum() == 2124
    records = []
    for i, (_, _, _, n, calls) in enumerate(a["table"]):
        total = np.zeros((161, 4), dtype=int)
        hits = 0
        for j in range(n):
            check()
            rec = lane.read(root / "TP238-cal" / f"{i}-{j}.json")
            assert rec["code"] == code
            hit = int(rec["result"]["call"])
            hits += hit
            h = sampled_lengths(counts, f"TP238-cal:{i}:{j}")
            present = (h > 0).astype(int)
            total += np.stack([h, h * hit, present, present * hit], axis=1)
        assert hits == calls and total[:, 0].sum() == 250 * n
        records.append(total.tolist())
    return {
        "sequenceLengths": [40, 200],
        "byCell": records,
        "cells": a["table"],
        "columns": [
            "simulated test sequences",
            "in positive sets",
            "sets at length",
            "positive sets at length",
        ],
        "interpretation": "Calls belong to whole sets. Lengths overlap across sets. No length-specific test was fitted.",
    }


def run(w, root, unit, check):
    from r43_incidents import TEST, load

    p = root / "results"
    require_pin(p / "TP236-test.json", TEST)
    require_pin(
        p / "TP237-tempo.json",
        "5ec4f6e64a0320ce924a75cdc3262dec46ea1a66b475e86df97c7db1df2c1394",
    )
    require_pin(
        p / "TP237-bind.json",
        "1c5eeb2d8afe2b6a3bd9ebe983a8042f5146dad8ac1156c38daaa7cc8c086fb6",
    )
    if unit == "TP238-lengths":
        require_pin(
            p / "TP238-cal.json",
            "fe3019b79ce19b3674ee6ed4f734f10e8dbe34771f4d595ba22a82a7e068faa7",
        )
        return lengths(root, check)
    if unit.startswith("TP242-") and unit != "TP242-bind":
        return follow(root, unit, check)
    d = load(root)
    b = lane.read(p / "TP237-bind.json")["result"]
    if unit == "TP237-other-A":
        return other(root, d, b, check)
    require_pin(root / "incidents.npz", b["pin"])
    with np.load(root / "incidents.npz", allow_pickle=False) as f:
        z = dict(f)
    if unit == "TP242-bind":
        return bind(root, d, b, z, check)
    assert unit == "TP237-fields"
    return fields(w, root, d, z, b, check)
