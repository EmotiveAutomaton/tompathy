"""R44 leads and descriptive fits. Cluster cross-products enable exact bootstrap refits."""

import numpy as np
from r44_cal import cadence, center, receipt, repair
from r44_lock import seed
from r44_text import ordered


def interval(x, y, c, key, stratum=None, sign=1):
    if y.ndim == 1:
        y = y[:, None]
    assert np.isfinite(x).all() and np.isfinite(y).all()
    _, idx, c = np.unique(c, return_index=True, return_inverse=True)
    if len(idx) < 11 or min(len(set(c[x[:, 0] > 0])), len(set(c[x[:, 0] <= 0]))) < 11:
        return None
    w = np.column_stack([x, y])
    n, p = x.shape
    rows = np.array(
        [np.bincount(c, x[:, i] * w[:, j]) for i in range(p) for j in range(w.shape[1])]
    ).T

    def solve(a):
        m = a.reshape(-1, p, w.shape[1])
        return (np.linalg.pinv(m[:, :, :p], rcond=1e-12, hermitian=True) @ m[:, :, p:])[
            :, 0
        ]

    est = solve(rows.sum(0))[0]
    group = np.zeros(len(idx)) if stratum is None else stratum[idx]
    g = np.random.default_rng(seed(key))
    draws = []
    for _ in range(20):
        weights = np.zeros((100, len(idx)))
        for j in np.unique(group):
            k = np.flatnonzero(group == j)
            weights[:, k] = g.multinomial(len(k), np.full(len(k), 1 / len(k)), size=100)
        draws.append(solve(weights @ rows))
    draws = np.vstack(draws)
    return {
        "n": n,
        "clusters": len(idx),
        "estimate": est.tolist(),
        "interval": np.quantile(draws, [0.025, 0.975], axis=0).T.tolist(),
        "tail": ((1 + (sign * draws <= 0).sum(0)) / 2001).tolist(),
    }


def pace(root, name):
    z, c, x = cadence(root, True)
    strata = z[:, 0]
    y = center(z[:, 8], c)
    sd = float(y.std())
    if name == "TP246-cadence":
        ys = np.column_stack([y / sd, y])
        rows = {}
        half = np.array([seed("TP246-half:" + str(k)) % 2 for k in c])
        for tag, mask in [
            ("all", c >= 0),
            ("ami", strata == 0),
            ("icsi", strata == 1),
            ("half1", half == 0),
            ("half2", half == 1),
        ]:
            rows[tag] = interval(x[mask], ys[mask], c[mask], name + tag, strata[mask])
        # Additional outlier and sole-predictor diagnostics never replace the lead.
        rows["plain"] = interval(x[:, :1], ys, c, name + "plain", strata)
        v = center(np.minimum(z[:, 8], np.quantile(z[:, 8], 0.99)), c)
        rows["clipped"] = interval(x, v / v.std(), c, name + "cap", strata)
        return {
            "rows": rows,
            "sd": sd,
            "signs": all(rows[k]["estimate"][0] > 0 for k in ["ami", "icsi"]),
            "tail": rows["all"]["tail"][0],
        }
    words = z[:, 9]
    lag = z[:, 10]
    latency = np.sign(lag) * np.log1p(abs(lag) * 1000)
    if name == "TP246-split":
        fast = (y > 0) & (center(words, c) > 0) & (lag <= 0.7)
        slow = (center(words, c) < 0) & (lag > 0.7)
        targets = center(np.column_stack([words, latency, fast, slow]), c)
        out = {"all": interval(x, targets, c, name, strata)}
        for tag, r in [("overlap", 6), ("disagree", 7)]:
            other = z[:, 13 - r]
            keep = other == 0
            controls = center(
                np.column_stack(
                    [z[keep, r], z[keep, 2:5], np.eye(4)[z[keep, 5].astype(int), 1:]]
                ),
                c[keep],
            )
            out[tag] = interval(
                controls,
                center(
                    np.column_stack([z[keep, 8], words[keep], latency[keep]]), c[keep]
                ),
                c[keep],
                name + tag,
                strata[keep],
            )
        return out
    out = {}
    for a, b in [(-np.inf, 15), (15, 60), (60, 121)]:
        ix = (lag >= a) & (lag < b)
        # A within-person contrast requires both conditions inside the band.
        use = np.intersect1d(c[ix & (z[:, 1] > 0)], c[ix & (z[:, 1] == 0)])
        ix &= np.isin(c, use)
        if len(use) < 11:
            out[str(b)] = None
            continue
        out[str(b)] = interval(
            center(x[ix], c[ix]),
            center(z[ix, 8], c[ix]),
            c[ix],
            name + str(b),
            strata[ix],
        )
    return out


def contrast(root, name):
    lead = name == "TP247-repair"
    d, c, x = repair(root, "RH" if lead else "HN")
    src, v = ordered(root)
    assert np.allclose(v[d["k"]], d["pleasant"])
    y = src["ten"][d["j"], 5]
    if not lead:
        # Same exact pleasantness support on both arms, with stratum fixed effects.
        p = d["pleasant"]
        common = np.intersect1d(p[x[:, 0] == 1], p[x[:, 0] == 0])
        ix = np.isin(p, common)
        z = np.column_stack(
            [x[:, [0, 1, 2, 4, 5, 6]], (p[:, None] == common[None, 1:])]
        )
        return {"all": interval(z[ix], y[ix], c[ix], name), "bands": len(common)}
    res = interval(x, y, c, name, sign=-1)
    inter = np.column_stack([x[:, 0] * d["same"], x])
    # Limit supplementary control to already observed posting count through i.
    times = src["t"]
    owners = src["u"]
    order = np.lexsort((times, owners))
    offsets = np.cumsum(np.bincount(owners)) - np.bincount(owners)
    count = np.empty(len(order), int)
    count[order] = np.arange(len(order)) - offsets[owners[order]]
    activity = np.log1p(count[d["i"]])
    return {
        "all": res,
        "plain": interval(x[:, [0, 1, 3, 4]], y, c, name + "plain", sign=-1),
        "interaction": interval(inter, y, c, name + "same"),
        "activity": interval(
            np.column_stack([x, activity]), y, c, name + "history", sign=-1
        ),
        "tail": res["tail"][0],
    }


def audit(root, card):
    # Construct the design independently, then residualize using QR/lstsq, not cross-products.
    if card == 246:
        from r44_meetings import load, triples

        rows = {}
        for corp in load(root).values():
            for seq in corp.values():
                for j, a, b, q in triples(seq):
                    p = seq[j - 1]
                    k = seq[j]
                    rows.setdefault(p[2], []).append(
                        [
                            int(a or b),
                            p[4],
                            k[4],
                            k[3],
                            q == 1,
                            q == 2,
                            q == 3,
                            seq[j + 1][4],
                        ]
                    )
        arr = np.vstack(
            [
                v - np.mean(v, axis=0)
                for v in (np.asarray(q, float) for q in rows.values())
                if 3 <= v[:, 0].sum() <= len(v) - 3
            ]
        )
        arr[:, -1] /= np.std(arr[:, -1])
        old = receipt(root, "TP246-cadence")["rows"]["all"]
    else:
        a = np.load(root / "repair.npz")
        ix = a["valid"] & ((a["group"] == "R") | (a["group"] == "H"))
        y = ordered(root)[0]["ten"][a["j"], 5]
        arr = np.column_stack(
            [
                a["group"] == "R",
                np.ones(len(ix)),
                a["initial"],
                a["pleasant"],
                np.log(1 + a["length"]),
                a["same"],
                np.log(1 + a["lag"]),
                y,
            ]
        )[ix]
        old = receipt(root, "TP247-repair")["all"]
    coef = float(np.linalg.lstsq(arr[:, :-1], arr[:, -1], rcond=None)[0][0])
    diff = abs(coef - old["estimate"][0])
    assert diff < 1e-6 and len(arr) == old["n"]
    return {"recomputed": coef, "difference": diff, "rows": len(arr), "tolerance": 1e-6}


def run(w, root, unit, check):
    card = int(unit[2:5])
    if unit == "TP248-tally":
        assert not receipt(root, "TP248-bind")["eligible"]
        return {
            "eligible": False,
            "votesOpened": False,
            "reason": "Below 200 discordant battles per draw after permitted widening.",
        }
    if card in (246, 247, 250):
        control = receipt(root, f"TP{card}-cal")
        if not (control["passNull"] and control["passDose"]):
            return {"eligible": False, "tail": 1.0, "reason": "Calibration gate"}
    if unit.endswith("parity"):
        return audit(root, card)
    if unit in ("TP246-cadence", "TP246-split", "TP246-fade"):
        return pace(root, unit)
    if unit in ("TP247-repair", "TP247-hollow-backfire"):
        assert receipt(root, "TP247-bind")["eligible"]
        return contrast(root, unit)
    from r44_companion import run as other

    return other(w, root, unit, check)
