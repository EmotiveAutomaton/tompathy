"""TP292. Frozen chart comparison on every available outer quarter."""

import numpy as np
import word_table_lane as lane
from cones.support import rivals, scores
from r46_features import batchwrite
from r50_lock import seed
from scipy.special import ive, logsumexp, softmax

SEARCH = "41a36c251ef897c859f61371cc7cc533961cf2e8bce58345749b5cf2a24757ab"
SETTINGS = ("selected", "fixed10", "fixed13")
STUDIO = ("C3b", "C3", "crema", "speech", "care")
B = 2000


def sufficient(p):
    """One row per world, additive over quarters within a frozen chart."""
    worlds, n, k = p.shape
    mass = np.sum(p.max(-1) / np.linalg.norm(p, axis=-1), axis=1)
    i, j = np.triu_indices(k, 1)
    joint = (p.transpose(0, 2, 1) @ p)[:, i, j]
    active = p > 0.15
    return np.column_stack(
        [np.full(worlds, n), mass, (active.sum(-1) >= 3).sum(1), active.sum(1), joint]
    )


def statistics(totals, k):
    """Recompute nonlinear summaries after a cluster draw, including ties."""
    n = totals[..., :1]
    if np.any(n <= 0):
        raise ValueError("empty chart")
    stats = totals[..., 1:] / n
    rate = stats[..., 2 : 2 + k]
    joint = stats[..., 2 + k :]
    m = joint.shape[-1]
    lower = m // 2
    top = m - int(np.ceil(0.2 * m))
    p = np.partition(joint, (lower - 1, top), axis=-1)
    ratio = np.log2((1e-4 + p[..., top:].mean(-1)) / (1e-4 + p[..., :lower].mean(-1)))
    a, b, c = (
        np.ones_like(rate[..., 0]),
        np.zeros_like(rate[..., 0]),
        np.zeros_like(rate[..., 0]),
    )
    for i in range(k):
        r = rate[..., i]
        a, b, c = a * (1 - r), b * (1 - r) + a * r, c * (1 - r) + b * r
    return np.stack([stats[..., 0], ratio, 1 - (a + b + c) - stats[..., 1]], axis=-1)


def difference(worlds):
    assert worlds.shape[-2:] == (79, 3)
    return worlds[..., 0, None, :] - np.stack(
        [worlds[..., 1:40, :].max(-2), worlds[..., 40:, :].max(-2)], axis=-2
    )


def likelihood(x, rays):
    # Common sphere, identical concentration and equal prior weight within each type.
    k = len(rays)
    a, b = np.triu_indices(k, 1)
    lengths = np.maximum(np.linalg.norm(rays[a] + rays[b], axis=1), 1e-9)
    y = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
    s = y @ rays.T
    single = logsumexp(24 * s, axis=1) + np.log(0.7 / k)
    chord = logsumexp(24 * (s[:, a] + s[:, b]) / lengths, axis=1) + np.log(0.3 / len(a))
    v = x.shape[1] * 0.5 - 1
    norm = v * np.log(24) - (v + 1) * np.log(2 * np.pi) - np.log(ive(v, 24)) - 24
    return np.logaddexp(single, chord) + norm


def parity():
    rng = np.random.default_rng(8471)
    for k in (10, 13, 18):
        p = softmax(rng.normal(size=(79, 48, k)), axis=-1)
        pieces = np.stack([sufficient(x) for x in np.split(p, 3, axis=1)])
        observed = statistics(2 * pieces[0] + pieces[1], k)
        target = scores(np.concatenate([p[:, :16], p[:, :32]], axis=1))
        assert np.max(np.abs(observed - target)) < 1e-12
        a = difference(observed)
        assert a.shape == (2, 3) and np.allclose(
            a[1], target[0] - target[40:].max(0), rtol=0, atol=1e-12
        )
        q = rng.normal(size=(k, 20))
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        v = rng.normal(size=(10, 20))
        assert np.allclose(likelihood(v, q), likelihood(v, q[::-1]), atol=1e-12, rtol=0)


def stats_bank(train, x, group, rays, key, check):
    h, mu, factors = rivals(softmax(train @ rays.T, axis=-1))
    rng = np.random.default_rng(seed(key))
    k = len(rays)
    keys = np.unique(group)
    bank = np.zeros((len(keys), 79, 3 + k + k * (k - 1) // 2))
    logp = np.zeros(len(x))
    for i, g in enumerate(keys):
        check()
        ix = np.flatnonzero(group == g)
        for first in range(0, len(ix), 2048):
            j = ix[first : first + 2048]
            logp[j] = likelihood(x[j], rays)
            p = softmax(x[j] @ rays.T, axis=-1)
            bank[i, 0] += sufficient(p[None])[0]
            for t, factor in enumerate(factors):
                z = rng.standard_normal((39, len(j), k - 1)) @ factor
                bank[i, 1 + t * 39 : 40 + t * 39] += sufficient(
                    softmax((z + mu) @ h, axis=-1)
                )
            if first % 8192 == 0:
                check()
    assert np.isfinite(bank).all() and np.isfinite(logp).all()
    assert np.all(bank[:, :, 0].sum(axis=0) == len(x))
    return bank, logp


def chart(f, entry, check):
    assert lane.pin(f) == entry["artifact"]
    with np.load(f, allow_pickle=False) as z:
        x = (z["held"].astype(float) - z["mu"]) / z["scale"]
        train = (z["train"] - z["mu"]) / z["scale"]
        addr = z["addresses"]
        assert len(x) == entry["available"] and np.isfinite(x).all()
        data = {"addresses": addr}
        for name in SETTINGS:
            key = f"TP292:outer:{entry['index']}:{name}"
            rays = z[name]
            assert np.allclose(np.linalg.norm(rays, axis=1), 1.0, rtol=1e-7)
            bank, ll = stats_bank(train, x, addr[:, 2], rays, key, check)
            direct = scores(softmax(x @ rays.T, axis=-1)[None])[0]
            assert np.allclose(
                statistics(bank[:, 0].sum(0), len(rays)), direct, rtol=0, atol=1e-10
            )
            data[name] = bank
            data[name + "LL"] = ll
            data[name + "K"] = len(rays)
    return data


def reduce_chart(data, entry, check):
    # All records for an actor in one outer fold. Identical draws for both script halves.
    g, inv = np.unique(data["addresses"][:, 2], return_inverse=True)
    rng = np.random.default_rng(
        seed("TP292:bootstrap:" + entry["panel"] + ":" + str(entry["fold"]))
    )
    w = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), size=B)
    w = np.vstack([np.ones((1, len(g))), w])
    n = w @ np.bincount(inv)
    ll = []
    gaps = []
    for name in SETTINGS:
        values = data[name]
        k = int(data[name + "K"])
        sums = []
        for i in range(0, len(w), 32):
            if i % 256 == 0:
                check()
            chunk = w[i : i + 32]
            aggregate = (chunk @ values.reshape(len(g), -1)).reshape(len(chunk), 79, -1)
            sums.append(difference(statistics(aggregate, k)))
        gaps.append(np.concatenate(sums) * n[:, None, None])
        ll.append(w @ np.bincount(inv, weights=data[name + "LL"]))
    return n, np.stack(gaps, axis=1), np.column_stack(ll), g


def summary(values):
    observed = values[0]
    p = (1 + np.sum((values[1:] - observed) >= observed, axis=0)) / (B + 1)
    return {
        "mean": observed.tolist(),
        "ci": np.quantile(values[1:], [0.025, 0.975], axis=0).tolist(),
        "p": p.tolist(),
    }


def summarize(charts):
    n, gap, ll = (np.sum(v, axis=0) for v in zip(*charts, strict=True))
    g = gap / n[:, None, None, None]
    s = ll / n[:, None]
    return {
        "ticks": int(n[0]),
        "support": summary(g),
        "likelihood": summary(s),
        "thirteenMinusTen": summary(s[:, 2] - s[:, 1]),
        "selectedMinusTen": summary(s[:, 0] - s[:, 1]),
    }


def run(root, out, check):
    check()
    parity()
    v = lane.read(root / "jan01a-w10-verified.json")
    assert (
        v["ok"]
        and v["nativeExited"]
        and v["plan"]["registration"] == lane.pin(root / "STAGE1")
    )
    path = root / "jan01a-w10"
    assert v["released"]["native"] == lane.read(path / "owner.json")["native"]
    row, pin = v["results"]["TP292-search"]
    assert pin == SEARCH == lane.pin(path / "components/TP292-search.json")
    assert (
        row["plan"] == lane.pin(path / "plan.json")
        and len(row["result"]["artifacts"]) == 55
    )
    assert lane.read(root / "jan01a-w10-audit.json")["receipt"] == pin
    folder = out / "charts"
    folder.mkdir()
    sets = {}
    same = {}
    coverage = {}
    counts = 0
    pins = []
    for j, entry in enumerate(row["result"]["artifacts"]):
        check()
        assert j == entry["index"] and entry["both"]
        panel = entry["panel"]
        first = path / f"fits/{j:02}.npz"
        step = folder / first.name
        data = chart(first, entry, check)
        n, gap, ll, groups = reduce_chart(data, entry, check)
        fold = entry["fold"]
        assert same.setdefault((panel, fold), groups.tolist()) == groups.tolist()
        for g in groups:
            assert coverage.setdefault((panel, int(g)), fold) == fold
        batchwrite(
            step, **data, source=entry["artifact"], summary=gap, logp=ll, total=n
        )
        with np.load(step, allow_pickle=False) as saved:
            assert saved["source"].item() == entry["artifact"] and np.array_equal(
                saved["total"], n
            )
            assert all(np.array_equal(saved[k], a) for k, a in data.items())
        pins.append(lane.pin(step))
        sets.setdefault(panel, []).append((n, gap, ll))
        counts += int(n[0])
        lane.write(
            out / "progress.json",
            {
                "done": j + 1,
                "total": 55,
                "ticks": counts,
                "panel": panel,
                "expected": 2361086,
            },
        )
    assert counts == 2361086
    result = {name: summarize(vals) for name, vals in sets.items()}
    result["studio"] = summarize([z for panel in STUDIO for z in sets[panel]])
    primary = [result[name]["support"] for name in ("studio", "seamless")]
    p = max(float(np.max(a["p"][0])) for a in primary)
    lower = min(float(np.min(a["ci"][0][0])) for a in primary)
    return {
        "panels": result,
        "maxP": p,
        "minLower": lower,
        "pins": pins,
        "arms": SETTINGS,
        "inputs": SEARCH,
        "bootstrap": B,
        "clock": counts,
        "holmReleased": False,
    }
