"""Round 48. Unmixed coordinate shrinkage on fresh speaker panels."""
import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from sklearn.linear_model import ElasticNet
from r46_basin import geometry, ridge
from r46_fair import positive
from r47_voice import draws, summarize
from r48_lock import seed


def coordinates(f, x, train):
    """Remove lexical predictions using training statistics only."""
    xc = x - x[train].mean(axis=0)
    fc = f - f[train].mean(axis=0)
    z = xc[train]
    b = np.linalg.solve(z.T @ z + 12 * np.eye(z.shape[1]), z.T @ fc[train])
    residual = fc - xc @ b
    sd = residual[train].std(axis=0)
    sd[sd < 1e-12] = 1.0
    return residual / sd


def paired(r, dose, smooth=False):
    x, (a, z, partner), y, train = draws(r, dose)
    if smooth:
        y = y + 0.5 * np.sin(x[:, 0])
    speakers = a[:, :2].reshape(-1, 8, 2)
    speakers -= speakers.mean(axis=1, keepdims=True)
    assert np.all(train.reshape(-1, 8) == train[::8, None])
    baseline = ridge(x, y, train, ~train, [12])
    target = y[train] - ridge(x, y, train, train, [12])
    target -= target.mean()
    v = coordinates(np.column_stack([a, z, partner]), x, train)
    n = len(target)
    l1 = 2.2 * y[train].std() / np.sqrt(n)
    l2 = 12 / n
    model = ElasticNet(alpha=l1 + l2, l1_ratio=l1 / (l1 + l2),
                       selection="cyclic", fit_intercept=False, tol=1e-9, max_iter=10000)
    model.fit(v[train], target)
    assert model.n_iter_ < 10000
    extra = model.predict(v[~train])
    residual = y[~train] - baseline
    gain = (residual**2 - (residual - extra) ** 2) / 2
    groups = gain.reshape(-1, 8).mean(1)
    return [positive(groups, .005), float(groups.mean()), float(groups.std(ddof=1)),
            int(np.count_nonzero(model.coef_))]


def panel(i):
    def rng(arm):
        return np.random.default_rng(seed(f"TP283-cal:{arm}:{i}"))

    return {
        "index": i,
        "pitch": paired(rng("pitch"), 0),
        "smooth": paired(rng("smooth"), 0, True),
        "continuum": geometry(rng("continuum"), 0, range(8, 19))[1],
        "planted": paired(rng("planted"), 0.25),
    }



def calibrate(root, check, deep=False):
    folder = Path(__file__).resolve().parent.parent
    total = 1000 if deep else 200
    if deep:
        assert lane.read(root / "results/TP283-cal.json")["result"]["passed"]
    bank = root / "voice-controls"
    bank.mkdir(exist_ok=True)
    rows = []
    operator = lane.pin(Path(__file__))
    for i in range(total):
        f = bank / f"{i:04d}.json"
        if i % 5 == 0:
            check()
            lane.write(folder / "progress.json", {"panels": i, "total": total})
        if not f.exists():
            assert total == 200 or i >= 200
            lane.write(f, {"operator": operator, "row": panel(i)})
        d = lane.read(f)
        assert d["operator"] == operator and d["row"]["index"] == i
        rows.append(d["row"])
    return dict(**summarize(rows), operator=operator,
                bank=hashlib.sha256("".join(lane.pin(bank / f"{i:04d}.json")
                                      for i in range(total)).encode()).hexdigest())
