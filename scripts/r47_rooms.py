"""Opening and reaction designs. No new model calls. All W components stay on W."""

from pathlib import Path

import numpy as np
import r46_anchor as anchor
import r46_multiparty as turns
import r46_text as text
import word_table_lane as lane
from r46_fair import positive
from r46_panels import multi
from r46_textproof import bank
from r47_lock import seed


def cache(old, name, rows):
    f = old / "glass" / name
    report = lane.read(f / "features.json")
    sig, lookup = anchor.signature(rows)
    assert report["signature"] == sig
    bank(f, report)
    with np.load(f / "inputs.npz", allow_pickle=False) as a:
        ix = a["indices"]
        assert np.array_equal(ix, [[lookup[t] for t in row] for row in rows])
        solo = a["glass"][ix].astype(float)
        values = a["base"][ix].astype(float)
        room = values @ a["directions"].T
    return solo, room, report["features"]


def wbind(w, root, name, check):
    old = root.parents[1] / "r46/dec26a"
    if name == "TP275-bind":
        from r46_bind import checked_file, hab

        src = checked_file("multipref", "MultiPref-Train.jsonl")
        assert (
            lane.pin(src)
            == "6532cdfa3e1c983d9b2541eb5c76e23d70a07acd5cb03c38306ea69c2d0eebaf"
        )
        assert (
            lane.pin(src.parents[1] / "CARD.md")
            == "579be5b22b632c14c15ce6ce89f794e79eb1660b91ac786daa02b3bd01043d8e"
        )
        _, _, rooms = hab(check)
        raters = set()
        total = items = split = 0
        for _, v in multi(check, with_row=True):
            raters.update(v)
            total += len(v)
            items += 1
            split += int(min(v.values()) < 0 < max(v.values()))
        pairs, _, groups, _ = text.multi(check)
        _, _, digest = cache(old, "multi", pairs)
        return {
            "component": "W",
            "panels": {
                "people": len(raters),
                "ratings": total,
                "items": items,
                "splits": split,
                "distinctGroups": len(set(groups)),
                "features": digest,
            },
            "rooms": rooms,
            "staticOnly": True,
            "textTransfer": False,
            "synthesisEligible": False,
        }
    if name == "TP278-bind":
        rows, _, g, (_, mask) = text.wiki(old, check)
        glass, _, h = cache(old, "wiki", rows)
        return {
            "component": "W",
            "pairs": len(g),
            "isolated": int(mask.sum()),
            "coordinates": glass.shape[2],
            "features": h,
            "crossHost": False,
        }
    assert name == "TP276-bind"
    report = {}
    for key in ("C4", "B5"):
        inputs = turns.load_games(key, turns.sources(old, key), check)
        pairs, y, g, f, n, total = turns.collect(key, inputs)
        assert turns.admissible(key, y, g, f)
        solo, room, h = cache(old, turns.PART + "-" + key, pairs)
        assert solo.shape == (len(pairs), 2, 38) and room.shape == (len(pairs), 2, 5)
        held = f == 2 if key == "B5" else np.ones(len(f), dtype=bool)
        report[key] = {
            "kept": len(y),
            "excluded": n - len(y),
            "games": total,
            "testGames": len(set(g[held])),
            "features": h,
        }
    src = w.parent / "readers/data/casino/data/casino.json"
    assert lane.pin(src) == anchor.SOURCE
    n, pairs, conflict, g = anchor.inputs(src.read_text("utf8"))
    _, _, h = cache(old, anchor.PART, pairs)
    report["casino"] = {
        "openings": len(g),
        "raw": n,
        "groups": len(set(g)),
        "features": h,
        "variation": len(set(conflict)),
    }
    assert report["C4"]["kept"] == 5065 and report["B5"]["kept"] == 22131 and n == 396
    return {
        "component": "W",
        "localOnly": True,
        "panels": report,
        "independentAnchorsPassed": None,
    }


def interaction(previous, dials, opening):
    if not (previous.shape == (len(opening), 38) and dials.shape == (len(opening), 5)):
        raise ValueError("Invalid coordinates")
    z = (previous[:, :, None] * dials[:, None, :]).reshape(len(opening), 190)
    z[opening] = 0
    return z


def comparison(small, extra, y, tr, groups):
    # Matched training-only ridge. Both forecasts are held out by whole group.
    u = np.column_stack([small, extra])
    u = (u - u[tr].mean(0)) / np.maximum(u[tr].std(0), 1e-7)
    d = small.shape[1]
    gram = u[tr].T @ u[tr]
    gram.flat[:: len(gram) + 1] += 250.0
    v = u[tr].T @ (y[tr] - y[tr].mean())
    b = u[~tr, :d] @ np.linalg.solve(gram[:d, :d], v[:d])
    t = u[~tr] @ np.linalg.solve(gram, v)
    residual = y[~tr] - y[tr].mean()
    gain = ((residual - b) ** 2 - (residual - t) ** 2) / 2
    g = groups[~tr]
    score = np.bincount(g - g.min(), gain) / np.bincount(g - g.min())
    return [
        positive(score, 0.0045),
        float(score.mean()),
        float(score.std(ddof=1)),
        len(score),
    ]


def panel(i):
    rng = np.random.default_rng(seed(f"TP276-cal:jacobian:{i}"))
    n = 16000
    groups = np.arange(n) // 8
    training = groups < 1200
    first = np.arange(n) % 8 == 0
    g = rng.normal(size=(n, 38))
    prev = rng.normal(size=(n, 38))
    d = rng.normal(size=(n // 8, 5))[groups]
    shock = first & (np.abs(g[:, 0]) > 1.5)
    solo = np.column_stack((g, shock.astype(float)))
    z = interaction(prev, d, first)
    assert not z[first].any()
    y = (
        g[:, :4].mean(1)
        + 0.25 * shock
        + 0.3 * rng.normal(size=n // 8)[groups]
        + rng.normal(size=n)
    )
    signal = z @ rng.standard_normal(z.shape[1])
    planted = y + 0.25 * signal / signal[~first].std()
    # Rotate reactions by whole games inside train and test separately.
    idx = np.arange(n)
    for mask in (training, ~training):
        idx[mask] = np.roll(idx[mask], 8)
    assert np.all(groups[idx] != groups) and np.all(training[idx] == training)
    swap = interaction(prev[idx], d, first)
    post = ~first

    def postgain(a, outcome):
        return comparison(
            solo[post], a[post], outcome[post], training[post], groups[post]
        )

    return {
        "index": i,
        "solo": postgain(z, y),
        "yoked": postgain(swap, planted),
        "planted": postgain(z, planted),
        "opening": float(np.max(abs(z[first]))),
    }


def calibrate(root, check):
    assert lane.read(root / "results/TP276-bind.json")["result"]["component"] == "W"
    folder = root / "room-controls"
    folder.mkdir(exist_ok=True)
    out = Path(__file__).resolve().parent.parent
    rows = []
    hashes = []
    for i in range(200):
        check()
        dst = folder / f"{i:04}.json"
        if not dst.exists():
            lane.write(dst, {"row": panel(i), "script": lane.pin(Path(__file__))})
        v = lane.read(dst)
        assert v["script"] == lane.pin(Path(__file__)) and v["row"]["index"] == i
        rows.append(v["row"])
        hashes.append(lane.pin(dst))
        if i % 10 == 0:
            lane.write(out / "progress.json", {"unit": "TP276-cal", "panels": i + 1})
    a, b, c = (sum(r[k][0] for r in rows) for k in ("solo", "yoked", "planted"))
    import hashlib

    return {
        "solo": a,
        "yoked": b,
        "planted": c,
        "panels": len(rows),
        "openingMax": max(r["opening"] for r in rows),
        "passed": bool(max(a, b) <= 10 and a + b <= 18 and c >= 190),
        "pin": hashlib.sha256("".join(hashes).encode()).hexdigest(),
    }
