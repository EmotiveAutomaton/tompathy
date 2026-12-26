"""Audit closed TP271 feature banks and forecasts in place. Never exports rows or scores a model."""

import hashlib
import json
import re

import numpy as np
from scipy.special import expit

PANELS = {
    "TP271-spark": {"dices", "community", "cmv", "prism"},
    "TP271-wiki": {"wiki"},
    "TP271-multi": {"multi"},
}
ARMS = ["plain", "solo", "roomOnly", "room", "svd43", "full", "hybrid"]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for section in iter(lambda: f.read(1 << 20), b""):
            h.update(section)
    return h.hexdigest()


def forecast(data, row):
    assert set(data.keys()) == {"y", "folds", "groups", "logits"}
    y, f, g, t = (data[k] for k in ("y", "folds", "groups", "logits"))
    n = row["n"]
    assert y.shape == f.shape == g.shape == (n,) and t.shape == (n, 7)
    assert np.isfinite(t).all() and ((0 <= y) & (y <= 1)).all()
    assert set(f) == set(range(5))
    if g.dtype.kind in "SU":
        assert np.char.str_len(g).min() > 0
    else:
        assert np.isfinite(g).all()
    assert np.bincount(f).tolist() == row["folds"]
    assert len(set(zip(g, f))) == len(set(g)) == row["groups"]
    assert row["arms"] == ARMS
    loss = np.logaddexp(0, t) - y[:, None] * t
    gain = np.asarray(row["gain"])
    assert gain.shape == (7, 3) and np.isfinite(gain).all()
    assert np.all(gain[:, 1] <= gain[:, 2])
    np.testing.assert_allclose(loss.mean(0), row["nats"], rtol=0, atol=1e-10)
    np.testing.assert_allclose(
        (loss - loss[:, [3]]).mean(0), gain[:, 0], rtol=0, atol=1e-10
    )
    ece = [
        sum(abs((y - p)[ix].sum()) for ix in np.array_split(np.argsort(p), 10)) / n
        for p in expit(t).T
    ]
    np.testing.assert_allclose(ece, row["ece"], rtol=0, atol=1e-10)


def bank(folder, meta):
    assert json.loads((folder / "features.json").read_bytes()) == meta
    path = folder / "inputs.npz"
    assert digest(path) == meta["features"]
    n = meta["strings"]
    with np.load(path, allow_pickle=False) as z:
        assert z["signature"].item() == meta["signature"]
        base, glass, d, keys = (
            z[k] for k in ("base", "glass", "directions", "indices")
        )
        assert base.shape == (n, 384) and glass.shape == (n, 38) and d.shape == (5, 384)
        assert np.isfinite(base).all() and np.isfinite(glass).all()
        assert np.allclose(np.linalg.norm(d, axis=1), 1, atol=2e-5)
        assert keys.ndim == 2 and keys.shape[1] >= 2 and keys.dtype.kind in "iu"
        assert keys.min() >= 0 and keys.max() < n
    pins = meta["pins"]
    assert set(pins) == {"base", "need", "worry"}
    batches = 0
    for tag in ("base", "need", "worry"):
        saved = sorted(folder.glob(tag + "-*.npz"))
        if tag == "need" and pins["need"] == pins["base"] and not saved:
            continue
        expected = [folder / f"{tag}-{i:06}.npz" for i in range(0, n, 32)]
        assert saved == expected
        chain = hashlib.sha256()
        for i, file in zip(range(0, n, 32), expected, strict=True):
            chain.update(digest(file).encode())
            with np.load(file, allow_pickle=False) as z:
                assert z["signature"].item() == meta["signature"]
                x = z["x"]
                assert x.shape == (min(32, n - i), 384)
                assert np.allclose(np.linalg.norm(x, axis=1), 1, atol=2e-5)
                if tag == "base":
                    assert np.array_equal(x, base[i : i + 32])
            batches += 1
        assert chain.hexdigest() == pins[tag]
    return batches


def verify(root, unit, receipt, block, plan):
    assert unit in PANELS and re.fullmatch(r"dec26a-[wb]\d{2}", block)
    source = root / "results" / (unit + ".json")
    assert digest(source) == receipt
    r = json.loads(source.read_bytes())
    assert (r["unit"], r["block"], r["plan"], r["identity"]) == (
        unit,
        block,
        plan,
        "r46/dec26a",
    )
    release = json.loads((root / block / "released.json").read_bytes())
    if unit == "TP271-spark":
        assert r["owner"] == release["owner"]
    else:
        owner = release["native"]
        assert r["owner"] == {
            "pid": owner["pid"],
            "createdTicks": owner["created_ticks"],
        }
    panels = r["result"]["panels"]
    assert r["result"]["primary"] is False and set(panels) == PANELS[unit]
    checks = {}
    for name, panel in panels.items():
        folder = root / "glass" / name
        assert folder.resolve(strict=True) == folder
        meta = panel["models"]
        batches = bank(folder, meta)
        assert panel["scores"]
        for target, row in panel["scores"].items():
            assert re.fullmatch(r"[a-zA-Z0-9._-]+", target)
            assert row["features"] == meta["features"]
            assert json.loads((folder / (target + ".json")).read_bytes()) == row
            path = folder / (target + ".npz")
            assert digest(path) == row["pin"]
            with np.load(path, allow_pickle=False) as z:
                forecast(z, row)
        checks[name] = {
            "batches": batches,
            "forecasts": len(panel["scores"]),
            "features": meta["features"],
        }
    return {"receipt": receipt, "checked": checks}
