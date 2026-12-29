"""TP277. Held-speaker directional descriptions from cached tensors only."""

import hashlib
import os
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_audio import operator_at
from r46_basin import stability
from r46_geometry import actor_key
from r46_vocal import manifest
from r46_vocal_source import projected
from r47_lock import seed
from r47_voice import parent, white
from scipy.linalg import eigh, solve
from scipy.spatial.distance import cdist
from scipy.special import hyp0f1, hyp2f1, logsumexp

SOURCES = ("C3", "crema", "ravdess", "C3b", "spectral")
ARCHIVES = (
    ("crema", "crema-d-wav-multimodal", "AudioWAV.zip"),
    ("speech", "ravdess-audio-validation", "Audio_Speech_Actors_01-24.zip"),
    ("song", "ravdess-audio-validation", "Audio_Song_Actors_01-24.zip"),
)


def inventory(old, extra, base, dataset):
    """Read ZIP directory names only. Verify each actor join against extraction signatures."""
    origin = lane.read(old / "results/TP270-extract.json")["result"]
    if dataset in ("crema", "ravdess"):
        for offset, (tag, slug, title) in zip((0, 7404, 8844), ARCHIVES, strict=True):
            if (tag == "crema") != (dataset == "crema"):
                continue
            with zipfile.ZipFile(base / "open" / slug / "raw" / title) as z:
                names = sorted(
                    f
                    for f in z.namelist()
                    if f.lower().endswith(".wav") and not Path(f).name.startswith(".")
                )
            assert len(names) == origin["counts"][tag]
            for i, name in enumerate(names, offset):
                op = operator_at(origin["operator"], origin["prefix"], i)
                sig = hashlib.sha256(
                    (op + origin["model"] + tag + name).encode()
                ).hexdigest()
                corpus, person = actor_key(tag, name)
                assert corpus == dataset
                yield old / "wave13" / f"{i:05d}.npz", person, sig, None
        return
    assert dataset in ("C3", "C3b")
    path = old / "tp273-wave13" / (dataset + ".json")
    assert lane.pin(path) == extra["wave"][dataset]["index"]
    proof = lane.read(old / "tp273-plan.json")["inputs"][dataset]["proof"]
    members = projected(manifest(base, proof)("wav_manifest.csv"))
    contents = lane.read(path)
    counts = Counter(k for _, k, _ in contents)
    for (src, key, h), info in zip(contents, members, strict=True):
        assert src == info["sha256"]
        if counts[key] == 1:
            sig = hashlib.sha256(
                (key + extra["operator"] + extra["model"]).encode()
            ).hexdigest()
            yield path.parent / (key + ".npz"), info["speaker_token"], sig, h


def features(old, extra, base, dataset, check):
    if dataset == "spectral":
        proof = lane.read(old / "tp273-plan.json")["inputs"]["A2"]["proof"]
        with np.load(
            manifest(base, proof)("features_v2_spectral16.npz"), allow_pickle=False
        ) as t:
            keep = np.isfinite(t["features"]).all(1)
            return t["features"][keep].astype(float), None, t["speaker_token"][keep]
    n = {"crema": 7404, "ravdess": 2452, "C3": 1085, "C3b": 6996}[dataset]
    a = np.empty((n, 6 * 3 * 768), dtype=np.float32)
    b = np.empty((n, 3 * 3 * 768), dtype=np.float32)
    actors = []
    for i, (file, person, sig, pin) in enumerate(inventory(old, extra, base, dataset)):
        if i % 100 == 0:
            check()
        if pin:
            assert pin == lane.pin(file)
        with np.load(file, allow_pickle=False) as z:
            assert z["signature"].item() == sig
            x = z["signal"]
            a[i] = x[2:8].ravel()
            b[i] = x[10:13].ravel()
        actors.append(person)
    assert len(actors) == n and np.isfinite(a).all() and np.isfinite(b).all()
    return a, b, np.array(actors)


def center(x, g):
    for i in np.unique(g):
        idx = np.flatnonzero(g == i)
        x[idx] -= x[idx].mean(0, dtype=np.float64)
    return x


def norms(x):
    return np.linalg.norm(x, axis=1, keepdims=True).clip(1e-12)


def project(para, phon, train, limit=32):
    """Exact train-only dual ridge. Avoid materializing a 6912 by 13824 matrix."""
    ids = np.flatnonzero(train)
    h = phon[:, ids]
    alpha = 12.0 * np.trace(h[ids]) / len(ids)
    # Scale the penalty by mean coordinate variance, using the training set alone.
    alpha /= 6912
    kernel = h[ids].copy()
    kernel.flat[:: len(ids) + 1] += max(alpha, 1e-8)
    smoothing = solve(kernel, h.T, assume_a="pos", check_finite=False).T
    fitted = smoothing @ para[ids]
    resid = para - fitted - fitted.T + fitted[:, ids] @ smoothing.T
    mat = resid[ids][:, ids]
    vals, vec = eigh(
        mat, subset_by_index=(len(ids) - limit, len(ids) - 1), check_finite=False
    )
    ok = vals > vals[-1] * 1e-10
    assert ok.sum() >= 4
    scores = resid[:, ids] @ (vec[:, ok] / np.sqrt(vals[ok]))
    result = np.empty_like(scores)
    result[train], result[~train] = white(scores[train], scores[~train])
    leak = float(np.sum((scores[train].T @ h[ids]) * scores[train].T))
    den = np.linalg.norm(h[ids]) * np.linalg.norm(scores[train].T @ scores[train])
    return result, leak / den


def fit(x, k, salt):
    """Fit spherical and radial mixtures to the same training rows."""
    from sklearn.cluster import kmeans_plusplus

    u = x / norms(x)
    c, _ = kmeans_plusplus(u, n_clusters=k, random_state=salt % (2**32))
    m = c * np.median(norms(x))
    n, p = x.shape
    scale = 0.75
    for _ in range(12):
        group = np.argmax(u @ c.T, axis=1)
        a = np.zeros_like(c)
        np.add.at(a, group, u)
        c = np.where(norms(a) > 1e-10, a / norms(a), c)
        d = cdist(x, m, "sqeuclidean") / scale
        logp = -(p + 5) / 2 * np.log1p(d / 5)
        w = np.exp(logp - logsumexp(logp, axis=1, keepdims=True)) * (p + 5) / (5 + d)
        m = (w.T @ x) / w.sum(0)[:, None].clip(1e-12)
        scale = max(1e-6, float((w * cdist(x, m, "sqeuclidean")).sum() / (n * p)))
    align = float(np.max(u @ c.T, axis=1).mean())
    kappa = min(100.0, max(0.0, align * (p - align**2) / max(1 - align**2, 1e-8)))
    return c, kappa, m, scale, np.median(norms(x))


def score(x, params):
    """Log density per direction relative to uniform. Condition the Student mixture on radius."""
    c, kappa, m, s, r50 = params
    p = x.shape[1]
    r = norms(x)
    cosine = (x / r) @ c.T

    def vmf(beta):
        return (
            logsumexp(cosine * beta, axis=1)
            - np.log(len(c))
            - np.log(hyp0f1(p / 2, np.square(beta) / 4)).reshape(-1)
        )

    q = (p + 5) / 2
    length = norms(m).T
    a = 1 + (r**2 + length**2) / (5 * s)
    b = 2 * r * length / (5 * s)
    lognorm = -q * np.log(a) + np.log(hyp2f1(q / 2, (q + 1) / 2, p / 2, (b / a) ** 2))
    radial = logsumexp(
        -q * np.log1p(cdist(x, m, "sqeuclidean") / (5 * s)), axis=1
    ) - logsumexp(lognorm, axis=1)
    return np.column_stack((vmf(kappa), radial, vmf(kappa * (r / r50).clip(0.25, 2.0))))


def summarize(x, tag):
    rng = np.random.default_rng(seed("TP277-cone:bootstrap:" + tag))
    ids = rng.integers(0, len(x), size=(2000, len(x)))
    return np.vstack(
        (x.mean(0), np.quantile(x[ids].mean(1), [0.025, 0.975], axis=0))
    ).T.tolist()


def one(old, extra, base, tag, check, tick):
    a, b, who = features(old, extra, base, tag, check)
    ids = sorted(set(who), key=lambda s: seed("TP277-cone:" + tag + ":" + str(s)))
    assert (
        len(ids)
        == {"crema": 91, "ravdess": 24, "C3": 11, "C3b": 20, "spectral": 357}[tag]
    )
    mapping = {s: i for i, s in enumerate(ids)}
    g = np.array([mapping[i] for i in who])
    # Offline speaker centering is transductive within each isolated actor only.
    center(a, g)
    if b is not None:
        center(b, g)
        check()
        a = a.astype(float)
        b = b.astype(float)
        a = a @ a.T
        check()
        b = b @ b.T
    grid = list(range(6, 25))
    rows = []
    actors = {}
    for j in range(5):
        check()
        tick(tag, j)
        test = g % 5 == j
        valid = g % 5 == (j + 1) % 5
        train = ~(test | valid)
        if b is None:
            x = np.empty_like(a)
            x[train], x[~train] = white(a[train], a[~train])
            leak = None
        else:
            x, leak = project(a, b, train)
        check()
        bank = []
        for k in grid:
            check()
            pars = fit(x[train], k, seed(f"TP277-cone:{tag}:{j}:{k}"))
            bank.append((score(x[valid], pars).mean(0), pars))
        best = np.argmax(np.stack([e[0] for e in bank]), axis=0)
        scores = np.column_stack(
            [score(x[test], bank[i][1])[:, v] for v, i in enumerate(best)]
        )
        assert np.isfinite(scores).all()
        for group in np.unique(g[test]):
            z = scores[g[test] == group].mean(0)
            assert str(group) not in actors
            actors[str(group)] = [float(z[0] - z[1]), float(z[2] - z[0])]
        left, right = [
            fit(
                x[train & ((g // 5) % 2 == i)],
                grid[best[0]],
                seed(f"TP277-cone:{tag}:{j}:half:{i}"),
            )[0]
            for i in range(2)
        ]
        from scipy.linalg import subspace_angles

        rows.append(
            {
                "k": [grid[i] for i in best],
                "cosine": stability(left, right),
                "subspace": float(
                    np.square(np.cos(subspace_angles(left.T, right.T))).mean()
                ),
                "residualDependence": leak,
            }
        )
    assert len(actors) == len(ids)
    return {
        "speakers": len(ids),
        "samples": len(who),
        "folds": rows,
        "byActor": actors,
        "angular": summarize(np.array(list(actors.values())), tag),
    }


def run(root, check):
    old, extra = parent(root)
    cal = lane.read(root / "results/TP277-cal.json")
    assert not cal["result"]["passed"]
    assert lane.read(root / "results/TP277-bind.json")["result"]["rawDecodes"] == 0
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    folder = Path(__file__).resolve().parent.parent

    def tick(tag, j):
        lane.write(
            folder / "progress.json", {"unit": "TP277-cone", "dataset": tag, "fold": j}
        )

    parts = root / "cone"
    parts.mkdir(exist_ok=True)
    out = {}
    for tag in SOURCES:
        check()
        tick(tag, -1)
        f = parts / (tag + ".json")
        if not f.exists():
            record = one(old, extra, base, tag, check, tick)
            lane.write(f, {"result": record, "operator": lane.pin(Path(__file__))})
        rec = lane.read(f)
        out[tag] = {
            "sha": lane.pin(f),
            **{k: v for k, v in rec["result"].items() if k != "byActor"},
        }
    return {"groups": out, "localOnly": True, "supervised": False, "primary": False}
