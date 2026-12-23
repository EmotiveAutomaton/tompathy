"""W calibration uses the observed speaker nesting and a compact isometric text design."""

import re
import time

import numpy as np
import word_table_lane as lane
from r44_lock import seed


def index(root):
    p = root / "speech-index.json"
    assert lane.pin(p) == lane.read(root / "results/TP245-bind.json")["result"]["cache"]
    return lane.read(p)


def ridge(x, y, f, split):
    # Evaluate the whole ridge path with a single SVD per training matrix.
    values = np.array([1.0, 12.0, 80.0, 500.0, 4000.0])

    def path(use):
        mu = x[use].mean(0)
        a = x - mu
        u, s, vt = np.linalg.svd(a[use], full_matrices=False)
        c = y[use].mean()
        return (a @ vt.T) @ (
            (u.T @ (y[use] - c) * s)[:, None] / (s[:, None] ** 2 + values[None, :])
        ) + c

    tr = f != split
    valid = f == (split + 1) % 5
    k = int(((path(tr & ~valid)[valid] - y[valid, None]) ** 2).mean(0).argmin())
    return path(tr)[~tr, k]


def draw(g, who, fold, world, dose):
    n = len(fold)
    # Identical Gram to a 384-coordinate orthonormal expansion of 12 text factors.
    x = g.normal(size=(n, 12))
    base = np.where(g.random(who.max() + 1) < 0.5, 110.0, 210.0)[who]
    a = g.normal(size=(n, 16))
    a[:, 0] += 12 * np.log2(base / 110.0)
    a[:, 4] += g.normal(size=who.max() + 1)[who]
    for k in range(16):
        a[:, k] -= (np.bincount(who, a[:, k]) / np.bincount(who))[who]
    voice = (base - base.mean()) / base.std()
    lex = x[:, 0] * 0.7 + x[:, 1] * 0.4
    residual = a[:, 8] - 0.5 * a[:, 0] - 0.5 * a[:, 4]
    product = (x[:, 2] > 0) * residual
    latent = residual + product
    y = lex + g.normal(size=n) + dose * latent / latent.std()
    if world == "timbre":
        y = 0.4 * voice + np.sqrt(0.84) * (y - y.mean()) / y.std()
    err = np.empty((n, 4))
    for i in range(5):
        train = fold != i

        def proj(use):
            z = np.column_stack((np.ones(n), x))
            aa = np.column_stack((a, product))
            return aa - z @ np.linalg.lstsq(z[use], aa[use], rcond=None)[0]

        r = proj(train)
        assert np.abs(x[train].T @ r[train]).max() < 1e-6
        for k, z in enumerate([x[:, :3], x, a, np.column_stack((x, r))]):
            pred = ridge(z, y, fold, i)
            err[~train, k] = 0.5 * (y[~train] - pred) ** 2
    return float(np.mean(err[:, 1] - err[:, 3]))


def cal(root, unit, check):
    items = [r for r in index(root) if r["first"]]
    people = [re.sub(r"_S\d+_I\d+_", "_", r["key"]) for r in items]
    who = np.unique(people, return_inverse=True)[1]
    fold = np.array([x["fold"] for x in items])
    assert len(np.unique(who)) == 132 and len(items) == 483
    assert all(len(set(fold[who == i])) == 1 for i in np.unique(who))
    size = 500 if unit.endswith("deep") else 50
    calls = {}
    gains = {}
    first = {}
    timing = None
    for label, n, delta in [("lexical", size, 0), ("timbre", size, 0)] + (
        [] if size == 500 else [(str(x), 20, x) for x in [0.1, 0.25, 0.45]]
    ):
        values = []
        for i in range(n):
            if i % 10 == 0:
                check()
            t = time.monotonic()
            values.append(
                draw(
                    np.random.default_rng(seed(f"{unit}:{label}:{i}")),
                    who,
                    fold,
                    label,
                    delta,
                )
            )
            if timing is None:
                timing = time.monotonic() - t
        calls[label] = int(np.sum(np.array(values) > 0.005))
        gains[label] = float(np.mean(values))
        first[label] = int(np.sum(np.array(values[:100]) > 0.005))
    got = [calls[k] for k in list(calls)[2:]]
    return {
        "nullN": size,
        "calls": calls,
        "first100": first if size == 500 else {},
        "meanGain": gains,
        "sMin": next((float(x) for x in list(calls)[2:] if calls[x] >= 16), None),
        "singleSeconds": timing,
        "passNull": max(calls["lexical"], calls["timbre"]) <= size // 10,
        "passDose": got == sorted(got) and got[-1] >= 16 if got else None,
    }


def run(w, root, unit, check):
    if unit in ("TP245-cal", "TP245-cal-deep"):
        return cal(root, unit, check)
    if unit in ("TP245-framing", "TP245-polite", "TP245-3p", "TP245-parity"):
        receipt = lane.read(root / "results/TP245-bind.json")["result"]
        assert receipt["eligible"] is False
        return {
            "eligible": False,
            "tail": 1.0,
            "status": "could not say",
            "reason": receipt["reason"],
        }
    from r44_reserve import run as more

    return more(w, root, unit, check)
