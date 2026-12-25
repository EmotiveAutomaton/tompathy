"""Tier-three constructed four-horizon calibration. No readers or human trajectories."""

import hashlib
import time
from pathlib import Path

import numpy as np
import r45_dynamics as m
import r45_extended as ext
import word_table_lane as lane
from r45_lock import seed
from scipy.stats import multivariate_t

HOST = "B"
NEEDS = ("TP261-bind", "TP258-layers")
NAMES = [mode + "_" + name for mode in ("solo", "dyad") for name in m.FAMILIES] + list(
    ext.EXTRA
)
HORIZONS = (1, 3, 6, 12)
KINDS = [("plant", k, d) for k in (4, 8, 12) for d in (0.5, 1.0, 2.0)] + [
    (s, 0, 0.0) for s in ("drift", "shot", "echo")
]
FIRST = 2000


def scale(x, n=16):
    return (x - x[:, :5].mean(1, keepdims=True)) / np.maximum(0.1, x[:n].std((0, 1)))


def judges(x, tag):
    rng = np.random.default_rng(seed("TP261:grid:judges:" + tag))
    return np.clip(x[..., None] + rng.normal(size=(*x.shape, 5)) * 0.3, -2.0, 2.0)


def fixture(check):
    x, y, _ = m.made("plant", 4, 199999, 1.0)
    a = np.concatenate((scale(x), scale(y)), axis=2)
    b = a.copy()
    b[16:, 35:] += 30
    assert len(NAMES) == 18

    def features(z):
        yield from m.heads(z[:, :, :6], False, 4, 16)
        yield from m.heads(z, True, 4, 16)
        yield from ext.variants(z, judges(z, "fixture"), 4, 16)

    delta = []
    for l, r in zip(features(a), features(b), strict=True):
        check()
        assert l.shape[:2] == (40, 64) and np.isfinite(l).all() and np.isfinite(r).all()
        delta.append(float(np.max(abs(l[:, :35] - r[:, :35]))))
    assert len(delta) == 18 and max(delta) < 1.0e-10
    zeros = np.zeros((28, 6))
    logerr = float(
        abs(
            m.emission(zeros, 6)(zeros)
            - multivariate_t.logpdf(zeros, shape=np.eye(6) * 1.0e-5, df=6)
        ).max()
    )
    assert logerr < 1.0e-10
    return {"prefixMax": max(delta), "densityMax": logerr, "models": len(delta)}


def panel(kind, k, dose, i, check):
    label = f"{kind}:{k}:{i}"
    y, u, truth = m.made(kind, k, i, dose)
    y = scale(y)
    u = scale(u)
    n, t, d = y.shape
    assert (n, t, d) == (40, 64, 6)
    past = 5
    last = t - max(HORIZONS)
    size = last - past
    tr = 16 * size

    def flat(a):
        return a[:, past:last].reshape(n * size, -1)

    target = np.concatenate(
        [y[:, past + h : last + h] for h in HORIZONS], axis=2
    ).reshape(n * size, -1)
    solo = flat(np.concatenate([y, m.trend(y)], axis=-1))
    pair = np.column_stack((solo, flat(u)))
    trend = m.solve(solo, target, tr)
    scatter = trend[:tr].reshape(-1, d)
    df = max(
        (3.0, 4.0, 6.0, 9.0, 15.0, 30.0),
        key=lambda nu: m.emission(scatter, nu)(scatter).sum(),
    )

    def score(err):
        blocks = err.reshape(n * size, len(HORIZONS), d).transpose(1, 0, 2)
        values = [m.emission(v[:tr], df)(v).reshape(n, size).mean(1) for v in blocks]
        return np.stack(values, axis=1)

    def attach(z, meter):
        return score(m.solve(np.column_stack((meter, flat(z))), target, tr))

    ref = np.stack(
        (
            score(target - target[:tr].mean(0)),
            score(trend),
            score(m.solve(pair, target, tr)),
            attach(truth, pair),
        )
    )
    joint = np.concatenate((y, u), axis=-1)
    raters = judges(joint, label)
    models = []
    for rank in m.RANKS:
        check()
        candidates = [attach(z, solo) for z in m.heads(y, False, rank, 16)]
        candidates.extend(attach(z, pair) for z in m.heads(joint, True, rank, 16))
        for z in ext.variants(joint, raters, rank, 16):
            check()
            candidates.append(attach(z, pair))
        assert len(candidates) == len(NAMES)
        models.append(candidates)
    scores = np.array(models).transpose(1, 0, 2, 3)
    valid = scores[:, :, 16:24].mean((2, 3))
    chosen = valid.argmax(1)
    held = scores[np.arange(len(chosen)), chosen, 24:]
    both = np.concatenate((held, ref[3:4, 24:]), axis=0)
    gains = both[:, None] - ref[None, :3, 24:]
    rng = np.random.default_rng(seed("TP261:grid:CI:" + label))
    weights = rng.multinomial(16, np.full(16, 1.0 / 16), size=2000) / 16
    delta = gains[:, 1:].mean(-1)
    boot = delta @ weights.T
    limits = np.quantile(boot, [0.025, 0.975], axis=-1)
    ok = (limits[0] > 0) & (delta.mean(-1) >= 0.005)
    calls = ok[:, 0] & (ok[:, 1] | (np.arange(len(both)) < 6))
    assert np.isfinite(scores).all() and np.isfinite(boot).all()
    return {
        "calls": calls.astype(int).tolist(),
        "rank": np.asarray(m.RANKS)[chosen].tolist(),
        "validation": valid.tolist(),
        "limits": limits.tolist(),
        "gain": gains.mean(2).tolist(),
        "df": df,
    }


def run(w, root, check):
    assert not lane.read(root / "results/TP261-cal.json")["result"]["eligible"]
    controls = fixture(check)
    check()
    hashit = lambda: hashlib.sha256(
        "".join(
            lane.pin(Path(o)) for o in (__file__, m.__file__, ext.__file__)
        ).encode()
    ).hexdigest()
    pin = hashit()
    dest = root / "261-matrix"
    dest.mkdir(exist_ok=True)
    start = time.monotonic()
    proof = []
    summary = {}
    for kind, k, dose in KINDS:
        name = f"{kind}-{k}-{dose}"
        items = []
        for i in range(FIRST, FIRST + 100):
            check()
            p = dest / f"{name}-{i}.json"
            if not p.exists():
                begin = time.monotonic()
                r = panel(kind, k, dose, i, check)
                lane.write(
                    p,
                    {
                        "operator": pin,
                        "name": name,
                        "index": i,
                        "result": r,
                        "seconds": time.monotonic() - begin,
                    },
                )
            row = lane.read(p)
            assert (row["operator"], row["name"], row["index"]) == (pin, name, i)
            items.append(row["result"])
            proof.append(lane.pin(p))
            lane.write(
                root / "TP261-matrix-progress.json",
                {
                    "bank": name,
                    "saved": len(proof),
                    "total": 1200,
                    "elapsed": time.monotonic() - start,
                    "last": row["seconds"],
                },
            )
        decisions = np.array([a["calls"] for a in items])
        ranks = np.array([a["rank"] for a in items]) - k
        summary[name] = {
            "count": decisions.sum(0).tolist(),
            "first": decisions[:20].sum(0).tolist(),
            "within": (abs(ranks) <= 2).sum(0).tolist() if k else None,
            "bias": np.median(ranks, axis=0).tolist() if k else None,
            "mean": np.mean([a["gain"] for a in items], axis=0).tolist(),
        }
    methods = {}
    for j, name in enumerate(NAMES):
        good = True
        for k in [4, 8, 12]:
            low, mid, high = [summary[f"plant-{k}-{d}"] for d in (0.5, 1.0, 2.0)]
            good &= (
                low["count"][j] <= mid["count"][j] <= high["count"][j]
                and high["count"][j] >= 80
                and high["first"][j] >= 16
                and high["within"][j] >= 80
                and high["bias"][j] == 0
                and high["count"][-1] >= 80
            )
        null = [
            summary[f"{kind}-0-0.0"]["count"][j] for kind in ("drift", "shot", "echo")
        ]
        methods[name] = {
            "recovery": good,
            "null": null,
            "descriptiveScreen": good and max(null) <= 10 and sum(null) <= 24,
        }
    assert hashit() == pin and len(proof) == 1200
    return {
        "eligible": False,
        "humanOpen": False,
        "panels": len(proof),
        "horizons": HORIZONS,
        "methods": methods,
        "bank": summary,
        "order": NAMES + ["oracle"],
        "rivals": ["cloud", "drift", "dyad"],
        "fixture": controls,
        "operator": pin,
        "panelsPin": hashlib.sha256("".join(proof).encode()).hexdigest(),
    }
