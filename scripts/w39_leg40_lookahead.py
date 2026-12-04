"""TP128 carries TP75's within- and between-writer worry slopes from saved scores."""

from pathlib import Path

import numpy as np
from rapid_cpu_dispatch import confirmed
from rapid_head_check import Q20, bound, pin, read
from rapid_lookahead import opening_shares
from rapid_q31_agreement import REG, parents
from w39_leg40 import write

AGREEMENT = "8078b20347ee90549bfba17093450b029102dce3bc57556930eb06bb88223f74"
DRAWS = 2000


def scores(week, keys, check):
    transfer = read(week.parent / "week-20261122/Q20-transfer.json")
    if not (transfer["nativeExited"] and transfer["priorFlockReleased"] and transfer["sourceReceiptPin"] == Q20):
        raise ValueError("Q20 exit or transfer binding differs")
    mirror = Path(transfer["mirror"])
    outputs = read(bound(mirror / "receipt.json", Q20))["outputs"]

    def shard(name):
        if transfer["files"].get(name) != outputs[name]:
            raise ValueError("Transferred Q20 hash differs for " + name)
        return bound(mirror / name, outputs[name])

    with np.load(shard("placebo-heads.npz"), allow_pickle=False) as data:
        heads = data["weights"]
        if heads.shape != (19, 384) or not np.allclose(np.linalg.norm(heads, axis=1), 1):
            raise ValueError("Invalid original placebo directions")
    wanted = set(keys)
    matched = {}
    for name in sorted(outputs):
        if name.startswith("scores-"):
            check()
            with np.load(shard(name), allow_pickle=False) as data:
                ids = data["ids"]
                idx = [i for i, k in enumerate(ids) if k in wanted]
                if idx:
                    worry, controls = data["worry"], data["placebo"]
                    if worry.shape != (len(ids), 1) or controls.shape != (len(ids), 19):
                        raise ValueError("Unexpected Q20 score dimensions")
                    values = np.column_stack((worry[idx], controls[idx]))
                    if not np.isfinite(values).all():
                        raise ValueError("Nonfinite selected Q20 score")
                    for key, row in zip(ids[idx], values, strict=True):
                        if key in matched:
                            raise ValueError("Q20 repeated a content key")
                        matched[key] = row
    if matched.keys() != wanted:
        raise ValueError("Incomplete Q20 content coverage")
    return np.asarray([matched[k] for k in keys], dtype=float), outputs["placebo-heads.npz"]


def divide(a, b):
    return np.divide(a, b, out=np.full(np.broadcast_shapes(np.shape(a), np.shape(b)), np.nan),
                     where=b > 0)


def moments(x, y):
    return (x * x).sum(axis=1), (x[:, :, None] * y).sum(axis=1), (y * y).sum(axis=1)


def stats(xx, xy, yy):
    return divide(xy, xx), divide(xy, np.sqrt(np.maximum(xx, 0) * np.maximum(yy, 0)))


def finite(x):
    return float(x) if np.isfinite(x) else None


def fit(x, y, check):
    """Complete equally sized writers. Head zero is worry. Bootstrap whole writers."""
    n = len(x)
    xm, ym = x.mean(axis=1), y.mean(axis=1)
    xc, yc = x - xm[:, None], y - ym[:, None, :]
    wx, wxy, wy = moments(xc, yc)
    bx, by = xm - xm.mean(), ym - ym.mean(axis=0)
    point = {
        "within": stats(wx.sum(), wxy.sum(axis=0), wy.sum(axis=0)),
        "between": stats(bx @ bx, bx @ by, (by * by).sum(axis=0)),
    }
    for name, design, target in (("within", xc.reshape(-1), yc.reshape(-1, y.shape[-1])),
                                 ("between", bx, by)):
        if np.any(design):
            independent = np.linalg.lstsq(design[:, None], target, rcond=None)[0][0]
            if not np.allclose(independent, point[name][0], rtol=1e-8, atol=1e-10):
                raise ValueError("Independent slope differs")
    rng = np.random.default_rng(23)
    samples = {"within": [], "between": []}
    for start in range(0, DRAWS, 50):
        check()
        idx = rng.integers(0, n, size=(min(50, DRAWS - start), n))
        samples["within"].append(stats(wx[idx].sum(axis=1), wxy[idx, 0].sum(axis=1), wy[idx, 0].sum(axis=1)))
        xdraw, ydraw = xm[idx], ym[idx, 0]
        xdraw -= xdraw.mean(axis=1, keepdims=True)
        ydraw -= ydraw.mean(axis=1, keepdims=True)
        samples["between"].append(stats((xdraw*xdraw).sum(1), (xdraw*ydraw).sum(1), (ydraw*ydraw).sum(1)))
    rows = {}
    for name, pair in point.items():
        boot = np.concatenate(samples[name], axis=1)
        row = {}
        for j, metric in enumerate(("slope", "correlation")):
            v = pair[j]
            draws = boot[j, np.isfinite(boot[j])]
            heads = v[1:][np.isfinite(v[1:])]
            row[metric] = {
                "worry": finite(v[0]),
                "writer95": np.quantile(draws, [.025, .975]).tolist() if len(draws) else None,
                "validDraws": len(draws),
                "controlQuantiles": np.quantile(heads, [0, .025, .5, .975, 1]).tolist() if len(heads) else None,
                "controlValues": [finite(k) for k in v[1:]],
            }
        rows[name] = row
    return rows


def selftest():
    a = np.array([0., 2., 4.])
    x = a[:, None] + [0., 1.]
    y = (2 * x - 5 * a[:, None])[:, :, None]
    result = fit(x, y, lambda: None)
    if not np.allclose([result[k]["slope"]["worry"] for k in ("within", "between")], [2, -3]):
        raise ValueError("Planted slopes differ")
    flat = fit(x * 0, y, lambda: None)
    if any(flat[k]["slope"]["worry"] is not None for k in flat):
        raise ValueError("Degenerate slope was reported")


def measure(week, check):
    selftest()
    source = week / "cards/TP75-blog-agreement"
    a = read(bound(source / "table.json", AGREEMENT))
    cfg = read(bound(week.parent / "rapid-20261127/Q31-registration.json", REG))
    sel = week.parent / "rapid-20261127/Q31-inputs-a"
    if confirmed(sel) != cfg["selectionReceiptPin"] or a["registration"] != REG:
        raise ValueError("Selection binding differs")
    selection = read(bound(sel / "selection.json", cfg["selectionPin"]))["sample"]
    joins = read(bound(sel / "local-joins.json", read(sel / "receipt.json")["result"]["joinPin"]))["sample"]
    ids, keys = zip(*selection, strict=True)
    if len(ids) != 10000 or len(set(ids)) != len(ids) or list(ids) != [r[0] for r in joins]:
        raise ValueError("Original post occurrence order differs")
    if [a["tables"][k]["CW"] for k in ("change", "when")] != ["usable", "weak"]:
        raise ValueError("Agreement ruling differs")
    with np.load(bound(source / "aligned.npz", a["alignedPin"]), allow_pickle=False) as data:
        par = parents(data["ids"], ids)
        author = data["authors"]
        if not (np.array_equal(par, data["parent"]) and np.array_equal(keys, data["opening"])
                and np.array_equal(author, [r[2] for r in joins])):
            raise ValueError("Saved sentence, opening or writer ordering differs")
        b, w = data["B"][:, 0].copy(), data["W"][:, 0].copy()
    stop = a["WSaved"]
    if stop != 31476 or len(par) != a["sentences"] or np.any(w[stop:] != -1):
        raise ValueError("Unsigned timing prefix")
    all_b = opening_shares(par, b, len(keys))
    joint = (np.arange(len(par)) < stop) & (b >= 0) & (w >= 0)
    if int(joint.sum()) != a["tables"]["when"]["jointlyValid"]:
        raise ValueError("Paired prefix size differs")
    b_prefix, w_prefix = (opening_shares(par, np.where(joint, m, -1), len(keys)) for m in (b, w))
    if not np.array_equal(np.isfinite(b_prefix), np.isfinite(w_prefix)):
        raise ValueError("Different prefix cohorts")
    owners, index, counts = np.unique(author, return_inverse=True, return_counts=True)
    if len(owners) != 500 or np.any(counts != 20):
        raise ValueError("Unbalanced registered roster")
    y, head_pin = scores(week, keys, check)
    order = np.argsort(index, kind="stable").reshape(len(owners), 20)
    panels = {}
    for label, share in (("fullB", all_b), ("prefixB", b_prefix), ("prefixW", w_prefix)):
        x = share[order]
        keep = np.isfinite(x).all(axis=1)
        if keep.sum() < 2:
            raise ValueError("Too few complete writers for planned estimates")
        panels[label] = {
            "eligibleWriters": int(keep.sum()), "excludedWriters": int((~keep).sum()),
            "completeOpenings": int(np.isfinite(x).sum()), "usedOpenings": int(20 * keep.sum()),
            "incompleteOrOutsideOpenings": int((~np.isfinite(x)).sum()),
            "fits": fit(x[keep], y[order[keep]], check),
        }
    write(week / "cards/TP128-lookahead/result.json", {
        "card": "TP128-lookahead", "registeredWriters": len(owners), "registeredOpenings": len(keys),
        "distinctContents": len(set(keys)), "sentences": len(par), "pairedPrefix": int(joint.sum()),
        "signedPrefix": stop, "gates": {k: a["tables"][k]["value"] for k in ("change","when")},
        "selection": cfg["selectionPin"], "agreement": AGREEMENT, "aligned": a["alignedPin"],
        "readerB": a["BReceipt"], "scores": Q20, "controlWeights": head_pin, "draws": DRAWS,
        "panels": panels, "selftest": "planted within +2, between -3; constant predictor undefined",
        "independentCheck": "least-squares slopes matched all estimable points for all heads and panels",
        "verdict": "descriptive", "limit": "Weak timing agreement on a prefix of long-running blogs. "
        "The 19 Q20 random directions use the tag encoder. Their raw units differ from worry.",
    })
    return 0
