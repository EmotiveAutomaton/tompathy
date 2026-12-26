"""Local audit of released outcome-model artifacts. Does not train or read source text."""

import hashlib

import numpy as np
import word_table_lane as lane
from r46_glass import GRID
from r46_lock import seed
from r46_natural import design
from r46_utility import description, predict


def features(root, name, meta):
    folder = root / "natural" / name
    file = folder / "inputs.npz"
    assert lane.pin(file) == meta["inputs"]
    with np.load(file, allow_pickle=False) as z:
        a, origin = z["base"], z["origin"]
        x = design(a, z["indices"], z["lengths"])
    assert len(a) == len(origin) == meta["unique"] and a.shape[1] == 384
    use = origin >= 0
    if meta["previous"] is not None:
        file = root / "glass" / name / "inputs.npz"
        assert lane.pin(file) == meta["previous"]
        with np.load(file, allow_pickle=False) as z:
            assert np.array_equal(a[use], z["base"][origin[use]])
    else:
        assert not use.any()
    added = a[~use]
    assert len(added) == meta["fresh"]
    expected = [folder / f"base-{i:06}.npz" for i in range(0, len(added), 32)]
    assert sorted(folder.glob("base-*.npz")) == expected
    chain = hashlib.sha256()
    for i, f in enumerate(expected):
        chain.update(lane.pin(f).encode())
        with np.load(f, allow_pickle=False) as z:
            assert z["signature"].item() == meta["signature"]
            assert np.array_equal(added[i * 32 : (i + 1) * 32], z["x"])
    assert chain.hexdigest() == meta["chunks"]
    return x


def verify_target(x, file, row, tag):
    assert lane.pin(file) == row["pin"]
    with np.load(file, allow_pickle=False) as z:
        g, y, fold = z["groups"], z["y"], z["fold"]
        w, stats, p = z["weights"], z["scaling"], z["predictions"]
        assert z["valid"].dtype == bool and z["valid"].shape == (len(x),)
        assert w.shape == (5, x.shape[1] + 1, 2) and np.isfinite(w).all()
        assert not np.any(w[:, 387:, 0])
        assert p.shape == (len(g), 2) and stats.shape == (5, 2)
        assert (
            z["penalties"].shape == (5, 2)
            and np.isin(z["penalties"], np.arange(len(GRID))).all()
        )
        assert len(z["ids"]) == len(set(z["ids"])) == len(z["target_groups"])
        assert set(z["target_groups"]) <= set(g) and set(fold) == set(range(5))
        name = tag.split("/")[0]
        ordered = sorted(set(g), key=lambda v: seed("natural/" + name + "/" + str(v)))
        mapping = {v: i % 5 for i, v in enumerate(ordered)}
        assert np.array_equal(fold, [mapping[k] for k in g])
        selected = x[z["valid"]]
        assert len(selected) == len(g)
        for i in range(5):
            te = fold == i
            np.testing.assert_allclose(
                p[te], predict(selected[te], w[i]), rtol=0, atol=1e-8
            )
            _, inv, count = np.unique(g[~te], return_inverse=True, return_counts=True)
            weight = 1.0 / count[inv]
            m = np.average(y[~te], weights=weight)
            sd = np.sqrt(np.average((y[~te] - m) ** 2, weights=weight))
            np.testing.assert_allclose(stats[i], [m, sd], rtol=0, atol=1e-10)
        metrics = description(y, g, fold, stats, p, tag)
        for label, value in metrics.items():
            np.testing.assert_allclose(value, row[label], rtol=0, atol=1e-9)


def verify_closed(root, unit, receipt):
    assert unit in ("TP268-human", "TP269-human")
    path = root / "results" / (unit + ".json")
    assert lane.pin(path) == receipt
    record = lane.read(path)
    assert record["identity"] == "r46/dec26a" and record["unit"] == unit
    assert (
        lane.read(root / record["block"] / "released.json")["owner"] == record["owner"]
    )
    a = record["result"]
    assert not a["generated"] and not a["primary"] and a["bootstrap"] == 2000
    if unit == "TP269-human":
        assert lane.pin(root / "results/TP268-human.json") == a["sharedCheng"]
    expected = (
        {"community", "prism", "S2", "S3"} if unit == "TP268-human" else {"AnnoMI"}
    )
    assert set(a["cohorts"]) == expected
    checked = {}
    for name, c in a["cohorts"].items():
        if "held" in c:
            continue
        x = features(root, name, c["features"])
        assert x.shape[1] == 770
        for label, row in c["targets"].items():
            if "held" not in row:
                verify_target(
                    x,
                    root / "natural" / name / (label + ".npz"),
                    row,
                    name + "/" + label,
                )
                checked[name + "/" + label] = row["pin"]
    return {"receipt": receipt, "checked": checked}
