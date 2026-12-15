"""TP181-TP44. Preserve the ordinal agreement and identify the shared feature."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup_bindings import isear_rows
from w39_week42_topup_lag import operator

ORIGINAL = "84e91a9d01d7602cf716844a333e299c7a5a5e3eab8167df324b0c6bbb66b7ef"
AUDIT = "0936729c9a573d69b1b82d451ec4bf4f42137d91d06fc5278e9a8d41f3ae79c8"


def correlations(x, group, draws, check, *, series=False):
    """Raw and partial Spearman, reranking all tied columns in each draw."""
    bins = [np.unique(col, return_inverse=True)[1] for col in x.T]
    n = draws.shape[1]
    freq = [
        np.bincount(group * (b.max() + 1) + b, minlength=n * (b.max() + 1)).reshape(
            n, -1
        )
        for b in bins
    ]
    raw = []
    part = []
    for start in range(0, len(draws), 16):
        check()
        w = draws[start : start + 16]
        wt = w[:, group]
        ranks = []
        for tab, b in zip(freq, bins, strict=True):
            z = w @ tab
            ranks.append((z.cumsum(1) - 0.5 * z - 0.5 * z.sum(1, keepdims=True))[:, b])
        a = np.stack(ranks, axis=2)
        h = a.transpose(0, 2, 1) @ (a * wt[:, :, None])
        c = h[:, :2, :2]
        raw.extend(c[:, 0, 1] / np.sqrt(c[:, 0, 0] * c[:, 1, 1]))
        nuisance = h[:, 2:, 2:]
        adjusted = (
            c - h[:, :2, 2:] @ np.linalg.pinv(nuisance, hermitian=True) @ h[:, 2:, :2]
        )
        denom = adjusted[:, 0, 0] * adjusted[:, 1, 1]
        ok = (
            (denom > 0)
            & (adjusted[:, 0, 0] > 1e-10 * c[:, 0, 0])
            & (adjusted[:, 1, 1] > 1e-10 * c[:, 1, 1])
        )
        part.extend(
            np.divide(
                adjusted[:, 0, 1],
                np.sqrt(np.maximum(denom, 0)),
                where=ok,
                out=np.full(len(c), np.nan),
            )
        )

    def describe(v):
        a = np.asarray(v)
        valid = a[1:][np.isfinite(a[1:])]
        lo, hi = np.quantile(valid, [0.025, 0.975]) if len(valid) else [None, None]
        return {
            "est": float(a[0]) if np.isfinite(a[0]) else None,
            "lo": lo,
            "hi": hi,
            "valid": len(valid),
        }

    if series:
        return describe(raw), describe(part), np.asarray(part)
    return describe(raw), describe(part)


def measure(week, check, *, contrast=False):
    from cb_features import saved_feature_values
    from tompathy_engine.eval.readers.person_halves import resamples

    repo = week.parents[1]
    root = week.parent / "person-teacher"
    pub = repo / "engine/validation/readers-tp44-2026-11.json"
    require_pin(pub, ORIGINAL)
    old = lane.read(pub)["estimate"]["TP44"]["table1"]
    census = week / "cards/TP181-class/result.json"
    cls = next(t for t in lane.read(census)["rows"] if t["study"] == "TP44")
    require_pin(repo / cls["originalReport"], cls["originalReportPin"])
    audit = root / "Q18-transfer-a.json"
    require_pin(audit, AUDIT)
    meta = lane.read(audit)
    mirror = repo / meta["mirror"]
    inventory = repo / meta["inventory"]
    require_pin(inventory, meta["inventoryPin"])
    pins = lane.read(inventory)
    require_pin(mirror / "receipt.json", meta["sourceReceiptPin"])
    texts = root / "cb/isear.json"
    fields = root / "cb/isear-meta.json"
    text_pin = lane.read(mirror / "receipt.json")["inputPin"]
    require_pin(texts, text_pin)
    require_pin(fields, lane.read(week / "cards/TP175-bind/result.json")["sourcePin"])
    records = isear_rows(fields)
    roster = lane.read(texts)
    people, g = np.unique([r[1] for r in records], return_inverse=True)
    if len(people) != 1096 or len(records) != 7666 or len(roster) != len(records):
        raise ValueError("TP44 cohort differs")
    x = []
    feel = []
    for i, (r, t) in enumerate(zip(records, roster, strict=True)):
        if i % 128 == 0:
            check()
        name = f"B/row-{i:06d}.json"
        path = mirror / name
        require_pin(path, pins[name])
        s = lane.read(path)
        if (
            r[0] != t["id"]
            or s["id"] != r[0]
            or s["index"] != i
            or s["binding"]["inputPin"] != text_pin
        ):
            raise ValueError("TP44 row alignment differs")
        b = saved_feature_values(s)
        x.append(
            [
                b[0],
                4 - int(r[3]) if str(r[3]) in ("1", "2", "3") else np.nan,
                np.log(max(1, len(t["text"].split()))),
                b[0] - b[1],
            ]
        )
        feel.append(str(r[2]))
    x = np.asarray(x)
    feel = np.asarray(feel)
    ok = np.isfinite(x).all(1)
    w = np.vstack([np.ones(len(people)), resamples(len(people))])
    out = {}
    series, mass = {}, {}
    for k in old:
        use = ok if k == "all" else ok & (feel == k)
        if contrast:
            before, adj, series[k] = correlations(x[use], g[use], w, check, series=True)
            mass[k] = w @ np.bincount(g[use], minlength=len(people))
        else:
            before, adj = correlations(x[use], g[use], w, check)
        orig = old[k]["pleasantness"]
        if int(use.sum()) != orig["reports"] or len(set(g[use])) != orig["people"]:
            raise ValueError("TP44 arm coverage differs")
        out[k] = {
            "original": orig["value"],
            "originalInterval": orig["interval"],
            "replay": before,
            "adjusted": adj,
            "reports": int(use.sum()),
            "people": len(set(g[use])),
        }
    if contrast:
        spec = Path(__file__).with_name("w39_week42_pleasantness_within.json")
        reg = lane.read(spec)
        parent = week / "cards/TP181-TP44/result.json"
        require_pin(parent, reg["parentPin"])
        if out != lane.read(parent)["rows"]:
            raise ValueError("Parent estimates or intervals differ")
        from w39_week42_pleasantness_within import contrasts
        return {"effects": contrasts(series, mass), "reports": out["all"]["reports"],
                "writers": out["all"]["people"], "pins":{"parent":reg["parentPin"], "registration":lane.pin(spec)}}
    op = operator(week)
    fit = op.run(
        x[ok, 1],
        x[ok, :1],
        x[ok, 2:],
        group=g[ok],
        n_folds=5,
        B=2000,
        n_shuffle=200,
        seed=0,
        score_names=["pleasantness"],
    )
    t = out["all"]["adjusted"]
    word = (
        "could not say"
        if t["valid"] != 2000 or t["est"] is None
        else "kept"
        if t["lo"] > 0
        else "gone"
        if t["hi"] <= 0
        else "could not say"
    )
    return {
        "rows": out,
        "predictive": fit,
        "word": word,
        "limit": "B's pleasantness is one part of B's signed pleasantness control. This tests incremental information within the same reader. No independent full-source agreement or calibrated ISEAR lead margin is available.",
        "pins": {
            "parent": ORIGINAL,
            "rowInventory": meta["inventoryPin"],
            "operator": lane.pin(Path(op.__file__)),
            "classification": lane.pin(census),
            "source": lane.pin(fields),
            "text": lane.pin(texts),
        },
    }
