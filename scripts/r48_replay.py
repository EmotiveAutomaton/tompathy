"""Independent Tier 4 check of the workstation's fixed Round 48 predictions."""

import hashlib
import json

import numpy as np


def pin(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rng(tag):
    h = hashlib.sha256(("dec29a:" + tag).encode()).hexdigest()
    return np.random.default_rng(int(h[:16], 16))


def same(a, b):
    np.testing.assert_allclose(a, b, rtol=0, atol=1e-10, equal_nan=False)


def read(path):
    return json.loads(path.read_bytes())


def replay(root, check):
    def ref(name):
        p = root / "results" / (name + ".json")
        row = read(p)
        assert row["identity"] == "r48/dec29a" and row["unit"] == name
        assert read(root / "private-reports" / p.name)["sourceReceiptPin"] == pin(p)
        return row["result"]

    def scores(z, truth):
        assert np.isfinite(z).all() and set(np.unique(truth)) <= {0, 1}
        return np.logaddexp(0, z * (1.0 - 2.0 * truth))

    def grouped(value, ids):
        labels = np.unique(ids)
        return np.stack([np.mean(value[ids == k], axis=0) for k in labels])

    files = {}

    def saved(path, digest):
        check()
        p = root / path
        assert pin(p) == digest
        files[path] = digest
        return np.load(p, allow_pickle=False)

    # Rebuild all target resamples, reusing the same IDs at all shot counts.
    for name, r in ref("TP285-transfer")["panels"].items():
        with saved(name + ".npz", r["forecast"]) as x:
            loss = scores(x["logits"], x["target"][None, :, None])
            n = len(x["target"])
            assert n == r["n"]
            same(np.mean(loss, axis=1), r["means"])
            gain = loss[:, :, 1:3] - loss[:, :, :1]
            same(gain.mean(1), r["gain"])
            generator = rng("TP285-W:" + name)
            samples = []
            for _ in range(40):
                check()
                selected = generator.integers(n, size=(50, n))
                samples.extend(gain[:, selected, :].mean(axis=2).transpose(1, 0, 2))
            ci = np.percentile(samples, [2.5, 97.5], axis=0)
            same(ci, x["intervals"])
            same(ci, r["intervals"])

    # Independently check donor legality, exclusions, losses and cluster mass.
    for name, r in ref("TP285-reactions")["panels"].items():
        with saved("reactions/" + name + ".npz", r["forecast"]) as x:
            donor, length, valid = x["donor"], x["length"], x["included"]
            n = 2 if name == "wiki" else 1
            assert np.array_equal(valid, np.min(donor.reshape(-1, n), axis=1) >= 0)
            ids = np.flatnonzero(donor >= 0)
            other = donor[ids]
            g, f = x["groups"], x["fold"]
            assert (g[ids // n] != g[other // n]).all() and (
                f[ids // n] == f[other // n]
            ).all()
            same(length[ids], length[other])
            assert len(np.unique(np.stack([g, f], axis=1), axis=0)) == len(np.unique(g))
            loss = scores(x["logits"], x["truth"][valid, None])
            same(loss, x["loss"])
            same(loss.mean(axis=0), r["loss"])
            differences = grouped(loss[:, :2] - loss[:, 2:], g[valid])
            same(differences.mean(axis=0), r["gain"])
            k = len(differences)
            assert k == r["clusters"]
            gen = rng("TP285-cluster:" + name)
            draws = []
            for _ in range(20):
                check()
                draws.extend(differences[gen.integers(k, size=(100, k))].mean(axis=1))
            same(np.percentile(draws, [2.5, 97.5], axis=0), [r["lower"], r["upper"]])

    r = ref("TP281-twolayer")
    with saved("wiki48.npz", r["forecast"]) as x:
        all_scores = -scores(x["logits"], x["labels"][:, None])
        for part, mask, tag in [
            ("all", slice(None), "wiki48"),
            ("isolated", x["mask"], "wiki48-isolated"),
        ]:
            check()
            g, y = x["groups"][mask], all_scores[mask]
            y0 = y - y[:, :1]
            same(y.mean(axis=0), r[part]["means"])
            same(y0.mean(axis=0), r[part]["gain"])
            keys = np.unique(g)
            sizes = np.array([np.sum(g == i) for i in keys])
            sums = grouped(y0, g) * sizes[:, None]
            k = len(keys)
            generator = rng(tag)
            draws = []
            for _ in range(40):
                check()
                wt = generator.multinomial(k, np.full(k, 1.0 / k), size=50)
                draws.extend((wt @ sums) / (wt @ sizes)[:, None])
            same(
                np.percentile(draws, [2.5, 97.5], axis=0),
                [r[part]["lo"], r[part]["hi"]],
            )

    for corpus in ("crema", "C3b"):
        r = ref("TP283-carrier-killcheck")[corpus]
        vals = []
        for i, h in enumerate(r["folds"]):
            with saved(f"carrier/{corpus}-{i}.npz", h) as x:
                vals.append(x["match"])
        avg = np.mean(vals, axis=0)
        same(avg, [r["matched"], r["disjoint"]])
        same(avg[0] - avg[1], r["gap"])
    return {
        "artifacts": files,
        "drawsPerComparison": 2000,
        "maxTolerance": 1e-10,
        "scorePanels": 2 + 3 + 2,
        "carrierFolds": 10,
        "labelAccess": "archived only",
    }
