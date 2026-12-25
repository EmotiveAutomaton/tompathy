"""Constructed information controls following TP261-matrix. No human trajectory."""

import hashlib
from pathlib import Path

import numpy as np
import r45_dynamics as dyn
import word_table_lane as lane
from r45_stats import compare, interval
from scipy.stats import multivariate_t

HOST = "B"
NEEDS = ("TP261-bind",)
H = (1, 3, 6, 12)
FIRST = 4000
NAMES = [
    "current",
    "centered",
    "expected",
    "future",
    "centered-current",
    "expected-current",
]


def prefix(z):
    return z[:, :5].mean(1, keepdims=True)


def scale(x):
    return (x - prefix(x)) / np.maximum(0.1, x[:16].std((0, 1)))


def controls(q, h):
    x = q[:, 5:52]
    prior = prefix(q)
    return x, x - prior, 0.89**h * x - prior, q[:, 5 + h : 52 + h] - prior


def fixture():
    rng = np.random.default_rng(1841)
    x = rng.normal(size=(3, 64, 6))
    changed = x.copy()
    changed[:, 39:] += 10
    for h in H:
        a, b = controls(x, h), controls(changed, h)
        assert all(np.array_equal(q[:, :34], r[:, :34]) for q, r in zip(a[:3], b[:3]))
        assert not np.array_equal(a[3][:, :34], b[3][:, :34])
    z = np.zeros((55, 6))
    delta = float(
        abs(
            dyn.emission(z, 6)(z)
            - multivariate_t.logpdf(z, shape=np.eye(6) * 1e-5, df=6)
        ).max()
    )
    assert delta < 1e-10
    return delta


def panel(k, i):
    y, u, q = dyn.made("plant" if k else "drift", k, i, 2 if k else 0)
    y, u = scale(y), scale(u)

    def flat(a):
        return a.reshape(40 * 47, -1)

    pair = flat(np.concatenate([y, dyn.trend(y), u], axis=2)[:, 5:52])
    target = [flat(y[:, 5 + h : 52 + h]) for h in H]
    n = 16 * 47
    assert pair.shape[1] == 30
    baseline = dyn.solve(pair[:, : -u.shape[-1]], np.column_stack(target), n)[
        :n
    ].reshape(-1, 6)
    df = max(
        (3.0, 4.0, 6.0, 9.0, 15.0, 30.0),
        key=lambda nu: dyn.emission(baseline, nu)(baseline).sum(),
    )

    def score(x, t):
        e = dyn.solve(x, t, n)
        return dyn.emission(e[:n], df)(e).reshape(40, 47)[24:].mean()

    all_h = []
    for h, t in zip(H, target):
        rival = score(pair, t)
        val = [
            score(np.column_stack((pair, flat(z))), t) - rival for z in controls(q, h)
        ]
        all_h.append(val + [val[1] - val[0], val[2] - val[0]])
    res = np.array(all_h)
    assert res.shape == (4, 6) and np.isfinite(res).all()
    if k == 0:
        assert abs(res).max() < 1e-10
    return res


def run(w, root, check):
    controls_error = fixture()
    p = root / "results/TP261-matrix.json"
    assert (
        lane.pin(p)
        == "26603fb167ead15fa1f685f2f01ac1b11117ea83df574447a492941057304122"
    )
    assert not lane.read(p)["result"]["humanOpen"]
    assert not lane.read(root / "results/TP261-cal.json")["result"]["eligible"]
    key = hashlib.sha256(
        (lane.pin(Path(__file__)) + lane.pin(Path(dyn.__file__)) + lane.pin(p)).encode()
    ).hexdigest()
    folder = root / "261-reference-geometry"
    folder.mkdir(exist_ok=True)
    out = {}
    hashes = []
    for k in [0, 4, 8, 12]:
        x = []
        for i in range(FIRST, FIRST + 100):
            check()
            path = folder / f"{k}-{i}.json"
            if not path.exists():
                value = panel(k, i)
                lane.write(
                    path, {"key": key, "index": i, "k": k, "gain": value.tolist()}
                )
            payload = lane.read(path)
            assert [payload["index"], payload["k"], payload["key"]] == [i, k, key]
            x.append(payload["gain"])
            hashes.append(lane.pin(path))
        x = np.array(x)
        both = np.concatenate((x, x.mean(1, keepdims=True)), axis=1)
        m, draw = compare(both, np.arange(100), f"TP261:reference:diagnostic:{k}")
        out[k] = {
            "mean": m.reshape(5, 6).tolist(),
            "bounds": interval(m, draw)[0].T.reshape(5, 6, 2).tolist(),
        }
    return {
        "eligible": False,
        "humanOpen": False,
        "operator": key,
        "panelCount": len(hashes),
        "dfCheck": controls_error,
        "digest": hashlib.sha256("".join(hashes).encode()).hexdigest(),
        "horizons": [*H, "mean"],
        "fields": NAMES,
        "results": out,
        "draws": len(draw),
    }
