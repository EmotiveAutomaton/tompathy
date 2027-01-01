"""TP292 diagnostic. Resample all conversation components, including singleton folds."""

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r50_lock import seed
from r50_outer import SETTINGS, B, difference, statistics, summary


def contribution(moments, k, weights, check):
    assert len(weights.shape) == 2 and weights.shape[1] == len(moments)
    mass = weights @ moments[:, 0, 0]
    total = np.zeros((len(weights), 2, 3))
    rows = np.flatnonzero(mass > 0)
    for i in range(0, len(rows), 32):
        if i % 256 == 0:
            check()
        j = rows[i : i + 32]
        panel = (weights[j] @ moments.reshape(len(moments), -1)).reshape(len(j), 79, -1)
        total[j] = difference(statistics(panel, k)) * mass[j, None, None]
    return total


def run(root, out, check):
    directory = root / "jan01a-w11"
    v = lane.read(root / "jan01a-w11-verified.json")
    audit = lane.read(root / "jan01a-w11-audit.json")
    primary = v["results"]["TP292-test"]
    assert (
        v["ok"]
        and v["nativeExited"]
        and audit["verified"] == lane.pin(root / "jan01a-w11-verified.json")
    )
    assert v["released"]["native"] == lane.read(directory / "owner.json")["native"]
    assert (
        audit["source"]
        == primary[1]
        == lane.pin(directory / "components/TP292-test.json")
    )
    result = primary[0]["result"]
    sizes = np.zeros(32, int)
    sources = []
    for j in range(50, 55):
        f = directory / f"charts/{j:02}.npz"
        assert lane.pin(f) == result["pins"][j]
        with np.load(f, allow_pickle=False) as z:
            groups, n = np.unique(z["addresses"][:, 2], return_counts=True)
        assert not sizes[groups].any()
        sizes[groups] = n
        sources.append((f, groups))
    assert np.all(sizes > 0) and sizes.sum() == 2070861 and sizes.max() == 1513080
    draws = np.random.default_rng(seed("TP292:all-conversation-groups")).multinomial(
        32, np.full(32, 1 / 32), size=B
    )
    omission = np.ones(32)
    omission[sizes.argmax()] = 0
    weights = np.vstack([np.ones(32), draws, omission])
    n = weights @ sizes
    ll = np.zeros((B + 2, 3))
    sums = np.zeros((B + 2, 3, 2, 3))
    for i, (f, groups) in enumerate(sources):
        check()
        with np.load(f, allow_pickle=False) as z:
            g = z["addresses"][:, 2]
            w = weights[:, groups]
            for k, key in enumerate(SETTINGS):
                moments = z[key]
                assert np.array_equal(moments[:, 0, 0], sizes[groups])
                sums[:, k] += contribution(moments, int(z[key + "K"]), w, check)
                ll[:, k] += (
                    w @ np.bincount(g, weights=z[key + "LL"], minlength=32)[groups]
                )
        lane.write(
            out / "progress.json",
            {"done": i + 1, "total": 5, "step": "component sensitivity"},
        )
    s = sums / n[:, None, None, None]
    ell = ll / n[:, None]
    original = result["panels"]["seamless"]
    for x, key in ((s, "support"), (ell, "likelihood")):
        assert np.allclose(x[0], original[key]["mean"], rtol=0, atol=1e-10)
    assert n[-1] == 557781 and np.isfinite(s).all() and np.isfinite(ell).all()
    f = out / "groups.npz"
    batchwrite(f, support=s, likelihood=ell, total=n, draws=draws)
    outdata = {
        "parent": primary[1],
        "groups": 32,
        "kept": int(n[-1]),
        "draws": B,
        "pin": lane.pin(f),
    }
    for k, x in (
        ("support", s),
        ("likelihood", ell),
        ("thirteenMinusTen", ell[:, 2] - ell[:, 1]),
    ):
        outdata[k] = {**summary(x[:-1]), "omit": x[-1].tolist()}
    return outdata
