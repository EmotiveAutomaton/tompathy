"""Threshold-stripped directional profiles. Synthetic controls before empirical scoring."""
import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r47_consistency import normalized
from r48_lock import seed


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
                + 1.12 * k * p * np.log(n)
            )
            if best is None or bic < best[0]:
                best = (bic, directions.copy(), idx.copy())
    return best[1:]


def select(x, count):
    """Greedy expected logdet information, no test labels or response lookup."""
    cov = np.eye(x.shape[1])
    selected = []
    for _ in range(count):
        score = np.sum((x @ cov) * x, axis=1)
        score[selected] = -1
        j = int(np.argmax(score))
        v = cov @ x[j]
        cov -= np.outer(v, v) / (1 + score[j])
        selected.append(j)
    return np.asarray(selected)


def profile(x, y):
    """Estimate alarm, extreme and middle propensities excluding each held group."""
    y = np.clip(y, -2, 2)
    sign = np.sign(y)
    middle = (y == 0).mean(1)
    extreme = (np.abs(y) == 2).mean(1)
    alarm = sign.sum(1) / (1 + (y != 0).sum(1))
    adjusted = (sign - alarm[:,None]) * (y != 0)
    adjusted /= np.sqrt(1 + extreme[:,None]) * (1 + middle[:,None])
    ridge = np.linalg.solve(x.T @ x + 1.5 * np.eye(x.shape[1]), x.T)
    return normalized(adjusted @ ridge.T), np.column_stack([alarm, extreme, middle])


def discover(x, y):
    # Retain only the ordered scale categories, irrespective of repeat volume.
    y = np.sign(y) * (1 + (np.abs(y) >= 2).astype(float))
    w, habits = profile(x, y)
    pred = np.zeros_like(y, dtype=float)
    for i in range(len(x)):
        keep = np.arange(len(x)) != i
        slopes, _ = profile(x[keep], y[:, keep])
        pred[:,i] = slopes @ x[i]
    seen = (y != 0).sum(1)
    consistent = ((pred*y > 0).sum(1) >= np.maximum(5,.75*seen)) & (seen >= 6)
    labels = np.full(len(y), -1)
    minimum = max(4, int(np.ceil(.02*len(y))))
    if consistent.sum() < minimum:
        return np.empty((0, x.shape[1])), labels
    dirs, idx = partition(w[consistent], minimum)
    labels[consistent] = idx
    return dirs, labels


def simulate(i):
    rng = np.random.default_rng(seed(f"TP284-cal:{i}"))
    # A common menu pool with a tail of high-contrast forks. Positions are random.
    x = rng.normal(0, .38, (96, 5))
    x[:16] = rng.choice([-1.,1.], (16,5)) + rng.normal(0,.12,(16,5))
    rng.shuffle(x)
    active = select(x,8)
    passive = rng.permutation(len(x))[:8]
    n = 200
    idx = rng.permutation(n)
    click = idx >= 170
    minority = idx < 10
    bias = rng.normal(0,.47,(n,1))
    middle = rng.uniform(.08,.7,(n,1))
    extreme = rng.uniform(.8,3.8,(n,1))
    nuisance = bias + rng.logistic(size=(n,len(x)))
    random = rng.integers(-2,3,size=(30,len(x)))

    def ratings(plant):
        axis = np.where(minority & plant, 1, 0)
        v = 3 * x[:,axis].T + nuisance
        v[click] = random
        return np.where(np.abs(v)<middle,0,np.sign(v)*(1+(np.abs(v)>extreme).astype(float)))

    def recovered(choices, plant):
        directions, labels = discover(x[choices], plant[:,choices])
        for j, d in enumerate(directions):
            inside = labels == j
            hits = np.count_nonzero(minority & inside)
            if hits >= 5 and 2 * hits > inside.sum() and d[1] >= .8:
                return True
        return False

    null = ratings(False)[:,active]
    dirs, labels = discover(x[active], null)
    noisy = np.where(click[:,None], 10*null, null)
    # Changing volume must not alter the recorded categories.
    after, new = discover(x[active], noisy)
    planted = ratings(True)
    return dict(i=i, false=len(dirs)>1, loud=bool(any(d[0] <= d[1] for d in after) and not any(d[0] <= d[1] for d in dirs)), changed=bool(not np.array_equal(labels,new)), active=recovered(active,planted),
                passive=recovered(passive,planted), retained=int((labels>=0).sum()))


def calibrate(root, check, deep=False):
    parent = root/"results/TP284-cal.json"
    if deep:
        assert parent.is_file()
    folder = root / "rater-controls"
    folder.mkdir(exist_ok=True)
    pin = lane.pin(Path(__file__))
    n = 1000 if deep else 200
    rows = []
    for i in range(n):
        if i%5 == 0:
            check()
        p = folder / f"{i:04d}.json"
        if not p.exists():
            assert i>=200 or not deep
            lane.write(p,dict(operator=pin, result=simulate(i)))
        d = lane.read(p)
        assert d["operator"]==pin and d["result"]["i"]==i
        rows.append(d["result"])
    totals = {k:sum(bool(t[k]) for t in rows) for k in ("false","loud","active","passive","changed")}
    if deep:
        ok = lane.read(parent)["result"]["passed"] and totals["false"]<=35
    else:
        ok = (totals["false"]<=6 and totals["loud"]==0 and totals["active"]>=190
              and totals["passive"]<50)
    return dict(totals, n=n, passed=ok,operator=pin,
        bank=hashlib.sha256("".join(lane.pin(folder/f"{i:04d}.json") for i in range(n)).encode()).hexdigest())
