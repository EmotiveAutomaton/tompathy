"""Independent-speaker sensitivity for local forum comparison. No row export."""

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_tp251 import save

HOST = "W"
UNIT = "TP258-ext-isolated-transfer"
NEEDS = ("TP258-ext-temperature", "TP258-ext-wiki38")


def paired(z, y):
    loss = np.logaddexp(0, z) - z * y[:, None]
    acc = np.where(z == 0, 0.5, (z > 0) == y[:, None])
    return np.column_stack((loss[:, 0] - loss[:, 1], acc[:, 1] - acc[:, 0]))


def run(w, root, check):
    mock = np.array([[0.0, 4.0], [0.0, -4.0]])
    target = np.array([1, 0])
    assert np.allclose(paired(mock, target), paired(-mock, 1 - target))
    assert np.all(paired(mock, target) > 0.49) and not paired(mock * 0, target).any()
    check()
    u = "TP258-ext-awry"
    a = lane.read(root / "results" / (u + ".json"))["result"]
    sig = lane.read(root / "dec23a-w22-audit.json")
    assert lane.pin(root / "results" / (u + ".json")) == sig["units"][u]["source"]
    f = root / u / "held.npz"
    g = root / NEEDS[1] / "held.npz"
    assert (
        lane.pin(f) == a["heldPin"] == sig["held"]
        and lane.pin(root / "results" / (NEEDS[1] + ".json")) == a["parent"]
    )
    previous = lane.read(root / "results" / (NEEDS[1] + ".json"))["result"]
    assert lane.pin(g) == previous["heldPin"] and previous["isolatedPeople"] >= 11
    with np.load(f, allow_pickle=False) as a0, np.load(g, allow_pickle=False) as w0:
        use = w0["mask"]
        assert use.dtype == bool and use.sum() == previous["isolatedPairs"]
        assert np.array_equal(a0["cmvToWiki" + "labels"], w0["labels"])
        y = w0["labels"][use]
        idx = [a["arms"].index(k) for k in ("plain", "scores")]
        z = a0["cmvToWikilogits"][use][:, idx]
    dif = paired(z, y)
    rng = np.random.default_rng(seed(UNIT))
    draws = dif[rng.integers(0, len(dif), size=(2000, len(dif)))].mean(axis=1)
    assert np.isfinite(draws).all()
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    file = dest / "check.npz"
    save(file, diff=dif, draws=draws)
    return {
        "eligible": True,
        "counts": [len(y), previous["isolatedPeople"]],
        "point": dif.mean(0).tolist(),
        "bounds": np.quantile(draws, [0.025, 0.975], axis=0).tolist(),
        "pin": lane.pin(file),
        "parent": a["heldPin"],
    }
