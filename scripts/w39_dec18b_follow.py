"""Small W passes on the existing frozen cache, never on new source texts."""

import time

import numpy as np
from scipy.special import log_softmax
from scipy.stats import binomtest
from w39_dec18b_gpu import lane
from w39_dec18b_rank import directml, feature_table, representation
from w39_dec18b_selector import (
    context,
    contrast,
    key,
    loss,
    matched,
    means,
    records,
    study,
)
from w39_dec18b_trace import masks


def score_binary(x, y, tr, safe, offset=None):
    safe()
    design = np.stack([np.zeros_like(x), x], axis=1)
    cpu, coef = study(design.reshape(len(x) * 2, -1), y, tr, offset)
    run = directml(design)
    before = time.perf_counter()
    trial = run(design[:32], coef)
    cold = time.perf_counter() - before
    start = time.perf_counter()
    warm = run(design[:32], coef)
    elapsed = time.perf_counter() - start
    z = run(design, coef)
    mirror = run(design[:, ::-1], coef)[:, ::-1]
    dev = log_softmax((z + mirror) / 2 + (0 if offset is None else offset), axis=1)
    err = float(
        max(
            np.abs(cpu - dev).max(),
            np.abs(z - mirror).max(),
            np.abs(trial - warm).max(),
        )
    )
    if not np.isfinite(dev).all() or err > 1e-4:
        raise ValueError("Device parity")
    return dev, coef, [err, cold, elapsed]


def report(rows, y, bank, devtimes, tags):
    tr, dv, te, u, t = masks(rows)
    values = {}
    tables = []
    for name, p in bank.items():
        L = loss(p, y)
        values[name] = L[te]
        tables.append(
            [
                name,
                int(tr.sum()),
                int(dv.sum()),
                int(te.sum()),
                int(y[te].sum()),
                float(means(L[dv], u[dv]).mean()),
                float(means(L[te], u[te]).mean()),
                *devtimes[name],
            ]
        )
    rival, test = tags
    return {
        "columns": [
            "model",
            "train",
            "dev",
            "test",
            "test events",
            "dev nats",
            "test nats",
            "max error",
            "cold 32 s",
            "warm 32 s",
        ],
        "rows": tables,
        "paired": contrast(values[rival], values[test], u[te], t[te], rival + test),
        "rival": rival,
        "focal": test,
    }


def risk(rows, x, safe):
    ix = np.array([i for i, r in enumerate(rows) if r["y"] and "20" in r["retention"]])
    taken = sum(r["y"] > 0 for r in rows)
    rows = [rows[i] for i in ix]
    tr, _, _, _, _ = masks(rows)
    y = np.array([int(r["retention"]["20"] < 1) for r in rows])
    chosen = np.array([r["y"] - 1 for r in rows])
    # Indexing a display by the actual choice is legal only after insertion.
    a = x[ix, chosen]
    a = (a - a[tr].mean(0)) / a[tr].std(0).clip(0.01)
    base = np.c_[
        np.ones(len(y)), np.eye(5)[chosen], [r["requested"] for r in rows], a[:, :3]
    ]
    bank = {}
    device = {}
    for tag, d in [
        ("direct", np.c_[base, np.zeros_like(a[:, 3:])]),
        ("semantic", np.c_[base, a[:, 3:]]),
    ]:
        bank[tag], _, device[tag] = score_binary(d, y, tr, safe)
    z = report(rows, y, bank, device, ("direct", "semantic"))
    z.update(
        accepted=taken,
        censored=taken - len(ix),
        clock="After insertion. Loss of any original span by operation 20 among observed insertions, including replacements.",
    )
    return z, rows, bank


def control(rows, x, safe):
    tr, dev, te, u, _t = masks(rows)
    y = np.array([int(r["y"] > 0) for r in rows])
    first, ids, prior, last = context(rows)
    personal = np.c_[prior, (ids > 0), ids >= 0]
    base = x.mean(1)
    base = (base - base[tr].mean(0)) / base[tr].std(0).clip(0.01)
    design = np.c_[np.ones(len(rows)), base, [r["requested"] for r in rows]]
    bank = {}
    device = {}
    bank["fixed"], _, device["fixed"] = score_binary(design, y, tr, safe)
    r = np.random.default_rng(key("G71-projection"))
    rotated = personal @ np.linalg.qr(r.normal(size=(8, 8)))[0]
    # A full-rank rotation of the same history should be equivalent for ridge.
    for name, d in [
        ("last", np.c_[last, np.zeros((len(y), 2))]),
        ("rotated", rotated),
        ("history", personal),
    ]:
        bank[name], coef, device[name] = score_binary(d, y, tr, safe, bank["fixed"])
    gap = float(np.max(np.abs(bank["rotated"] - bank["history"])))
    assert gap < 1e-4
    rival = min(
        ["fixed", "last"], key=lambda k: means(loss(bank[k], y)[dev], u[dev]).mean()
    )
    z = report(rows, y, bank, device, (rival, "history"))
    pool = sorted(set(u[te]) & set(first))
    # Only the first uptake flag is exchanged. The other offsets are invariant.
    R = np.random.default_rng(key("G71-control"))
    hits = 0
    moved = []
    changed = []
    logits = (bank["fixed"][te, 1] - bank["fixed"][te, 0]) + personal[te] @ coef
    rival_loss = loss(bank[rival][te], y[te])
    for i in range(200):
        if i % 20 == 0:
            safe()
        m = matched(first, pool, R)
        shift = {a: int(first[b][2] > 0) - int(first[a][2] > 0) for a, b in m.items()}
        delta = np.array(
            [
                shift.get(a, 0) if j >= 0 else 0
                for a, j in zip(u[te], ids[te], strict=True)
            ]
        )
        moved.append(sum(a != b for a, b in m.items()))
        changed.append(int((delta != 0).sum()))
        v = logits + coef[-2] * delta
        L = means(rival_loss - (np.logaddexp(0, v) - y[te] * v), u[te])
        if (
            L.mean() > 0.005
            and np.quantile(L[R.integers(len(L), size=(2000, len(L)))].mean(1), 0.025)
            > 0
        ):
            hits += 1
    z.update(
        projectionGap=gap,
        donors=len(pool),
        maxMoved=max(moved),
        drawsChangingCodes=sum(c > 0 for c in changed),
        passes=hits,
        void=hits >= 21,
        shuffleInterval=list(binomtest(hits, 200).proportion_ci()),
        clock="Earlier completed sessions only. Rotation checks equal capacity. Only the first uptake bit is shuffled. Limited donor support cannot qualify the whole history block.",
    )
    return z, rows, bank


def transfer(rows, x, safe):
    tr, _dv, te, u, t = masks(rows)
    y = np.array([int(r["y"] > 0) for r in rows])
    buckets = np.array([key("G72:" + s) % 5 for s in t])
    bank = {}
    device = {}
    counts = []
    base = np.c_[x.mean(1), x.std(1)]
    for i in range(5):
        safe()
        train = tr & (buckets != i)
        held = buckets == i
        assert not set(t[train]) & set(t[held]) and not set(u[train]) & set(u[te])
        counts.append([i, int(train.sum()), int((te & held).sum())])
        a = (base - base[train].mean(0)) / base[train].std(0).clip(0.01)
        for name in ("direct", "semantic"):
            keep = (
                np.arange(a.shape[1]) % x.shape[-1] < 3
                if name == "direct"
                else np.ones(a.shape[1], bool)
            )
            d = np.c_[np.ones(len(a)), [r["requested"] for r in rows], a * keep]
            p, _, timing = score_binary(d, y, train, safe)
            bank.setdefault(name, np.full_like(p, np.nan))[held] = p[held]
            device.setdefault(name, []).append(timing)
    assert all(np.isfinite(p).all() for p in bank.values())
    clocks = {k: np.max(times, axis=0).tolist() for k, times in device.items()}
    z = report(rows, y, bank, clocks, ("direct", "semantic"))
    z.update(
        byBucket=counts,
        clock="Uptake before response. Five disjoint task buckets within the fixed writer split. Train denotes available pool. Actual training rows vary by bucket. Timings are worst of five device calls, excluding fitting and editor rendering.",
    )
    return z, rows, bank


def measure(w, out, safe, name):
    rows = records(w)
    x = representation(feature_table(w, safe), rows)
    z, rows, bank = {"G70": risk, "G71": control, "G72": transfer}[name](rows, x, safe)
    te = masks(rows)[2]
    f = out / "predictions.npz"
    saved = {k: p[te] for k, p in bank.items()}
    ids = np.array([r["id"] for r in rows])[te]
    np.savez(f, **saved, id=ids)
    with np.load(f, allow_pickle=False) as a:
        assert np.array_equal(a["id"], ids) and len(set(ids)) == len(ids)
        for k, p in saved.items():
            assert np.array_equal(a[k], p) and np.allclose(np.exp(p).sum(1), 1)
    z.update(source=lane.pin(w / "jobs/G68/done.json"), forecastPin=lane.pin(f))
    return z
