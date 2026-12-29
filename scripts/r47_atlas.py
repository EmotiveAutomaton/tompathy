"""Unlabelled Tier 3 atlas from the verified cache. No audio decoder or label reader."""

import hashlib
import os
import zipfile
from pathlib import Path

import numpy as np
import r47_cone as cone
import word_table_lane as lane
from r47_lock import seed
from r47_voice import parent, white
from scipy.linalg import eigh, subspace_angles

ATLAS = "TP277-layer-cone-atlas"
CARRIERS = "TP277-ext-carrier"
SIZES = {"C3": (1085, 11), "crema": (7404, 91), "C3b": (6996, 20)}


def axes(x, train):
    """Whiten a training-only projection, including the dual case for small panels."""
    h = x.astype(float)
    h -= h[train].mean(0)
    a = h[train]
    dual = len(a) < h.shape[1]
    cov = a @ a.T if dual else a.T @ a
    v, b = eigh(cov, subset_by_index=(len(cov) - 32, len(cov) - 1), check_finite=False)
    if v.min() <= v.max() * 1e-10 or not np.isfinite(v).all():
        raise ValueError("insufficient layer rank")
    if dual:
        b = a.T @ b / np.sqrt(v)
    projected = h @ b
    projected[train], projected[~train] = white(projected[train], projected[~train])
    if not np.isfinite(projected).all():
        raise ValueError("nonfinite feature")
    return projected


def fit_fold(x, g, j, key, check):
    test = g % 5 == j
    dev = g % 5 == (j + 1) % 5
    train = ~(test | dev)
    assert not set(g[train]) & set(g[test])
    a = axes(x, train)
    bank = []
    for k in range(6, 25):
        check()
        params = cone.fit(a[train], k, seed(f"{ATLAS}:{key}:{j}:{k}"))
        bank.append((cone.score(a[dev], params).mean(0), params))
    best = np.argmax(np.stack([q[0] for q in bank]), axis=0)
    values = np.column_stack(
        [cone.score(a[test], bank[b][1])[:, m] for m, b in enumerate(best[:2])]
    )
    assert np.isfinite(values).all()
    actor = {
        str(i): float(np.mean(values[g[test] == i, 0] - values[g[test] == i, 1]))
        for i in np.unique(g[test])
    }
    left, right = [
        cone.fit(
            a[train & ((g // 5) % 2 == i)],
            int(6 + best[0]),
            seed(f"{ATLAS}:{key}:{j}:side:{i}"),
        )[0]
        for i in range(2)
    ]
    return {
        "cosine": float(cone.stability(left, right)),
        "grassmann": float(np.mean(np.cos(subspace_angles(left.T, right.T)) ** 2)),
        "held": actor,
        "k": (best[:2] + 6).tolist(),
    }


def load(old, ext, base, tag, check):
    n, m = SIZES[tag]
    values = np.empty((13, n, 2304), np.float32)
    who = []
    bank = hashlib.sha256()
    for i, (f, actor, sig, h) in enumerate(cone.inventory(old, ext, base, tag)):
        if i % 64 == 0:
            check()
        pin = lane.pin(f)
        assert not h or pin == h
        bank.update(pin.encode())
        with np.load(f, allow_pickle=False) as z:
            assert z["signature"].item() == sig
            raw = z["signal"]
            assert raw.shape == (13, 3, 768) and np.isfinite(raw).all()
            values[:, i, :] = raw.reshape(13, -1)
        who.append(actor)
    assert len(who) == n and len(set(who)) == m
    order = sorted(set(who), key=lambda a: seed("TP277-cone:" + tag + ":" + str(a)))
    lookup = {s: i for i, s in enumerate(order)}
    return values, np.array([lookup[a] for a in who]), bank.hexdigest()


def carriers(base, old, ext, folder, check):
    _, slug, file = cone.ARCHIVES[0]
    with zipfile.ZipFile(base / "open" / slug / "raw" / file) as z:
        names = sorted(
            f
            for f in z.namelist()
            if f.lower().endswith(".wav") and not Path(f).name.startswith(".")
        )
    code = [Path(s).stem.split("_")[1] for s in names]
    kinds = sorted(set(code), key=lambda s: seed(CARRIERS + ":" + s))
    assert len(kinds) == 12 and len(code) == 7404
    token = np.asarray([kinds.index(s) for s in code])
    x, g, hashes = load(old, ext, base, "crema", check)
    # The registered nuisance comparison uses the centre of the earlier range.
    y = cone.center(x[4].astype(float), g)
    del x
    scores = []
    for j in range(5):
        tr = g % 5 != j
        projection = axes(y, tr)
        for i in range(10):
            check()
            rng = np.random.default_rng(seed(f"{CARRIERS}:pair:{j}:{i}"))
            codes = rng.permutation(12)
            # Compare identical actor halves under matched and complementary carriers.
            models = []
            for side, s in [(0, codes[:6]), (1, codes[:6]), (1, codes[6:])]:
                pick = tr & ((g // 5) % 2 == side) & np.isin(token, s)
                models.append(np.flatnonzero(pick))
            m = min(map(len, models))
            assert m > 100
            left, matched, different = [
                cone.fit(
                    projection[rng.choice(indices, m, replace=False)],
                    12,
                    seed(f"{CARRIERS}:fit:{j}:{i}:{min(t, 1)}"),
                )[0]
                for t, indices in enumerate(models)
            ]
            scores.append(
                [
                    j,
                    i,
                    m,
                    float(cone.stability(left, matched)),
                    float(cone.stability(left, different)),
                ]
            )
    path = folder / "carrier.json"
    lane.write(path, scores)
    return {
        "localOnly": True,
        "rows": len(scores),
        "matched": np.mean([z[3] for z in scores]).item(),
        "different": np.mean([z[4] for z in scores]).item(),
        "cache": hashes,
        "pin": lane.pin(path),
    }


def run(root, name, check):
    old, ext = parent(root)
    assert not lane.read(root / "results/TP277-cal.json")["result"]["passed"]
    assert lane.read(root / "results/TP277-cone.json")["result"]["supervised"] is False
    folder = root / "layers"
    folder.mkdir(exist_ok=True)
    dest = Path(__file__).resolve().parents[1] / "progress.json"
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    if name == CARRIERS:
        assert (
            lane.read(root / ("results/" + ATLAS + ".json"))["result"]["panels"] == 39
        )
        return carriers(base, old, ext, folder, check)
    assert name == ATLAS
    out = {}
    for tag in SIZES:
        check()
        lane.write(dest, {"unit": name, "source": tag, "step": "verify"})
        x, g, pin = load(old, ext, base, tag, check)
        for k in range(13):
            key = f"{tag}-{k:02}"
            mat = cone.center(x[k], g)
            rows = []
            for j in range(5):
                check()
                f = folder / f"{key}-{j}.json"
                lane.write(dest, {"unit": name, "source": tag, "layer": k, "fold": j})
                if not f.exists():
                    lane.write(
                        f,
                        {
                            "cache": pin,
                            "code": lane.pin(Path(__file__)),
                            "operator": lane.pin(Path(cone.__file__)),
                            "fold": j,
                            "key": key,
                            "result": fit_fold(mat, g, j, key, check),
                        },
                    )
                row = lane.read(f)
                assert (
                    row["cache"] == pin
                    and row["code"] == lane.pin(Path(__file__))
                    and row["operator"] == lane.pin(Path(cone.__file__))
                    and row["fold"] == j
                    and row["key"] == key
                )
                rows.append((row["result"], lane.pin(f)))
            all_scores = {s: v for r, h in rows for s, v in r["held"].items()}
            assert len(all_scores) == SIZES[tag][1]
            out[key] = {
                "hashes": [h for r, h in rows],
                "k": [r["k"][0] for r, h in rows],
                "gain": float(np.mean(list(all_scores.values()))),
                "cosine": float(np.mean([r["cosine"] for r, h in rows])),
                "grassmann": float(np.mean([r["grassmann"] for r, h in rows])),
            }
        del x
    return {
        "panels": len(out),
        "cells": out,
        "localOnly": True,
        "supervised": False,
        "audioDecodes": 0,
    }
