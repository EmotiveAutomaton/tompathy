"""TP237. The frozen incident builder, exposure audit, tempo and writer-share checks."""

import json
import zipfile
from collections import defaultdict

import numpy as np
import r43_tempo
import word_table_lane as lane
from r43_b import triples
from r43_lock import seed
from rapid_gpu import require_pin

TEST = "b955904161aed3296e6406d3b553f98470d20fd480ffe2fcfc3580caaa8b5421"


def load(root):
    require_pin(root / "results/TP236-test.json", TEST)
    b = lane.read(root / "results/TP236-bind.json")["result"]
    require_pin(root / "talk.npz", b["talkPin"])
    require_pin(root / "tp236.npz", b["pin"])
    with np.load(root / "talk.npz") as z:
        d = dict(z)
    with np.load(root / "tp236.npz") as z:
        d["rating"] = np.fmax(z["early"], z["new"])
    return d


def support(ix, d, cut):
    i, k, _, _ = ix
    groups = defaultdict(lambda: [defaultdict(list), defaultdict(list)])
    for n, (u, r, p) in enumerate(
        zip(d["u"][i], d["room"][i], d["rating"][k] <= cut, strict=True)
    ):
        groups[u][int(p)][r].append(n)
    counts = [
        [m, sum(min(map(len, g)) >= m for g in groups.values())] for m in range(2, 6)
    ]
    m = max(
        [n for n, num in counts if num >= 200] or ([2] if counts[0][1] >= 80 else [0])
    )
    return groups, counts, m


def bind(root, d, check):
    from day_archive_jobs import AREA, FILES, WIKI

    r43_tempo.fixture()
    ix = triples(d, False, check, restrict=False)
    valid = np.isfinite(d["rating"][ix[1]])
    ix = ix[:, valid]
    i, k, j, same = ix
    assert np.isfinite(d["rating"]).sum() == 90862
    cut = float(np.nanquantile(d["rating"], 1 / 3))
    assert cut < 4
    groups, counts, m = support(ix, d, cut)
    prov = d["rating"][k] <= cut
    mid = (~prov) & (d["rating"][k] < 4)
    cells = [
        [int((z & (same == s)).sum()) for s in [1, 0]]
        for z in (prov, mid, d["rating"][k] >= 4)
    ]
    path = AREA / WIKI
    require_pin(path, FILES[WIKI])
    tempo = np.full((len(d["u"]), 4), np.nan)
    needed = np.zeros(len(tempo), bool)
    needed[ix[:3]] = True
    with (
        zipfile.ZipFile(path) as archive,
        archive.open("wiki-corpus/utterances.jsonl") as f,
    ):
        for n, line in enumerate(f):
            if n % 1024 == 0:
                check()
            if needed[n]:
                tempo[n] = r43_tempo.measure(json.loads(line)["text"])
    assert n + 1 == len(tempo)
    # The stored talk table carries ordinal writers, not TP168 event keys.
    h = np.zeros(d["u"].max() + 1, int)
    h[np.random.default_rng(seed("237-halves")).permutation(len(h))[: len(h) // 2]] = 1
    file = root / "incidents.npz"
    with file.open("xb") as f:
        np.savez(f, ix=ix, tempo=tempo, h=h)
    shape = []
    for a in [i, k, j]:
        v = tempo[a, 0]
        shape.append(
            [
                int(np.isfinite(v).sum()),
                *np.nanquantile(v, [0.1, 0.25, 0.5, 0.75, 0.9]).tolist(),
            ]
        )
    valid = np.isfinite(tempo[ix[:3], 0]).all(0)
    shared = np.intersect1d(d["u"][i[valid & prov]], d["u"][i[valid & ~prov]])
    return {
        "cut": cut,
        "incidents": len(i),
        "writers": len(groups),
        "bands": cells,
        "m": m,
        "counts": counts,
        "complete": int(valid.sum()),
        "both": len(shared),
        "direct": float(np.mean(d["p"][j] == k)),
        "wps": shape,
        "splitter": lane.pin(r43_tempo.__file__),
        "halfSeed": seed("237-halves"),
        "pin": lane.pin(file),
        "prior": "TP208 and TP236 selected high-RAGE triples. No earlier unrestricted incident or sentence-length study identified.",
    }


def centered(u, x):
    n = np.bincount(u)
    s = np.zeros((len(n), x.shape[1]))
    np.add.at(s, u, x)
    return x - s[u] / n[u, None]


def prepare(d, z, cut):
    i, k, j, _same = z["ix"]
    v = z["tempo"]
    gap = (d["t"][j] - d["t"][k]) / 3600
    assert np.min(gap) > 0
    x = np.c_[d["rating"][k] <= cut, v[i, 0], v[k, 0], np.log(gap)]
    return d["u"][i], x, v[j], z["h"][d["u"][i]], d["p"][j] == k, gap


def estimate(u, x, y, label, check, contrasts=None):
    mask = np.isfinite(x).all(1) & np.isfinite(y)
    count = np.bincount(u[mask], minlength=u.max() + 1)
    mask &= count[u] > 1
    uu, who = np.unique(u[mask], return_inverse=True)
    if len(uu) < 11:
        return None
    a = centered(who, np.c_[x[mask], y[mask]])
    n = len(uu)
    p = x.shape[1]
    m = np.zeros((n, p, p + 1))
    np.add.at(m, who, a[:, :-1, None] * a[:, None, :])

    def solve(t):
        return np.linalg.solve(t[..., :p], t[..., p:])[..., 0]

    if np.linalg.matrix_rank(m.sum(0)[:, :-1]) < p:
        return None
    co = solve(m.sum(0))
    c = np.eye(p)[:1] if contrasts is None else contrasts
    g = np.random.default_rng(seed(label))
    rep = []
    for _ in range(10):
        check()
        draw = g.integers(0, n, size=(200, n))
        w = np.stack([np.bincount(b, minlength=n) for b in draw])
        rep.append(solve((w @ m.reshape(n, -1)).reshape(-1, p, p + 1)) @ c.T)
    vals = np.vstack(rep)
    assert np.isfinite(vals).all()
    return {
        "n": int(mask.sum()),
        "writers": n,
        "estimate": (c @ co).tolist(),
        "interval": np.quantile(vals, [0.025, 0.975], axis=0).T.tolist(),
        "tail": ((1 + (vals >= 0).sum(0)) / 2001).tolist(),
    }


def tempo_test(u, x, y, h, label, check, alpha):
    r = estimate(u, x, y, label, check)
    if r is None:
        return {"word": "could not say", "tail": [1]}
    half = []
    for g in [0, 1]:
        a = (h == g) & np.isfinite(y) & np.isfinite(x).all(1)
        _, ix = np.unique(u[a], return_inverse=True)
        mat = centered(ix, np.c_[x[a], y[a]])
        half.append(float(np.linalg.lstsq(mat[:, :-1], mat[:, -1], rcond=None)[0][0]))
    word = (
        "met"
        if r["tail"][0] <= alpha and max(half + [r["estimate"][0]]) < 0
        else "against"
        if r["interval"][0][0] > 0
        else "missed"
    )
    return dict(r, halves=half, word=word)


def caltempo(root, data, check, deep):
    u, x, v, h, _, _ = data
    valid = np.isfinite(x).all(1) & np.isfinite(v[:, 0])
    u, x, y, h = u[valid], x[valid], v[valid, 0], h[valid]
    groups = defaultdict(list)
    for i, k in enumerate(u):
        groups[k].append(i)
    groups = [np.array(g) for g in groups.values() if len(g) > 1]
    n = 100 if deep else 20
    cells = []
    for effect in ["shuffle", "style", 0.25, 0.5, 1, 2]:
        counts = defaultdict(int)
        for j in range(n):
            lab = f"237-tempo:{deep}:{effect}:{j}"
            g = np.random.default_rng(seed(lab))
            xp = x.copy()
            yp = y.copy()
            if effect == "shuffle":
                for a in groups:
                    xp[a, 0] = g.permutation(x[a, 0])
            elif effect == "style":
                for a in groups:
                    pool = y[a[x[a, 0] == 0]]
                    yp[a] = g.choice(pool, len(a)) if len(pool) else np.nan
            else:
                yp -= effect * x[:, 0]
            res = tempo_test(u, xp, yp, h, lab + "draw", check, 0.05)
            counts[res["word"]] += 1
            lane.write(
                root / f"tempo-cal-{deep}.json",
                {"cell": effect, "count": j + 1, "cells": cells},
            )
        cells.append(
            [effect, n, counts["met"], counts["against"], counts["could not say"]]
        )
    hit = [a[2] for a in cells[2:]]
    rising = bool(np.all(np.diff(hit) >= 0) and hit[-1] > hit[0])
    return {
        "cells": cells,
        "s_min": next((a[0] for a in cells[2:] if a[2] >= 0.8 * n), None),
        "rising": rising,
        "passed": rising
        and sum(a[2] for a in cells[:2]) <= n // 4
        and not sum(a[4] for a in cells),
    }


def main_tempo(data, check):
    u, x, v, h, direct, gap = data
    r = tempo_test(u, x, v[:, 0], h, "237-real", check, 0.05 / 3)
    bands = np.eye(3)[(gap >= 1).astype(int) + (gap > 24).astype(int)]
    for name, cov in [("separate", bands * x[:, 2, None]), ("common", x[:, 2])]:
        mat = np.c_[bands * x[:, 0, None], bands[:, 1:], x[:, 1], cov, x[:, 3]]
        c = np.eye(mat.shape[1])[:3]
        r[name] = estimate(
            u, mat, v[:, 0], "237-gap", check, np.vstack([c, c[0] - c[2]])
        )
    r["direct"] = [
        estimate(
            u[direct == b], x[direct == b], v[direct == b, 0], f"237-dir{b}", check
        )
        for b in [True, False]
    ]
    r["adjusted"] = estimate(u, np.c_[x, v[:, 3]], v[:, 0], "237-len", check)
    return r


def compute(w, root, unit, check):
    d = load(root)
    if unit == "TP237-bind":
        return bind(root, d, check)
    b = lane.read(root / "results/TP237-bind.json")["result"]
    require_pin(root / "incidents.npz", b["pin"])
    with np.load(root / "incidents.npz") as f:
        z = dict(f)
    data = prepare(d, z, b["cut"])
    if unit.startswith("TP237-cal-tempo"):
        return caltempo(root, data, check, unit.endswith("deep"))
    if unit in ("TP237-tempo", "TP237-beside"):
        cal = lane.read(root / "results/TP237-cal-tempo.json")["result"]
        if not cal["passed"] or b["both"] < 200:
            return {
                "word": "could not say",
                "reason": "calibration or floor",
                "tail": [1],
            }
        if unit == "TP237-tempo":
            return main_tempo(data, check)
        u, x, v, _, _, _ = data
        ten = d["ten"][z["ix"][2]]
        return {
            k: estimate(u, a, y, "237:" + k, check)
            for k, a, y in [
                ("slope", x, v[:, 1]),
                ("final", x, v[:, 2]),
                ("length", x, v[:, 3]),
                ("rage", x, ten[:, 5]),
                ("fear", x, ten[:, 6]),
                ("circular", v[:, 0, None], ten[:, 5]),
            ]
        }
    raise ValueError(unit)
