"""Confound panels before outcomes. Real designs enter without follow-up labels."""

import time

import numpy as np
import word_table_lane as lane
from r44_lock import seed
from scipy.special import expit


def receipt(root, name):
    return lane.read(root / "results" / (name + ".json"))["result"]


def center(x, c):
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        return x - (np.bincount(c, x) / np.maximum(1, np.bincount(c)))[c]
    return np.column_stack([center(z, c) for z in x.T])


def standard(x):
    return (x - x.mean(0)) / np.maximum(1e-9, x.std(0))


def cadence(root, outcome=False):
    from r44_meetings import load, triples

    rows = []
    for a, (tag, corp) in enumerate(sorted(load(root).items())):
        assert tag == ("ami", "icsi")[a]
        for x in corp.values():
            for n, o, d, q in triples(x):
                i, k, j = x[n - 1 : n + 2]
                r = [i[2], a, int(o or d), i[4], k[4], k[3], q, o, d]
                if outcome:
                    r.extend([j[4], j[3], j[0] - k[1]])
                rows.append(r)
    c = np.unique([r[0] for r in rows], return_inverse=True)[1]
    z = np.array([r[1:] for r in rows], float)
    keep = (np.minimum(np.bincount(c, z[:, 1]), np.bincount(c, 1 - z[:, 1])) >= 3)[c]
    c = np.unique(c[keep], return_inverse=True)[1]
    z = z[keep]
    assert len(z) == 39642 and c.max() == 234
    x = center(np.column_stack((z[:, 1:5], np.eye(4)[z[:, 5].astype(int), 1:])), c)
    return z, c, x


def repair(root, letters="RH"):
    f = root / "repair.npz"
    assert lane.pin(f) == receipt(root, "TP247-bind")["cache"]
    with np.load(f) as src:
        use = src["valid"] & np.isin(src["group"], list(letters))
        d = {n: src[n][use] for n in src.files}
    c = np.unique(d["person"], return_inverse=True)[1]
    n = len(c)
    x = np.column_stack(
        [
            d["group"] == letters[0],
            np.ones(n),
            d["initial"],
            d["pleasant"],
            np.log1p(d["length"]),
            d["same"],
            np.log1p(d["lag"]),
        ]
    )
    x[:, 2:] = standard(x[:, 2:])
    return d, c, x


def logistic(x, y, pen=1.0):
    w = np.zeros(x.shape[1])
    for _ in range(15):
        p = expit(x @ w)
        step = np.linalg.solve(
            x.T @ ((p * (1 - p))[:, None] * x) + pen * np.eye(len(w)),
            x.T @ (y - p) - pen * w,
        )
        w += step
        if np.max(abs(step)) < 1e-7:
            break
    return w


def cv_room(x, r, y, f):
    # Same design, ridge penalty and likelihood used on the actual panels.
    parts = np.empty((len(x), 3))
    for k in np.unique(f):
        test = f == k
        for j, col in enumerate((x[:, :4], x, np.column_stack([x, r]))):
            a = col[~test]
            scale = np.maximum(a.std(0), 1e-6)
            scale[0] = 1.0
            v = col / scale
            h = v[test] @ logistic(v[~test], y[~test], 4.0)
            parts[test, j] = np.logaddexp(0, h) - y[test] * h
    return parts


def sample_room(g, n, kind, dose):
    # 100 four-person meetings. Three listeners per proposal.
    m = 100
    k = 12
    group = np.repeat(np.arange(m), 3 * k)
    idx = np.arange(len(group)) % 3
    volume = g.normal(size=(m, 4))[group, idx]
    pair = g.normal(size=(m, 3))[group, idx]
    x = np.column_stack(
        [
            np.ones(len(group)),
            volume,
            idx == 0,
            np.tile(np.repeat(np.arange(k) / k, 3), m),
            pair,
            g.normal(size=(len(group), 3)),
        ]
    )
    pressure = g.normal(size=(m, k, 1))
    friction = g.normal(size=(m, k, 3))
    room = np.stack(
        [np.broadcast_to(pressure, friction.shape), friction, pressure * friction],
        axis=3,
    )
    true = room.reshape(-1, 3)[:, 2].copy()
    y = g.random(len(x)) < expit(
        -0.8 + 0.35 * volume + 0.45 * pair + 0.2 * x[:, 3] + (dose or 0.5) * true
    )
    if kind == "shift":
        room = np.roll(room, int(g.integers(1, m)), axis=0)
    if kind == "speaker":
        # Derange all listener labels within their proposal, holding pair histories fixed.
        room = np.roll(room, int(g.integers(1, 3)), axis=2)
    losses = cv_room(x, room.reshape(-1, 3), y, group % 5)
    return float(np.mean(losses[:, 1] - losses[:, 2])) > 0.005


def sample_ballot(g, z, kind, dose):
    # Only length, markdown, finish and question type from the bound second draw.
    length, mark, fin, amb = z
    a = g.random(length.shape) < expit(-3 + 0.6 * length + mark * 0.6)
    h = (a[:, 0].astype(float) - a[:, 1]) * amb
    x = np.column_stack(
        [
            np.ones(len(a)),
            *[
                v[:, 0] - v[:, 1]
                for v in [
                    length,
                    np.maximum(length, 0) ** 2,
                    np.maximum(length - 1, 0) ** 2,
                    fin,
                    mark,
                ]
            ],
            amb,
        ]
    )
    b = np.array([0, 0.22, 0.13, -0.08, 0.9, 0.28, 0.0])
    y = g.random(len(x)) < expit(x @ b + dose * h)
    if kind == "swap":
        h = g.permutation(h)
    u = np.column_stack([h, x])
    beta = logistic(u, y)
    p = expit(u @ beta)
    se = (
        np.linalg.inv(u.T @ ((p * (1 - p))[:, None] * u) + np.eye(len(beta)))[0, 0]
        ** 0.5
    )
    return bool(beta[0] > 1.96 * se)


def partial(x, z, y, c, cut):
    # Cluster sandwich for calibration. Final intervals refit 2,000 times.
    b = x - z @ np.linalg.lstsq(z, x, rcond=None)[0]
    e = y - z @ np.linalg.lstsq(z, y, rcond=None)[0]
    est = (b @ e) / (b @ b)
    scores = np.bincount(c, b * (e - b * est))
    se = np.linalg.norm(scores) / (b @ b)
    return bool(est > max(cut, 1.96 * se))


def design(root, card):
    if card == 246:
        _, c, x = cadence(root)
        strata = c
        confounds = (
            standard(x[:, 2]) * 0.65
            + standard(x[:, 1]) * 0.25
            + standard(x[:, 3]) * 0.1
        )
        return (x, c, strata, confounds)
    if card == 247:
        a, c, x = repair(root)
        quart = np.searchsorted(
            np.quantile(a["length"], [0.25, 0.5, 0.75]), a["length"]
        )
        strata = (a["same"] * 2 + (a["pleasant"] >= 4)) * 4 + quart
        from r44_text import clean

        for q in (
            "> I fixed the problem\nneutral",
            "{{quote|sorry}}\nneutral",
            "<blockquote>reverted</blockquote>\nneutral",
        ):
            assert clean(q) == "neutral"
        return x, c, strata, 0.25 * x[:, 2] - 0.18 * x[:, 3] + 0.12 * x[:, 5]
    if card == 248:
        assert lane.pin(root / "forms.npz") == receipt(root, "TP248-bind")["cache"]
        a = np.load(root / "forms.npz")
        v = a["context"][20000:]
        f = a["fin"][20000:]
        ok = np.isfinite(f).all(1)
        amb = np.nan_to_num(a["learn"][20000:].reshape(len(v), -1)[:, 0], nan=0) > 0
        return standard(v[ok, :, 0]), standard(np.log1p(v[ok, :, 1])), f[ok], amb[ok]
    return None


def simulate(g, card, bound, kind, dose):
    if card == 250:
        return sample_room(g, 100, kind, dose)
    if card == 248:
        return sample_ballot(g, bound, kind, dose)
    x, c, strata, confounds = bound
    a = x[:, 0]
    if kind == "shuffle":
        ix = np.argsort(strata, kind="stable")
        a = a.copy()
        a[ix] = a[np.lexsort((g.random(len(a)), strata))]
    y = confounds + g.normal(size=len(a)) + dose * a
    if card == 246:
        if kind == "mirror":
            # Intrusions accelerate the partner, then some of that pace is copied.
            mirror = x[:, 2] + a * 0.75
            y += 0.65 * mirror
            controls = x[:, 1:].copy()
            controls[:, 1] = mirror
            y -= 0.65 * standard(x[:, 2])
        else:
            controls = x[:, 1:]
        return partial(a, controls, center(y, c), c, 0.02)
    y += g.normal(0, 0.3, c.max() + 1)[c]
    if kind == "activity":
        # Active authors are over-represented, faster, and more likely to receive repair.
        speed = -x[:, 6]
        a = (g.random(len(a)) < expit(0.7 * speed + 0.45 * x[:, 5])).astype(float)
        y += 0.4 * speed
    if kind == "quotation":
        from r44_text import clean

        y = g.normal(size=len(a))
        # Quote words that would depress an unprotected lexical score.
        probes = {v: clean("> " + v + "\nneutral") for v in ("fixed", "sorry")}
        y -= np.array([int("fixed" in probes["fixed" if r else "sorry"]) for r in a])
    return partial(a, x[:, 1:], y, c, 0)


def run(w, root, unit, check):
    card = int(unit[2:5])
    kinds, doses = {
        246: (["shuffle", "mirror"], [0.05, 0.12, 0.25]),
        247: (["shuffle", "quotation", "activity"], [0.05, 0.1, 0.2, 0.35]),
        248: (["spline", "swap"], [0.04, 0.08, 0.15]),
        250: (["shift", "speaker"], [0.15, 0.30, 0.50]),
    }[card]
    deep = unit.endswith("deep")
    if deep:
        assert receipt(root, unit.removesuffix("-deep"))["passNull"]
    n = 500 if deep else (50 if card == 246 else 100)
    bound = design(root, card)
    counts = {}
    first = {}
    single = None
    # Coupled dose draws isolate strength from random panel composition.
    for kind in kinds + ([] if deep else ["plant"]):
        for dose in doses if kind == "plant" else [0]:
            calls = []
            for i in range(20 if dose else n):
                if i % 20 == 0:
                    check()
                tic = time.monotonic()
                calls.append(
                    simulate(
                        np.random.default_rng(seed(f"{unit}:{kind}:{i}")),
                        card,
                        bound,
                        kind,
                        dose,
                    )
                )
                if single is None:
                    single = time.monotonic() - tic
            key = str(dose) if dose else kind
            counts[key] = int(sum(calls))
            first[key] = int(sum(calls[:100]))

    got = list(counts.values())[len(kinds) :]
    return {
        "nullN": n,
        "calls": counts,
        "first100": first if deep else {},
        "singleSeconds": single,
        "passNull": max(counts[k] for k in kinds) <= n // 10,
        "passDose": got == sorted(got) and got[-1] >= 16 if got else None,
        "sMin": next((d for d, v in zip(doses, got) if v >= 16), None),
    }
