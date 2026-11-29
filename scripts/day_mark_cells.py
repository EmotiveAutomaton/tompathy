"""TP82: writer-level sufficient statistics for residual channel differences by need."""

import numpy as np

LABELS = ("competence", "respect", "belonging", "meaning", "body", "romance", "money")


def centre(x, codes):
    _, idx = np.unique(codes, return_inverse=True)
    sums = np.zeros((int(idx.max()) + 1, x.shape[1]))
    np.add.at(sums, idx, x)
    return x - (sums / np.bincount(idx)[:, None])[idx]


def samples(d, take, person, check):
    x = d["x"][take]
    heads, tags = d["channels"], d["tags"]
    _, singular, vt = np.linalg.svd(tags, full_matrices=False)
    basis = vt[singular > max(tags.shape) * np.finfo(float).eps * singular[0]]
    coef = heads - heads @ basis.T @ basis
    coef[np.linalg.norm(coef, axis=1) <= 1e-12 * np.linalg.norm(heads, axis=1)] = 0
    y = centre(x @ coef.T, d["word"][take])
    who, need = d["writer"][take], d["mark"][take, 0].astype(int)
    if person:
        y = centre(y, who)
    dev = np.std(y, axis=0)
    n = d["draws"].shape[1]
    sums = np.zeros((n, 8, y.shape[1]))
    counts = np.zeros((n, 8))
    np.add.at(sums, (who, need), y)
    np.add.at(counts, (who, need), 1)

    def batch(weights):
        c = weights @ counts
        t = (weights @ sums.reshape(n, -1)).reshape(-1, 8, y.shape[1])
        rest_c = c.sum(1, keepdims=True) - c
        rest_t = t.sum(1, keepdims=True) - t
        with np.errstate(divide="ignore", invalid="ignore"):
            score = (t / c[:, :, None] - rest_t / rest_c[:, :, None]) / dev
        score[~np.isfinite(score)] = np.nan
        return score[:, :7]

    result = [batch(np.ones((1, n)))]
    for start in range(0, len(d["draws"]), 16):
        check()
        result.append(
            batch(
                np.vstack(
                    [
                        np.bincount(v, minlength=n)
                        for v in d["draws"][start : start + 16]
                    ]
                )
            )
        )
    return np.concatenate(result)


def summary(v):
    b = v[1:][np.isfinite(v[1:])]
    r = {
        "value": float(v[0]) if np.isfinite(v[0]) else None,
        "validDraws": len(b),
        "interval": [None, None],
        "se": None,
        "pPositive": None,
        "pNegative": None,
    }
    if len(b) < 2 or r["value"] is None:
        return r
    r.update(
        interval=np.quantile(b, [0.025, 0.975]).tolist(),
        se=float(b.std(ddof=1)),
        pPositive=(1 + int(np.sum(b <= 0))) / (1 + len(b)),
        pNegative=(1 + int(np.sum(b >= 0))) / (1 + len(b)),
    )
    return r


def measure(d, person, tier, loss_tier, check):
    mask = d["mark"][:, 0] >= 0
    names = d["names"]
    if not mask.any():
        return {"valid": 0, "lossValid": 0, "cells": {}, "highest": {}, "contrasts": {}}
    vals = samples(d, mask, person, check)
    cells = {}
    ps = []
    for j, ch in enumerate(names):
        for i, need in enumerate(LABELS):
            k = ch + "/" + need
            row = summary(vals[:, i, j])
            row.update(
                named=int(np.sum(d["mark"][:, 0] == i)), adjusted=None, keyed=False
            )
            cells[k] = row
            if row["pPositive"] is not None:
                ps.append((min(1.0, 2 * min(row["pPositive"], row["pNegative"])), k))
    limit = 1.0
    for rank, (p, k) in reversed(list(enumerate(sorted(ps), 1))):
        limit = min(limit, 70 * p / rank)
        row = cells[k]
        row["adjusted"] = limit
        row["keyed"] = bool(
            tier == "usable"
            and limit <= 0.10
            and row["value"] > 0
            and row["interval"][0] > row["se"]
        )
    highest = {}
    for ch in names:
        keys = [need for need in LABELS if cells[ch + "/" + need]["keyed"]]
        highest[ch] = [
            need
            for need in keys
            if cells[ch + "/" + need]["value"]
            == max(cells[ch + "/" + v]["value"] for v in keys)
        ]
    loss = mask & (d["mark"][:, 1] == 0)
    contrasts = {
        "PRIDE/competence-minus-respect": summary(
            vals[:, 0, names.index("PRIDE")] - vals[:, 1, names.index("PRIDE")]
        )
    }
    if loss_tier in ("descriptive", "usable") and loss.any():
        z = samples(d, loss, person, check)[:, :, names.index("SADNESS")]
        contrasts["SADNESS/belonging-minus-others-on-loss"] = summary(
            z[:, 2] - np.delete(z, 2, axis=1).mean(1)
        )
    return {
        "valid": int(mask.sum()),
        "lossValid": int(loss.sum())
        if loss_tier in ("descriptive", "usable")
        else None,
        "cells": cells,
        "highest": highest,
        "contrasts": contrasts,
    }
