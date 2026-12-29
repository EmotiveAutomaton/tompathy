"""Round 47. Immutable feature binding and independent synthetic speaker panels."""

import hashlib
import os
import re
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_basin import geometry, ridge
from r46_fair import positive
from r47_lock import seed
from sklearn.covariance import LedoitWolf

FEATURE = "868b14bdd4d1ab8939578f595beaaa6200e7e20b6cdd25254ad82c8012b78cf3"
EXTENSION = "e08b6d258feb136fe017cd40faa6f38080871d26d36395ead73dede7c7d37c4f"
ORDERED = "be48137179d7da0c8e358d1bda8822308f70095fb49dcdf7fede1e830ef96919"
INDEX = "fb3d5df4fb7e24f87b7c895511131795b2ba320276644013fbc977a0164f84da"


def parent(root):
    old = root.parents[1] / "r46/dec26a"
    a = old / "results/TP270-extract.json"
    b = old / "results/TP273-emogator-wavlm.json"
    assert lane.pin(a) == FEATURE and lane.pin(b) == EXTENSION
    prior = lane.read(a)["result"]
    extra = lane.read(b)["result"]
    assert prior["artifact"] == ORDERED and prior["model"] == extra["model"]
    assert lane.pin(old / "tp273-plan.json") == extra["source"]
    return old, extra


def bind(root, check, tick):
    from r46_vocal import load_state, manifest

    old, extra = parent(root)
    base = old / "wave13"
    second = old / "tp273-wave13"
    assert lane.pin(root.parents[1] / "r44/dec22a/speech-index.json") == INDEX
    assert len(list(base.glob("*.npz"))) == 12316
    chain = hashlib.sha256()
    frames = 0
    for i in range(12316):
        if i % 64 == 0:
            check()
            tick(i)
        f = base / f"{i:05d}.npz"
        with np.load(f, allow_pickle=False) as z:
            assert set(z.files) == {"signal", "acoustic", "signature", "source"}
            x, a = z["signal"], z["acoustic"]
            assert x.shape == (13, 3, 768) and np.isfinite(x).all()
            assert a.ndim == 2 and a.shape[1] == 26 and len(a) and np.isfinite(a).all()
            assert all(
                re.fullmatch("[0-9a-f]{64}", z[k].item())
                for k in ("source", "signature")
            )
            if i >= 10664:
                frames += len(a)
        chain.update(lane.pin(f).encode())
    assert chain.hexdigest() == ORDERED
    unique = {}
    populations = []
    for slot in ("C3", "C3b"):
        report = extra["wave"][slot]
        manifest_file = second / (slot + ".json")
        assert lane.pin(manifest_file) == report["index"]
        rows = lane.read(manifest_file)
        counts = Counter(k for _, k, _ in rows)
        assert len(rows) == report["rows"]
        n = sum(v == 1 for v in counts.values())
        assert n == len(rows) - report["excludedRepeats"]
        populations.append(n)
        for _, key, h in rows:
            assert re.fullmatch("[0-9a-f]{64}", key)
            if key in unique:
                assert h == unique[key]
                continue
            if len(unique) % 64 == 0:
                check()
                tick(12316 + len(unique))
            f = second / (key + ".npz")
            assert h == lane.pin(f)
            load_state(f, key, extra["operator"])
            unique[key] = h
    assert populations == [1085, 6996]
    assert len(unique) == len(list(second.glob("*.npz"))) == 8083
    tick(20399)
    check()
    info = lane.read(old / "tp273-plan.json")["inputs"]["A2"]
    path = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    f = manifest(path, info["proof"])("features_v2_spectral16.npz")
    with np.load(f, allow_pickle=False) as a:
        x, groups = a["features"], a["speaker_token"]
        assert x.shape == (32090, 16) and len(groups) == len(x)
        mask = np.isfinite(x).all(1)
        assert mask.sum() == 31832 and len(np.unique(groups[mask])) == 357
    return {
        "eligible": True,
        "shape": [13, 3, 768],
        "first": 12316,
        "extension": len(unique),
        "usable": populations,
        "frames": frames,
        "spectralComplete": int(mask.sum()),
        "spectralGroups": 357,
        "sources": [FEATURE, EXTENSION, ORDERED, INDEX, lane.pin(f)],
        "rawDecodes": 0,
        "supervised": False,
    }


def draws(r, dose):
    n = 2400
    x = r.normal(size=(n, 12))
    nuisance = r.normal(size=(n // 8, 2))[np.arange(n) // 8]
    a = r.standard_t(6, size=(n, 26))
    a[:, :2] += nuisance + np.array([1.0, 2.0])
    a[:, 4:] += 0.32 * a[:, 2:3]
    z = r.standard_t(6, size=(n, 12))
    partner = r.standard_t(6, size=(n, 8))
    signal = a[:, 2] - a[:, 3] + partner[:, 0] + z[:, 1]
    y = x[:, :4].mean(1) + dose * signal / signal.std() + r.normal(size=n)
    train = np.arange(n) < 1600
    return x, (a, z, partner), y, train


def white(tr, ev):
    model = LedoitWolf().fit(tr)
    d, v = np.linalg.eigh(model.covariance_)
    basis = (v / np.sqrt(d.clip(1e-12))) @ v.T
    return (tr - model.location_) @ basis, (ev - model.location_) @ basis


def project(tr, ev, upper_tr, upper_ev, penalty=12.0):
    mu, up = tr.mean(0), upper_tr.mean(0)
    h = upper_tr - up
    b = np.linalg.solve(h.T @ h + penalty * np.eye(h.shape[1]), h.T @ (tr - mu))
    return white(tr - mu - h @ b, ev - mu - (upper_ev - up) @ b)


def paired(r, dose, smooth=False):
    x, blocks, y, train = draws(r, dose)
    if smooth:
        y = y + 0.5 * np.sin(x[:, 0])
    baseline = ridge(x, y, train, ~train, [12])
    X = np.column_stack((np.ones(train.sum()), x[train]))
    b = np.linalg.lstsq(X, y[train], rcond=None)[0]
    target = y[train] - X @ b
    extra = np.zeros(len(baseline))
    width = 0
    for j, feature in enumerate(blocks):
        if j == 0:
            pitch = feature[:, :2].reshape(-1, 8, 2)
            pitch -= pitch.mean(1, keepdims=True)
        tr, ev = project(feature[train], feature[~train], x[train], x[~train])
        error = target.std(ddof=1) / np.sqrt(len(target))
        corr = tr.T @ target / len(target)
        chosen = np.abs(corr) > 2.4 * error
        if not chosen.any():
            continue
        norm = np.linalg.norm(corr[chosen])
        shrink = max(0, 1 - 0.5 * error / norm)
        u = tr[:, chosen]
        width += u.shape[1]
        weight = np.linalg.solve(u.T @ u + 12 * np.eye(u.shape[1]), u.T @ target)
        extra += shrink * (ev[:, chosen] @ weight)
    residual = y[~train] - baseline
    gain = (residual**2 - (residual - extra) ** 2) / 2
    groups = gain.reshape(-1, 8).mean(1)
    return [
        positive(groups, 0.005),
        float(groups.mean()),
        float(groups.std(ddof=1)),
        width,
    ]


def panel(i):
    def rng(arm):
        return np.random.default_rng(seed(f"TP277-cal:{arm}:{i}"))

    return {
        "index": i,
        "pitch": paired(rng("pitch"), 0),
        "smooth": paired(rng("smooth"), 0, True),
        "continuum": geometry(rng("continuum"), 0, range(8, 19))[1],
        "planted": paired(rng("planted"), 0.25),
    }


def summarize(rows):
    n = len(rows)
    assert n in (200, 1000) and [r["index"] for r in rows] == list(range(n))
    pitch = sum(r["pitch"][0] for r in rows)
    smooth = sum(r["smooth"][0] or r["continuum"] for r in rows)
    planted = sum(r["planted"][0] for r in rows)
    k = n // 200
    ok = (
        pitch <= 8 * k
        and smooth <= 8 * k
        and pitch + smooth <= 14 * k
        and planted >= (185 if k == 1 else 900)
    )
    return {
        "panels": n,
        "pitch": pitch,
        "continuumUnion": smooth,
        "smooth": sum(r["smooth"][0] for r in rows),
        "geometric": sum(r["continuum"] for r in rows),
        "planted": planted,
        "passed": ok,
        "supervised": False,
    }


def run(root, name, check):
    folder = Path(__file__).resolve().parent.parent

    def tick(i):
        lane.write(folder / "progress.json", {"unit": name, "through": i})

    if name == "TP277-bind":
        return bind(root, check, tick)
    assert lane.read(root / "results/TP277-bind.json")["result"]["eligible"]
    assert (
        lane.pin(folder / "snapshot/r46_basin.py")
        == "8b1b7f4417b066aaa8e80cca707bb29882a4a4de4c4d7987c14d31adab5d074c"
    )
    total = 200
    if name == "TP277-deep":
        assert lane.read(root / "results/TP277-cal.json")["result"]["passed"]
        total = 1000
    bank = root / "voice-controls"
    bank.mkdir(exist_ok=True)
    rows = []
    operator = lane.pin(Path(__file__))
    for i in range(total):
        f = bank / f"{i:04d}.json"
        if i % 5 == 0:
            check()
            tick(i)
        if not f.exists():
            assert total == 200 or i >= 200
            lane.write(f, {"operator": operator, "row": panel(i)})
        d = lane.read(f)
        assert d["operator"] == operator and d["row"]["index"] == i
        rows.append(d["row"])
    tick(total)
    return dict(
        **summarize(rows),
        bank=hashlib.sha256(
            "".join(lane.pin(bank / f"{i:04d}.json") for i in range(total)).encode()
        ).hexdigest(),
    )
