"""TP275. Independence of repeat reliability from alignment with the modal answer."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r47_lock import seed
from scipy.special import expit


def normalized(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.0e-10)


def profiles(x, y):
    if x.shape[0] != y.shape[1] or y.shape[2] != 2 or not np.isfinite(y).all():
        raise ValueError("expected two choices per contrast")
    vote = np.sign(y)
    mean = vote.mean(2)
    # Ridge residual identity removes both repeats together.
    inv = np.linalg.solve(x.T @ x + 6 * np.eye(x.shape[1]), x.T)
    weights = mean @ inv.T
    pred = weights @ x.T
    leverage = np.sum(inv.T * x, axis=1)
    out = (pred - mean * leverage) / (1 - leverage)
    accuracy = (0.5 + 0.5 * np.sign(out) * mean).mean(1)
    consistent = (vote[:, :, 0] == vote[:, :, 1]).mean(1)
    return normalized(weights), (consistent >= 0.6) & (accuracy > 0.55)


def partition(x, minimum):
    if len(x) < minimum:
        raise ValueError("no supported mode")
    n, p = x.shape
    best = None
    # Multiple starts evaluated simultaneously without parallel workers.
    for k in range(1, min(8, n // minimum) + 1):
        first = np.linspace(0, n - 1, 8).round().astype(int)
        centres = x[first, None, :]
        for _ in range(k - 1):
            idx = (x @ centres.transpose(0, 2, 1)).max(2).argmin(1)
            centres = np.concatenate((centres, x[idx, None, :]), axis=1)
        prev = None
        for _ in range(40):
            memberships = (x @ centres.transpose(0, 2, 1)).argmax(2)
            if prev is not None and np.array_equal(prev, memberships):
                break
            prev = memberships
            onehot = np.eye(k)[memberships]
            centres = normalized(onehot.transpose(0, 2, 1) @ x)
        for directions, idx in zip(centres, memberships, strict=True):
            count = np.bincount(idx, minlength=k)
            if min(count) < minimum:
                continue
            rss = ((x - directions[idx]) ** 2).sum()
            bic = (
                n * p * np.log(max(rss / (n * p), 1.0e-8))
                - 2 * np.sum(count * np.log(count / n))
                + k * p * np.log(n)
            )
            if best is None or bic < best[0]:
                best = (bic, directions.copy(), idx.copy())
    return best[1:]


def fit(x, y):
    v, ok = profiles(x, y)
    pooled = normalized(v.mean(0))
    minimum = max(3, int(np.ceil(0.02 * len(v))))
    code = np.full(len(v), -1)
    pred = np.tile(pooled, (len(v), 1))
    if ok.sum() < minimum:
        return pooled[None, :], code, pred, pooled, normalized(v + 4 * pooled)
    dirs, index = partition(v[ok], minimum)
    code[ok] = index
    pred[ok] = dirs[index]
    return dirs, code, pred, pooled, normalized(v + 4 * pooled)


def risk(x, y, test, answer, w):
    train = w @ x.T
    signed = np.sign(y).mean(2)
    t = 1.0
    for _ in range(18):
        p = expit(t * train)
        slope = (train * (p - (signed + 1) / 2)).sum()
        curv = (train**2 * p * (1 - p)).sum()
        t = np.clip(t - slope / max(curv, 1.0e-9), 0.0, 12.0)
    return np.logaddexp(0, -answer * (w @ test.T) * t).mean(0)


def select(directions):
    opts = np.array([[1.0, -1.0], [-1.0, 1.0], [0.35, 0.35]])
    return int((opts @ directions[:, :2].T).min(1).argmax())


def simulate(i, world):
    rng = np.random.default_rng(seed(f"TP275-cal:{world}:{i}"))
    x = rng.normal(size=(96, 5))
    n = 114
    noise = {"scalar": 0, "ten": 11, "fifteen": 17, "minority": 11}[world]
    true = np.zeros((n, 5))
    true[:, 0] = rng.lognormal(0.5, 0.5, n) if world == "scalar" else 3.0
    if noise:
        true[-noise:] = 0
    if world == "minority":
        true[-11:, 0] = 0.2
        true[:9, 0] = 0
        true[:9, 1] = 3.0
    # Randomize row order so seeded initial centres cannot encode latent labels.
    order = rng.permutation(n)
    truth = true[order]
    prob = expit(truth @ x.T)
    y = np.where(rng.random((n, len(x), 2)) < prob[:, :, None], 1.0, -1.0)
    dirs, cluster, personal, pool, eb = fit(x, y)
    summary = {"modes": len(dirs), "retained": int(sum(cluster >= 0))}
    if world == "scalar":
        test = rng.normal(size=(128, 5))
        a = np.where(rng.random((n, len(test))) < expit(truth @ test.T), 1.0, -1.0)
        diff = risk(x, y, test, a, np.tile(pool, (n, 1))) - risk(
            x, y, test, a, personal
        )
        summary.update(
            win=bool(diff.mean() > 1.96 * diff.std(ddof=1) / np.sqrt(len(diff))),
            gain=float(diff.mean()),
        )
    elif world == "minority":
        coherent = False
        for j, d in enumerate(dirs):
            size = int(sum(cluster == j))
            included = int(sum((cluster == j) & (order < 9)))
            coherent |= bool(d[1] >= 0.8 and included >= 5 and 2 * included > size)
        summary.update(
            recovered=coherent, compromise=select(dirs) == 2, breach=select(eb) != 2
        )
    else:
        bad = order >= n - noise
        loud = y * np.where(bad, 10, 1)[:, None, None]
        louder, amplified, _, _, _ = fit(x, loud)
        summary.update(
            hijack=select(dirs) != 0,
            loudHijack=select(louder) != 0,
            changed=select(louder) != select(dirs),
            retainedNoise=int(sum((cluster >= 0) & bad)),
            changedMembers=int(np.sum(cluster != amplified)),
            modeDelta=float(np.max(np.abs(dirs - louder)))
            if dirs.shape == louder.shape
            else 2.0,
        )
    return summary


def run(root, check, audit=None):
    parent = root / "results/TP275-bind.json"
    binding = lane.read(parent)["result"]
    if not binding["matches"] and not (audit and audit["matches"]):
        return {"held": "one or more source counts differ", "source": lane.pin(parent)}
    return simulation_bank(root, check)


def simulation_bank(root, check):
    """Constructed controls only. No human forecasts and no census override."""
    parent = root / "results/TP275-bind.json"
    folder = root / "rater-controls"
    folder.mkdir(exist_ok=True)
    out = {}
    for world in ("scalar", "ten", "fifteen", "minority"):
        cases = []
        bank = hashlib.sha256()
        for i in range(200):
            check()
            f = folder / f"{world}-{i:03}.json"
            if not f.exists():
                lane.write(
                    f,
                    {
                        "world": world,
                        "i": i,
                        "code": lane.pin(Path(__file__)),
                        "row": simulate(i, world),
                    },
                )
            z = lane.read(f)
            assert (
                z["world"] == world
                and z["i"] == i
                and z["code"] == lane.pin(Path(__file__))
            )
            cases.append(z["row"])
            bank.update(lane.pin(f).encode())
            if i % 10 == 0:
                lane.write(
                    Path(__file__).resolve().parent / "progress.json",
                    {"unit": "TP275-cal", "world": world, "count": i + 1},
                )
        out[world] = {
            "pin": bank.hexdigest(),
            **{k: sum(z[k] for z in cases) for k in cases[0]},
        }
    a = out["minority"]
    passed = (
        out["scalar"]["win"] <= 10
        and a["recovered"] >= 185
        and a["compromise"] >= 180
        and a["breach"] > 120
        and all(
            max(out[k]["hijack"], out[k]["loudHijack"]) <= 6 and out[k]["changed"] < 4
            for k in ("ten", "fifteen")
        )
    )
    return {
        "worlds": out,
        "perWorld": 200,
        "passed": passed,
        "source": lane.pin(parent),
        "languageGeneration": False,
    }
