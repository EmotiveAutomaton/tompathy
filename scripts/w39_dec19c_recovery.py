"""Finite-horizon edit decisions. Known dynamics, no empirical transitions or text."""

import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from scipy.special import expit, xlogy
from w39_dec19c import RECOVERY, Park, artifact, digest

LOG2 = np.log(2.0)
BATCH = 128


def world(h, price):
    # loss per mismatch is one on the final step and .20 before it.
    costs = np.full(h, 0.2)
    costs[-1] = 1.0
    keep = np.c_[np.zeros(h), -costs]
    flip = keep[:, ::-1] - price
    return keep, flip


def entropy(p):
    return -xlogy(p, p) - xlogy(1 - p, 1 - p)


def backward(reward, switch, tau, policy=None):
    """Soft optimum or exact current-policy values and unpenalized action differences."""
    keep, flip = reward
    diff = np.empty_like(keep)
    values = np.zeros(2)
    cost = None if policy is None else tau * (LOG2 - entropy(policy))
    for t in reversed(range(len(keep))):
        future = (1 - switch) * values + switch * values[::-1]
        a = keep[t] + future
        b = flip[t] + future[::-1]
        diff[t] = b - a
        if policy is None:
            values = tau * (np.logaddexp(a / tau, b / tau) - LOG2)
        else:
            values = a + policy[t] * diff[t] - cost[t]
    return float(values.mean()), diff


def measure(reward, switch, tau, p):
    keep, flip = reward
    weight = np.full(2, 0.5)
    raw = kl = 0.0
    info = LOG2 - entropy(p)
    for t, q in enumerate(p):
        raw += weight @ (keep[t] + q * (flip[t] - keep[t]))
        kl += weight @ info[t]
        after = weight * (1 - q) + (weight * q)[::-1]
        weight = (1 - switch) * after + switch * after[::-1]
    return np.array([raw - tau * kl, raw, kl, LOG2 - kl / len(p)])


def exact(reward, switch, tau):
    value, diff = backward(reward, switch, tau)
    p = expit(diff / tau)
    stats = measure(reward, switch, tau, p)
    assert abs(value - stats[0]) < 1e-9
    return p, stats


def matched(reward, switch, kl):
    # Larger KL penalties monotonically reduce the optimum's realized KL.
    lo, hi = 0.00001, 10000.0
    for _ in range(50):
        tau = np.sqrt(lo * hi)
        _, stats = exact(reward, switch, tau)
        if abs(stats[2] - kl) < 1e-9:
            break
        if stats[2] > kl:
            lo = tau
        else:
            hi = tau
    assert abs(stats[2] - kl) < 1e-7
    return stats


def paths(rng, p, switch, size):
    # Count visits by decision time, observed state and chosen action.
    tape = rng.random((2 * len(p), size))
    s = (tape[0] < 0.5).astype(np.intp)
    counts = np.empty((*p.shape, 2))
    for t, q in enumerate(p):
        a = tape[2 * t + 1] < q[s]
        counts[t] = np.bincount(2 * s + a, minlength=4).reshape(2, 2)
        if t + 1 < len(p):
            s = s ^ a ^ (tape[2 * t + 2] < switch)
    return counts / size


def train(reward, switch, tau, seed, rate, clip, check, limit=2000):
    rng = np.random.default_rng(seed)
    logits = np.zeros_like(reward[0])
    m = v = 0.0
    best = measure(reward, switch, tau, expit(logits))[0]
    best_logits = logits.copy()
    stale = 0
    for step in range(1, limit + 1):
        old = expit(logits)
        counts = paths(rng, old, switch, BATCH)
        _, diff = backward(reward, switch, tau, old)
        reg = diff - tau * logits
        adv = np.stack([-old * reg, (1 - old) * reg], axis=-1)
        behavior = np.stack([1 - old, old], axis=-1)
        for epoch in range(4):
            current = expit(logits)
            ratio = np.stack([1 - current, current], axis=-1) / behavior
            mask = np.where(adv >= 0, ratio <= 1 + clip, ratio >= 1 - clip)
            weighted = adv * ratio * mask * counts
            grad = (1 - current) * weighted[:, :, 1] - current * weighted[:, :, 0]
            tick = 4 * (step - 1) + epoch + 1
            m = 0.9 * m + 0.1 * grad
            v = 0.999 * v + 0.001 * grad**2
            logits += (
                rate * (m / (1 - 0.9**tick)) / (np.sqrt(v / (1 - 0.999**tick)) + 1e-8)
            )
        if step % 100 == 0 or step == limit:
            check()
            score = measure(reward, switch, tau, expit(logits))[0]
            assert np.isfinite(score)
            stale = stale + 1 if score - best < 0.001 else 0
            if score > best:
                best = score
                best_logits = logits.copy()
            if stale >= 5:
                break
    return float(best), expit(best_logits), step, rate, clip


def search(h, price, switch, tau, seed, check):
    reward = world(h, price)
    _, oracle = exact(reward, switch, tau)
    immediate = measure(reward, switch, tau, expit((reward[1] - reward[0]) / tau))
    ref = measure(reward, switch, tau, np.full_like(reward[0], 0.5))
    candidates = [
        train(reward, switch, tau, seed, rate, clip, check)
        for rate in (0.0001, 0.001)
        for clip in (0.1, 0.2)
    ]
    value, policy, steps, rate, clip = max(candidates, key=lambda a: a[0])
    learned = measure(reward, switch, tau, policy)
    equal = matched(reward, switch, learned[2])
    assert abs(learned[0] - value) < 1e-10
    assert value <= oracle[0] + 1e-10 and learned[1] <= equal[1] + 1e-7
    roll = paths(np.random.default_rng(seed + 10000000), policy, switch, 4096)
    realized = np.sum(roll * np.stack(reward, axis=-1))
    return {
        "metrics": [
            ref[0] / h,
            immediate[0] / h,
            oracle[0] / h,
            learned[0] / h,
            (oracle[0] - value) / h,
            learned[1] / h,
            equal[1] / h,
            learned[2],
            equal[2],
            learned[3],
            realized / h,
            abs(equal[2] - learned[2]),
            (oracle[0] - immediate[0]) / h,
            oracle[2],
            oracle[3],
        ],
        "winner": [steps, rate, clip],
        "settings": [[r[0], *r[2:]] for r in candidates],
    }


def fixture():
    # One-step closed form, equal-future limit, and independent forward evaluation.
    for h in (1, 2, 4, 8):
        reward = world(h, 0.35)
        p, stats = exact(reward, 0.5, 0.1)
        np.testing.assert_allclose(p, expit((reward[1] - reward[0]) / 0.1), atol=1e-12)
        if h == 1:
            np.testing.assert_allclose(p[0], expit(np.array([-13.5, 6.5])))
        other = np.random.default_rng(h).uniform(0.03, 0.97, (h, 2))
        trial = measure(reward, 0.08, 0.3, other)
        assert abs(backward(reward, 0.08, 0.3, other)[0] - trial[0]) < 1e-12
        assert trial[0] <= exact(reward, 0.08, 0.3)[1][0] + 1e-12
        assert abs(matched(reward, 0.5, stats[2])[1] - stats[1]) < 1e-7
    assert np.max(abs(exact(reward, 0.08, 0.1)[0] - p)) > 0.1
    traj = paths(np.random.default_rng(98), np.ones((4, 2)), 0.0, 2000)
    np.testing.assert_allclose(traj[:, :, 1].sum(1), 1.0)
    np.testing.assert_allclose(traj[0], traj[1, ::-1])
    value, _, _, _, _ = train(reward, 0.08, 0.1, 99, 0.001, 0.2, lambda: None, 24)
    assert value > measure(reward, 0.08, 0.1, np.full((8, 2), 0.5))[0]
    return True


def run(w, name, dest, check):
    import resource

    assert fixture()
    price, first = RECOVERY[name]
    tic = time.monotonic()
    code = lane.pin(Path(__file__))

    def shard(path, h, switch, tau, seed):
        check()
        key = digest([name, code, h, price, switch, tau, seed])
        rec = artifact(path, key, lambda: search(h, price, switch, tau, seed, check))
        saved = lane.read(path)
        assert saved["key"] == key and digest(rec) == saved["pin"]
        return rec

    pilots = []
    for i in range(3):
        target = dest / f"pilot-{i}.json"
        start = time.monotonic()
        shard(target, 8, 0.08, 0.01, 700000 + first * 10 + i)
        pilots.append(time.monotonic() - start)
    rows = []
    done = 0
    worst = 0
    error = 0
    # At horizon one a future instruction change cannot affect the return.
    for h in (1, 2, 4, 8):
        for switch in (0.08, 0.35) if h > 1 else (0.08,):
            for tau in (0.01, 0.03, 0.1, 0.3, 1.0):
                scores = []
                for index in range(first, first + 8):
                    if time.monotonic() - tic + 1.25 * max(pilots) >= 0.85 * 14400:
                        raise Park("Save bank for release margin")
                    seed = 19228000 + 100 * len(rows) + index
                    path = dest / f"cell-{len(rows)}-{index}.json"
                    scores.append(shard(path, h, switch, tau, seed)["metrics"])
                    done += 1
                    lane.write(
                        dest / "progress.json",
                        {
                            "saved": done,
                            "total": 280,
                            "pilots": pilots,
                            "steps": h,
                            "peakKiB": resource.getrusage(
                                resource.RUSAGE_SELF
                            ).ru_maxrss,
                            "at": lane.now(),
                        },
                    )
                a = np.array(scores)
                worst = max(worst, float(a[:, 4].max()))
                error = max(error, float(a[:, 11].max()))
                rows.append(
                    [
                        h,
                        switch if h > 1 else None,
                        tau,
                        *a.mean(0).tolist(),
                        float(a[:, 4].max()),
                        float(a[:, 4].std(ddof=1)),
                    ]
                )
    assert done == 280
    return {
        "rows": rows,
        "columns": [
            "steps",
            "change",
            "penalty",
            "reference",
            "immediate",
            "exact",
            "PPO",
            "gap",
            "raw PPO",
            "raw matched",
            "KL",
            "matched KL",
            "entropy",
            "rollout raw",
            "absolute KL difference",
            "planning gain",
            "oracle KL",
            "oracle entropy",
            "maximum gap",
            "gap SD",
        ],
        "firstSeed": first,
        "price": price,
        "pilots": pilots,
        "maxGap": worst,
        "maxMatchError": error,
        "parityWithheld": worst > 0.001,
        "peakKiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "retainedBytes": sum(p.stat().st_size for p in dest.glob("*.json")),
        "modelsLoaded": 0,
        "deviceSeconds": 0,
    }
