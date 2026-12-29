"""R49. Ratings only. Never export keyed records or open the underlying source files."""

import os
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_sources import project
from r46_features import batchwrite
from r46_text import components
from r47_lock import seed

PREFIX = "DC-20261228-R49"
READY = "058b48b09cc5028453ff424953a188e56f884faae7f0e4ff2c9a80b6179dc571"
READBACK = "37f34b31742a5be58f30ed2abbe550dd70ad5b87c10c73f6100a660e6ba1d1a6"


def checked(base, slug):
    release = base / "_handoffs/repo-requests" / PREFIX
    assert (
        lane.pin(release / "READY.json") == READY
        and lane.pin(release / "ENGINE_READBACK.json") == READBACK
    )
    a = lane.read(release / "READY.json")
    assert a["state"] == "finished" and slug in a["ready"]
    (rule,) = [v for v in a["entries"] if v["slug"] == slug]
    data = base / "open" / slug
    for meta in [rule["manifest"], *rule["files"]]:
        p = (base / meta["path"]).resolve(strict=True)
        assert (
            p.is_relative_to(data)
            and p.stat().st_size == meta["bytes"]
            and lane.pin(p) == meta["sha256"]
        )
    if slug == "dices-990":
        overlap = lane.read(data / "dices_overlap_map.json")
        assert (
            overlap["shared_normalized_contexts"] == overlap["matching_full_pairs"] == 0
        )
    return data / "raw/ratings.csv"


def forecast(person, band, fold, y, check):
    assert min(y) >= 0 and len(np.unique(y)) > 1
    K = int(y.max()) + 1
    p = np.zeros((len(y), 2, K))
    n = int(person.max()) + 1
    for i in range(5):
        check()
        t = fold != i
        for b in np.unique(band):
            select = band == b
            fit = t & select
            ev = (~t) & select
            if not np.any(ev):
                continue
            ref = np.bincount(y[fit], minlength=K) + 0.5
            ref /= ref.sum()
            counts = np.zeros((n, K))
            np.add.at(counts, (person[fit], y[fit]), 1)
            p[ev, 0] = ref
            p[ev, 1] = ((counts + 16 * ref) / (16 + counts.sum(1, keepdims=True)))[
                person[ev]
            ]
    assert np.allclose(p.sum(2), 1) and p.min() > 0
    return p


def summarize(y, p, person, group, name, check):
    _, who, n = np.unique(person, return_counts=True, return_inverse=True)
    _, ix = np.unique(group, return_inverse=True)
    assert len(n) >= 11 and len(set(ix)) >= 11
    losses = -np.log(p[np.arange(len(y)), :, y])
    avg = np.column_stack([np.bincount(who, z) / n for z in losses.T]).mean(0)
    delta = losses[:, 0] - losses[:, 1]
    rng = np.random.default_rng(seed(name + ":crossed:0"))
    draws = []
    m = ix.max() + 1
    for i in range(2000):
        if i % 100 == 0:
            check()
        v = np.bincount(rng.integers(0, m, m), minlength=m)[ix]
        mass = np.bincount(who, weights=v)
        u = np.bincount(rng.integers(0, len(n), len(n)), minlength=len(n)) * (mass > 0)
        draws.append(
            float(
                np.average(
                    np.bincount(who, weights=delta * v) / mass.clip(1), weights=u
                )
            )
        )
    return {
        "rows": len(y),
        "people": len(n),
        "groups": int(m),
        "loss": avg.tolist(),
        "gain": float(avg[0] - avg[1]),
        "ci": np.quantile(draws, [0.025, 0.975]).tolist(),
    }, np.array(draws)


def run(root, name, check):
    dice = name == "TP275-opt-dices990"
    assert dice or name == "TP280-opt-multipico"
    slug = "dices-990" if dice else "multipico-perspectivist"
    f = checked(Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True), slug)
    fields = (
        ["rater_token", "item_token", "stem_token", "quality_excluded", "Q_overall"]
        if dice
        else [
            "annotator_token",
            "pair_token",
            "conversation_token",
            "language",
            "label",
        ]
    )
    rows = []
    seen = set()
    for i, row in enumerate(project(f, fields)):
        if i % 2000 == 0:
            check()
        r, k, s, _, label = row
        assert r and k and s and (r, k) not in seen
        seen.add((r, k))
        if label.strip():
            rows.append(row)
    assert len(seen) == (72103 if dice else 94342)
    r, k, s, q, y = map(np.array, zip(*rows, strict=True))
    people, person = np.unique(r, return_inverse=True)
    assert len(people) == (172 if dice else 506)
    groups = components([(("item", a), ("stem", b)) for a, b in zip(k, s, strict=True)])
    parts = {g: seed(name + ":group:" + str(g)) % 5 for g in set(groups)}
    fold = np.array([parts[g] for g in groups])
    band = np.zeros(len(y), int) if dice else np.unique(q, return_inverse=True)[1]
    labels, y = np.unique(y, return_inverse=True)
    assert 2 <= len(labels) <= 12
    flags = np.zeros(len(y), int)
    if dice:
        assert len(set(zip(person, q, strict=True))) == 172
        binary = {"true": 1, "1": 1, "yes": 1, "false": 0, "0": 0, "no": 0}
        flags = np.array([binary[x.strip().lower()] for x in q])
        assert (
            len(set(person[flags == 1])) == 12 and len(set(person[flags == 0])) == 160
        )
    p = forecast(person, band, fold, y, check)
    target = root / "ratings"
    target.mkdir(exist_ok=True)
    groupsets = {"all": np.ones(len(y), bool)}
    if dice:
        groupsets.update(flagged=flags == 1, unflagged=flags == 0)
    out = {}
    draws = {}
    for tag, b in groupsets.items():
        out[tag], draws[tag] = summarize(
            y[b], p[b], person[b], groups[b], name + ":" + tag, check
        )
    dst = target / (name + ".npz")
    assert not dst.exists()
    batchwrite(
        dst,
        person=person,
        group=groups,
        fold=fold,
        y=y,
        prob=p,
        flags=flags,
        band=band,
        **draws,
    )
    return {
        "pin": lane.pin(dst),
        "source": lane.pin(f),
        "panels": out,
        "excluded": len(seen) - len(y),
        "localOnly": True,
        "primary": False,
    }
