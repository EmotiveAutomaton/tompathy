"""Independent TP82 check with report-level projections and weighted author resampling."""

import hashlib

import numpy as np
from scipy import linalg
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS


def columns(x, word, tags, channels, saved_outputs):
    coeff = linalg.lstsq(tags.T, channels.T, lapack_driver="gelsd")[0]
    orth = channels.T - tags.T @ coeff
    orth[
        :, np.linalg.norm(orth, axis=0) <= 1e-12 * np.linalg.norm(channels, axis=1)
    ] = 0
    scores = x @ tags.T
    scores = (scores - scores.mean(0)) / scores.std(0)
    lists = [
        [i for i, t in enumerate(TAGS) if TAG_MAP_V2.get(t) == g]
        for g in sorted(set(TAG_MAP_V2.values()))
    ]
    lists.extend(
        [
            [TAGS.index("power")],
            [TAGS.index("order")],
            [TAGS.index("savings")],
            [TAGS.index(t) for t in ("order", "serenity")],
        ]
    )
    m = np.column_stack(
        (saved_outputs, x @ orth, *[scores[:, v].mean(1) for v in lists])
    )
    for label in np.unique(word):
        use = word == label
        m[use] -= m[use].mean(0)
    return m


def scores(panel, weight, n):
    y = panel - (weight @ panel / weight.sum())
    std = np.sqrt(weight @ (y * y))
    norm = np.divide(y, std, out=np.full_like(y, np.nan), where=std > 0)
    gram = (norm.T * weight) @ norm
    block = gram[: 2 * n, 2 * n : 2 * n + 8]
    respect = gram[-2, 2 * n + 3]
    other = gram[-2, -1]
    return np.r_[block.flatten(), respect, other, respect - other]


def independent(out, panel, d, check, nsets):
    x = d["x"].astype(float)
    t, c = d["tagHeads"], d["channelHeads"]
    who = d["writer"]
    n = len(c)
    z = columns(x, d["word"], t, c, d["channelOutputs"])
    ones = np.ones(len(x))
    point = scores(z, ones, n)
    boot = []
    for i, draw in enumerate(d["draws"]):
        if i % 16 == 0:
            check()
        weights = np.bincount(draw, minlength=who.max() + 1)[who]
        boot.append(scores(z, weights, n))
    bank = {}
    for key in ("rot", "iso"):
        vals = []
        for j in range(nsets):
            check()
            seed = int.from_bytes(
                hashlib.sha256(f"TP82:{key}:{j}".encode()).digest()[:8], "big"
            )
            rng = np.random.default_rng(seed)
            if key == "rot":
                q, r = np.linalg.qr(rng.standard_normal((x.shape[1], x.shape[1])))
                h = t @ (q * np.sign(r.diagonal()))
            else:
                h = rng.standard_normal(t.shape)
                h /= np.linalg.norm(h, axis=1)[:, None]
            vals.append(
                scores(columns(x, d["word"], h, c, d["channelOutputs"]), ones, n)
            )
            if (j + 1) % 25 == 0 or j + 1 == nsets:
                start = 25 * (j // 25)
                with (out / f"{panel}-b-{key}-{start:04d}.npz").open("xb") as f:
                    np.savez_compressed(f, cells=vals[start:])
        bank[key] = np.asarray(vals)
    return point, np.asarray(boot), bank


def table(data, names):
    point, boot, refs = data
    group_names = [*sorted(set(TAG_MAP_V2.values())), "power", "order"]
    labels = [
        f"{condition}/{channel}/{group}"
        for condition in ("plain", "perpendicular")
        for channel in names
        for group in group_names
    ]
    labels.extend(["savings/Respect", "savings/order+serenity", "savings/difference"])
    rows = {}
    for label, estimate, samp, *controls in zip(
        labels, point, boot.T, refs["iso"].T, refs["rot"].T, strict=True
    ):

        def bounds(x):
            return np.percentile(x, [2.5, 97.5]).tolist() if len(x) else [None, None]

        sample = samp[np.isfinite(samp)]
        finite = np.isfinite(estimate)
        row = {
            "r": float(estimate) if finite else None,
            "validDraws": len(sample),
            "interval": bounds(sample),
        }
        for name, ref in zip(("iso", "rot"), controls, strict=True):
            use = ref[np.isfinite(ref)]
            p = None
            if finite and len(use):
                p = float(
                    100
                    * (
                        np.count_nonzero(use < estimate)
                        + 0.5 * np.count_nonzero(use == estimate)
                    )
                    / len(use)
                )
            row[name] = {"band": bounds(use), "validSets": len(use), "percentile": p}
        rows[label] = row
    return rows
