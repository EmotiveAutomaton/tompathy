"""Immutable panel banks. Tier 1 appends 800 new seeds to the original 200."""

import hashlib
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_fair import room
from r46_glass import room_panel
from r46_lock import seed
from r46_policy import safety, turn

DOSES = {
    267: (0.2, 0.30, 0.35, 0.55),
    268: (0.25, 0.45),
    269: (0.30,),
    270: (0.25,),
    271: (0.20, 0.30, 0.35),
    272: (0.25,),
}


def panel(n, i, deep):
    if n == 270:
        from r46_basin import audit

        return audit(i, deep)
    if n == 272:
        from r46_causal import audit

        return audit(i)
    op = {267: room, 268: turn, 269: safety, 271: room_panel}[n]
    z = []
    for j, dose in enumerate((0, 0, *DOSES[n])):
        r = np.random.default_rng(seed(f"{n}:panel:{i}:{j}"))
        z.append(op(r, dose, min(j, 2)))
    return z


def calibrate(n, root, check, deep):
    size = 1000 if deep else 200
    dest = root / f"cal-{n}"
    dest.mkdir(exist_ok=True)
    files = {
        267: ["fair"],
        268: ["policy", "fair"],
        269: ["policy", "fair"],
        270: ["basin", "fair"],
        271: ["glass", "fair"],
        272: ["causal", "fair"],
    }[n]
    operator = hashlib.sha256(
        "".join(
            lane.pin(Path(__file__).with_name(f"r46_{s}.py"))
            for s in ["cal", "lock", *files]
        ).encode()
    ).hexdigest()
    start = time.time()
    all_rows = []
    pins = []
    for first in range(0, size, 5):
        check()
        p = dest / f"{first:04}.json"
        if not p.exists():
            rows = []
            for i in range(first, first + 5):
                check()
                rows.append(np.asarray(panel(n, i, False), float).tolist())
            lane.write(p, {"begin": first, "operator": operator, "rows": rows})
        d = lane.read(p)
        assert d["begin"] == first and d["operator"] == operator and len(d["rows"]) == 5
        all_rows += d["rows"]
        pins.append(lane.pin(p))
        if first % 20 == 0:
            lane.write(dest / "progress.json", {"done": len(all_rows), "target": size})
    a = np.asarray(all_rows)
    assert np.isfinite(a).all()
    counts = a[:, :, 0].sum(0).astype(int)
    scale = size // 200
    nulls = counts[:2]
    ok = bool(
        nulls[0] <= (8 if n == 270 else 10) * scale
        and nulls[1] <= 10 * scale
        and sum(nulls) <= 18 * scale
    )
    diag = {}
    if n == 267:
        ok &= bool(counts[3] >= 170 * scale and counts[4] >= 180 * scale)
        diag = {
            "loudFlip": a[:, :, 1].mean(0).tolist(),
            "leaderZero": float(a[:, 4, 2].mean()),
        }
    if n == 268:
        gate = lane.read(root / "results/TP268-poles.json")["result"]
        diag = {
            "simOrder": float(a[:, :, 1].max()),
            "factualSingle": gate["control"],
            "cut": gate["tau"],
        }
        ok &= bool(
            gate["eligible"]
            and diag["simOrder"] < 0.03
            and min(counts[2:]) >= 180 * scale
        )
    if n == 269:
        diag = {"degeneratePasses": int(a[:, :, 1].sum())}
        ok &= bool(counts[2] >= 185 * scale and not diag["degeneratePasses"])
    if n == 270:
        diag = {
            "kWithinOne": int(counts[3]),
            "plantedK": [9, 10, 13, 16],
            "estimatedK": np.bincount(a[:, 3, 1].astype(int), minlength=19).tolist(),
        }
        ok &= bool(counts[2] >= 185 * scale and counts[3] >= 170 * scale)
    if n == 271:
        diag = {"meanECE": float(a[:, 1, 1].mean()), "maxCov": float(a[:, :, 2].max())}
        ok &= bool(
            counts[3] >= 170 * scale
            and counts[4] >= 185 * scale
            and diag["meanECE"] < 0.03
        )
    if n == 272:
        diag = {"maxLeak": float(a[:, :, 1].max())}
        ok &= bool(diag["maxLeak"] < 1e-7)
    return {
        "eligible": ok,
        "operator": operator,
        "bank": hashlib.sha256("".join(pins).encode()).hexdigest(),
        "panels": size,
        "seconds": time.time() - start,
        "nulls": nulls.tolist(),
        "recovery": counts[2:].tolist(),
        "dose": list(DOSES[n]),
        "diagnostics": diag,
    }
