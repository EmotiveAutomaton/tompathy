"""Unsupervised 250 ms sticky-state description. All state fits exclude the test actors."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from r47_cone import summarize
from r47_lock import seed
from r47_voice import parent
from scipy.spatial.distance import cdist
from scipy.special import logsumexp
from sklearn.cluster import KMeans


def predictive(loge, starts, sticky):
    """One-step held-out log score. State mass resets at each clip boundary."""
    n, k = loge.shape
    post = np.full(k, 1 / k)
    scores = np.empty(n)
    for i in range(n):
        prior = np.full(k, 1 / k) if starts[i] else sticky * post + (1 - sticky) / k
        top = loge[i].max()
        w = prior * np.exp(loge[i] - top)
        scores[i] = top + np.log(w.sum())
        post = w / w.sum()
    return scores


def fit(x, train, dev, test, starts, tag, fold, check, *, wider=False):
    mu = x[train].mean(0)
    scale = x[train].std(0).clip(1e-8)
    z = np.clip((x - mu) / scale, -6, 6)
    best = None
    prefix = "TP277-ext-edge" if wider else "TP277-switch"
    grid = (26, 34, 46, 62) if wider else (6, 10, 14, 18, 22)
    for k in grid:
        check()
        means = (
            KMeans(
                n_clusters=k,
                n_init=2,
                max_iter=60,
                random_state=seed(f"{prefix}:{tag}:{fold}:{k}") % (2**32),
            )
            .fit(z[train])
            .cluster_centers_
        )
        d = cdist(z, means, "sqeuclidean")
        var = max(1e-5, d[train].min(1).mean() / z.shape[1])
        ll = -0.5 * (d / var + z.shape[1] * np.log(2 * np.pi * var))
        for a in (0.0, 0.5, 0.85, 0.97):
            val = predictive(ll[dev], starts[dev], a).mean()
            if best is None or val > best[0]:
                best = (val, k, a, ll[test])
    _, k, a, held = best
    gain = predictive(held, starts[test], a) - logsumexp(held, axis=1) + np.log(k)
    idx = held.argmax(1)
    flips = (idx[1:] != idx[:-1]) & (~starts[test][1:])
    return k, a, gain, float(flips.sum() / max(1, (~starts[test]).sum()))


def run(root, check, *, wider=False):
    import os

    from r47_cone import inventory

    old, extra = parent(root)
    assert lane.read(root / "results/TP277-bind.json")["result"]["eligible"]
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    out = {}
    for tag in ("crema", "ravdess"):
        actors = []
        obs = []
        starts = []
        for i, (f, g, sig, _) in enumerate(inventory(old, extra, base, tag)):
            if i % 100 == 0:
                check()
            with np.load(f, allow_pickle=False) as raw:
                assert raw["signature"].item() == sig
                a = raw["acoustic"][:, :22]
                assert np.isfinite(a).all()
                actors.extend([g] * len(a))
                starts.extend([True] + [False] * (len(a) - 1))
                obs.append(a)
        x = np.vstack(obs).astype(float)
        ids = sorted(
            set(actors), key=lambda s: seed("TP277-cone:" + tag + ":" + str(s))
        )
        mapping = {s: i for i, s in enumerate(ids)}
        g = np.array([mapping[i] for i in actors])
        folds = g % 5
        actor = np.full(len(ids), np.nan)
        log = []
        for j in range(5):
            if wider:
                lane.write(
                    Path(__file__).resolve().parents[1] / "progress.json",
                    {"unit": "TP277-ext-edge", "source": tag, "fold": j},
                )
            test = folds == j
            dev = folds == (j + 1) % 5
            k, persistence, gain, changes = fit(
                x,
                ~(test | dev),
                dev,
                test,
                np.array(starts),
                tag,
                j,
                check,
                wider=wider,
            )
            for key in np.unique(g[test]):
                actor[key] = gain[g[test] == key].mean()
            log.append([k, persistence, changes])
        assert np.isfinite(actor).all()
        out[tag] = {
            "frames": len(x),
            "clips": len(obs),
            "actors": len(actor),
            "folds": log,
            "gain": summarize(actor[:, None], "switch:" + tag)[0],
        }
        dest = root / (("switch-edge-" if wider else "switch-") + tag + ".json")
        assert not dest.exists()
        lane.write(dest, actor.tolist())
        out[tag]["pin"] = lane.pin(dest)
    return {"sources": out, "supervised": False, "primary": False}
