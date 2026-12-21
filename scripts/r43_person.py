"""Paired writer ICC contrasts, retaining the same sampled writers in every regime."""

import numpy as np
import word_table_lane as lane
from r43_b import triples
from r43_incidents import estimate, load, prepare, support
from r43_lock import seed
from r43_spark import panel
from rapid_gpu import require_pin


def weights(n, g):
    return np.stack(
        [np.bincount(ix, minlength=n) for ix in g.integers(n, size=(2000, n))]
    ).astype(float)


def summarize(x, w):
    n, _, m, d = x.shape
    a = x.mean(2)
    variance = x.var(2, ddof=1)
    parts = np.stack((a, a * a, variance), axis=1)
    avg, ms, within = (
        (w @ parts.reshape(n, -1) / n).reshape(-1, 3, 2, d).transpose(1, 0, 2, 3)
    )
    between = (ms - avg**2) * n / (n - 1) - within / m
    icc = between / (between + within)
    return (icc[:, 1] - icc[:, 0]).mean(-1), np.stack([icc[0], between[0], within[0]])


def score(z):
    q = float(z[0])
    ci = np.quantile(z[1:], [0.025, 0.975]).tolist()
    tail = float((1 + (z[1:] <= 0).sum()) / 2001)
    return {"estimate": q, "interval": ci, "tail": tail}


def calibration(b, check, root, deep):
    n = dict(b["counts"])[b["m"]]
    m = b["m"]
    sets = 100 if deep else 20
    cells = []
    for i, (spread, noise, shift) in enumerate(
        [
            (1, 1, 0),
            (1, 1, 1),
            (1.5, 1.5, 0),
            (1.25, 1, 0),
            (1.5, 1, 0),
            (2, 1, 0),
            (1, 1.5, 0),
        ]
    ):
        met = against = 0
        for k in range(sets):
            if k % 4 == 0:
                check()
            g = np.random.default_rng(seed(f"237-made:{deep}:{i}:{k}"))
            person = g.normal(0, 0.4, (n, 1, 10))
            r = person + g.normal(size=(n, m, 10))
            p = shift + person * spread + noise * g.normal(size=r.shape)
            diff, _ = summarize(
                np.stack((r, p), axis=1), np.vstack([np.ones(n), weights(n, g)])
            )
            s = score(diff)
            met += int(s["estimate"] > 0 and s["tail"] <= 0.05)
            against += int(s["interval"][1] < 0)
        cells.append([spread, noise, shift, sets, met, against])
        lane.write(root / f"cal-person-{deep}.json", cells)
    hits = [a[4] for a in cells[3:6]]
    rising = bool(np.all(np.diff(hits) >= 0) and hits[-1] > hits[0])
    return {
        "n": n,
        "m": m,
        "cells": cells,
        "rising": rising,
        "s_min": next((a[0] for a in cells[3:6] if a[4] >= 0.8 * sets), None),
        "passed": rising and sum(a[4] for a in cells[:3]) <= 0.35 * sets,
    }


def sample(x, w):
    d, s = summarize(x, w)
    avg = x.mean(2)
    raw = (
        np.mean((avg[:, 0] - avg[:, 0].mean(0)) * (avg[:, 1] - avg[:, 1].mean(0)), 0)
        * len(x)
        / (len(x) - 1)
    )
    scale = s[1]
    ok = (scale > 0).all(0)
    dis = np.zeros(len(raw))
    dis[ok] = raw[ok] / np.sqrt(scale[0, ok] * scale[1, ok])
    return d, s, dis, ok


def real(d, z, b, check):
    m = b["m"]
    ix = z["ix"]
    j = ix[2]
    groups, _, _ = support(ix, d, b["cut"])
    good = [r for r in groups.values() if min(map(len, r)) >= m]
    ten = d["ten"]
    x = (ten - ten.mean(0)) / ten.std(0)
    wps = z["tempo"][:, 0]

    def choices(gr):
        return [[np.array(a) for a in regime.values()] for regime in gr]

    persons = [choices(r) for r in good]
    aux = [
        [
            [a[np.isfinite(wps[j[a]])] for a in reg if np.isfinite(wps[j[a]]).any()]
            for reg in r
        ]
        for r in persons
    ]
    aux = [a for a in aux if min(map(len, a)) >= m]

    def readout(pop, v, label):
        g = np.random.default_rng(seed("237-real:" + label))
        w = np.vstack([np.ones(len(pop)), weights(len(pop), g)])
        draws = []
        parts = []
        cor = []
        ok = []
        for _ in range(50):
            check()
            take = np.array(
                [
                    [
                        [g.choice(reg[t]) for t in g.choice(len(reg), m, replace=False)]
                        for reg in r
                    ]
                    for r in pop
                ]
            )
            draw, s, c, f = sample(v[j[take]], w)
            draws.append(draw)
            parts.append(s)
            cor.append(c)
            ok.append(f)
        means = np.mean(parts, 0)
        stats = [
            [*a, float(c) if yes else None]
            for a, c, yes in zip(
                means.reshape(6, -1).T.tolist(),
                np.mean(cor, 0),
                np.all(ok, 0),
                strict=True,
            )
        ]
        return score(np.mean(draws, 0)), stats

    out, details = readout(persons, x, "channels")
    _, extra = readout(aux, wps[:, None], "wps") if len(aux) >= 11 else (None, [])
    word = (
        "met"
        if out["tail"] <= 0.05 / 3 and out["estimate"] > 0
        else "against"
        if out["interval"][1] < 0
        else "missed"
    )
    return dict(
        out, word=word, n=len(persons), m=m, wpsN=len(aux), components=details + extra
    )


def other(w, root, d, b, check):
    import json
    import zipfile

    import r43_tempo
    from day_archive_jobs import AREA, FILES, WIKI
    from w39_week41_gpu import talk_reader_key

    index = triples(d, False, check, restrict=False, other=True)
    lookup = {
        row["id"]: row["values"][0]
        for job in ("Q80", "Q81")
        for row in panel(w, job, "features")
        if row["values"] is not None
    }
    require_pin(AREA / WIKI, FILES[WIKI])
    needed = set(index[:3].ravel())
    tempo = np.full((len(d["u"]), 4), np.nan)
    with (
        zipfile.ZipFile(AREA / WIKI) as ar,
        ar.open("wiki-corpus/utterances.jsonl") as f,
    ):
        for i, line in enumerate(f):
            if i % 2048 == 0:
                check()
            if i in needed:
                r = json.loads(line)
                d["rating"][i] = lookup.get(talk_reader_key(r["id"]), np.nan)
                tempo[i] = r43_tempo.measure(r["text"])
    index = index[:, np.isfinite(d["rating"][index[1]])]
    u, x, v, *_ = prepare(
        d, {"ix": index, "tempo": tempo, "h": np.zeros(len(d["u"]))}, b["cut"]
    )
    return estimate(u, x, v[:, 0], "237-other-first", check)


def compute(w, root, unit, check):
    b = lane.read(root / "results/TP237-bind.json")["result"]
    if not b["m"]:
        return {"word": "could not say", "tail": 1, "reason": "floor"}
    if unit.startswith("TP237-cal-person"):
        return calibration(b, check, root, unit.endswith("deep"))
    d = load(root)
    if unit == "TP237-other-early":
        return other(w, root, d, b, check)
    assert unit == "TP237-person"
    cal = lane.read(root / "results/TP237-cal-person.json")["result"]
    if not cal["passed"]:
        return {"word": "could not say", "tail": 1, "reason": "calibration"}
    require_pin(root / "incidents.npz", b["pin"])
    with np.load(root / "incidents.npz") as f:
        return real(d, dict(f), b, check)
