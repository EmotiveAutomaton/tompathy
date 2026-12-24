"""Train external appraisal coordinates from G52 without seeing an award or a target writer."""

import hashlib
import json

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_sources import AREA
from r45_stats import compare, interval

HOST = "B"
NEEDS = ("TP258-encode", "TP258-heads")
INTAKE = "db6229b8e48093b645371406f816b9b629141bc8988eb753cdd30e6b64182f27"
G52 = "76b2b2695f0428d59e0b256e418d873e65c9971543068679d5ef2c71fac6264e"
Q64 = "9b2dbd27170faf13a08b39b253756dd23bf402c2c35e8b94b0cad948b7c41e05"
FIELDS = (
    "pleasantness",
    "unpleasantness",
    "self_responsblt",
    "goal_support",
    "social_norms",
    "other_responsblt",
    "standards",
    "suddenness",
)


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def roster(w, root, check):
    p = w / "cards/TP137-intake/rows.npz"
    assert lane.pin(p) == INTAKE
    with np.load(p, allow_pickle=False) as d:
        writer, group, lengths, _rank = (
            d[name] for name in ("author", "thread", "words", "rank")
        )
    support = root / "cmv-support.json"
    assert (
        lane.pin(support)
        == lane.read(root / "results/TP255-support.json")["result"]["support"]
    )
    idx, clusters = np.asarray(lane.read(support)).T
    assert (len(np.unique(idx)), len(np.unique(clusters))) == (6369, 1418)
    assert np.array_equal(group[idx], clusters)
    origins = w / "week42/inputs/appraisals/G52"
    (f,) = origins.glob("*/manifest.json")
    assert lane.pin(f) == G52
    info = lane.read(f)
    assert (
        tuple(info["fields"]) == FIELDS and info["orderPin"] == info["sourceOrderPin"]
    )
    code = f.parent / "codes.jsonl"
    assert lane.pin(code) == info["codesPin"]
    ratings = {}
    with code.open("rb") as stream:
        for r in map(json.loads, stream):
            assert set(r) == {"id", *FIELDS} and r["id"] not in ratings
            values = [r[k] for k in FIELDS]
            assert all(v is None for v in values) or all(
                type(v) is int and 1 <= v <= 5 for v in values
            )
            ratings[r["id"]] = values
    assert sha("\n".join(ratings)) == info["orderPin"] and len(ratings) == 26282
    src = AREA / "20261203-r40/winning-args-corpus"
    assert (
        lane.pin(src / "STAGED.json")
        == lane.read(w / "cards/TP127-intake/result.json")["markerPin"]
    )
    raw = src / "utterances.jsonl"
    assert lane.pin(raw) == next(
        r["sha256"]
        for r in lane.read(src / "STAGED.json")["files"]
        if r["path"] == raw.name
    )
    ordered = []
    with raw.open("rb") as st:
        for i, row in enumerate(map(json.loads, st)):
            if i % 4096 == 0:
                check()
            if row["reply-to"] == row["root"]:
                k = sha("Q64:41:" + str(row["id"]))
                if k in ratings:
                    ordered.append(
                        (
                            row["timestamp"],
                            row["id"],
                            k,
                            len(row["text"].split()),
                            row["root"],
                        )
                    )
    ordered.sort()
    assert [r[2] for r in ordered] == list(ratings)
    sel = np.where(np.bincount(writer)[writer] >= 5)[0]
    assert np.array_equal(lengths[sel], [r[3] for r in ordered])
    # Test both directions: an intake thread may correspond to exactly one source thread.
    pairs = set(zip(group[sel], (v[4] for v in ordered), strict=True))
    assert len(pairs) == len(set(group[sel])) == len({g for _, g in pairs})
    take = (~np.isin(group[sel], clusters)) & (~np.isin(writer[sel], writer[idx]))
    take &= np.array([r[0] is not None for r in ratings.values()])
    codes = np.asarray(list(ratings))[take]
    target = np.array(list(ratings.values()), dtype=float)[take]
    return codes, target, writer[sel][take], idx, clusters


def vectors(w, keys, check):
    job = w / "jobs/Q64"
    assert lane.pin(job / "done.json") == Q64
    meta = lane.read(job / "done.json")
    keys = set(keys)
    found = {}
    for i, (k, pin) in enumerate(meta["batches"].items()):
        if i % 8 == 0:
            check()
        path = job / meta["batchDirectory"] / k
        assert lane.pin(path) == pin
        with np.load(path, allow_pickle=False) as d:
            match = [(j, key) for j, key in enumerate(d["id"].tolist()) if key in keys]
            if match:
                data = d["x"]
                for j, key in match:
                    assert key not in found
                    found[key] = data[j].copy()
    assert set(found) == keys
    return found


def cache(root, kind, check):
    if kind == "base":
        folder = root / "258-base-cmv"
        prefix = ""
        pin = lane.read(root / "results/TP258-encode.json")["result"]["pin"]
    else:
        folder = root / "258-heads-cmv"
        prefix = kind + "-"
        pin = lane.read(root / "results/TP258-heads.json")["result"]["heads"][kind][
            "pin"
        ]
    names = [folder / (prefix + f"{i:05}.npz") for i in range(0, 6369, 32)]
    assert sha("".join(lane.pin(p) for p in names)) == pin
    idx, groups, x = [], [], []
    for i, p in enumerate(names):
        if not i % 10:
            check()
        with np.load(p, allow_pickle=False) as d:
            idx.extend(d["index"])
            groups.extend(d["groups"])
            x.append(
                np.column_stack((d["states"][:, -1], d["ten"]))
                if kind == "base"
                else d["values"]
            )
    assert list(map(list, zip(idx, groups))) == lane.read(root / "cmv-support.json")
    return np.vstack(x).astype(float)


def run(w, root, check):
    keys, y, g, idx, clusters = roster(w, root, check)
    valid = np.array([seed("TP258:teacher:" + str(k)) % 5 == 0 for k in g], bool)
    counts = [len(np.unique(g[m])) for m in (~valid, valid)]
    if min(counts) < 11 or sum(~valid) < 400:
        return {"eligible": False, "reason": "independent teacher support"}
    lookup = vectors(w, keys, check)
    x = np.vstack([lookup[k] for k in keys]).astype(float)
    assert x.shape == (len(g), 384) and np.isfinite(x).all() and np.isfinite(y).all()
    center = x[~valid].mean(0)
    response = y[~valid].mean(0)
    z = x[~valid] - center
    t = y[~valid] - response
    coef = np.linalg.solve(z.T @ z + np.eye(384), z.T @ t)
    check()
    u, d, v = np.linalg.svd(z, full_matrices=False)
    delta = float(np.max(np.abs(v.T @ ((d / (1 + d * d))[:, None] * (u.T @ t)) - coef)))
    assert delta < 1e-10
    estimate = (x[valid] - center) @ coef + response
    gain = np.abs(y[valid] - response) - np.abs(y[valid] - estimate)
    mu, draw = compare(gain, g[valid], "TP258:teacher:mae")
    bounds = interval(mu, draw)[0].T
    hidden = cache(root, "base", check)[:, :384]
    scores = (hidden - center) @ coef + response
    assert (
        scores.shape == (6369, 8)
        and np.isfinite(scores).all()
        and np.all(scores.std(0) > 1e-6)
    )
    dest = root / "258-appraisal.npz"
    with dest.open("xb") as f:
        np.savez(
            f,
            index=idx,
            groups=clusters,
            scores=scores,
            center=center,
            coef=coef,
            offset=response,
        )
    return {
        "eligible": True,
        "fields": FIELDS,
        "counts": counts,
        "sizes": [int(sum(~valid)), int(sum(valid))],
        "teacher": G52,
        "base": Q64,
        "source": INTAKE,
        "parity": delta,
        "maeGain": mu.tolist(),
        "intervals": bounds.tolist(),
        "pin": lane.pin(dest),
        "draws": len(draw),
        "n": len(idx),
    }
