"""Retain TP83's primary outcome, word intercepts and original writer draws."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_lead import margins
from w39_week42_parent_pairs import signed
from w39_week42_topup_audit_features import SOURCE_CAL
from w39_week42_topup_lag import operator

ORIGINAL = "897803ce804808966b576fab7263f4537f9755a33e1a19e32fb970738589e0d1"
TERMS = ["own", "standing", "interaction", "logWords", "pleasantness"]


def regression(x, y, label, writer, draws, check):
    """Refit the word intercepts and slopes in each bootstrap."""
    design = np.column_stack([x, np.eye(label.max() + 1)[label], y])
    n = draws.shape[1]
    p = design.shape[1]
    gram = np.zeros((n, p, p))
    np.add.at(gram, writer, design[:, :, None] * design[:, None, :])
    result = []
    for i in range(0, len(draws) + 1, 32):
        check()
        weights = np.stack(
            [
                np.ones(n) if j == 0 else np.bincount(draws[j - 1], minlength=n)
                for j in range(i, min(len(draws) + 1, i + 32))
            ]
        )
        g = (weights @ gram.reshape(n, -1)).reshape(-1, p, p)
        result.extend(
            np.linalg.solve(g[:, :-1, :-1], g[:, :-1, -1:])[:, : x.shape[1], 0]
        )
    vals = np.asarray(result)
    if not np.isfinite(vals).all():
        raise ValueError("Invalid fit")
    return vals


def measure(week, check, *, unseen=False):
    import pandas as pd
    from tompathy_engine.eval.readers.tp39 import saved

    repo = week.parents[1]
    base = week.parent / "day-20261128/TP83-a"
    require_pin(base / "receipt.json", ORIGINAL)
    meta = lane.read(base / "receipt.json")
    require_pin(base / "build-a.json", meta["buildA"])
    prior = lane.read(base / "build-a.json")["envent"]["outsideFit"]
    archive = week / "copies/events.npz"
    require_pin(archive, lane.read(archive.with_suffix(".json"))["pin"])
    src = base / "envent-raw.npz"
    require_pin(src, meta["source"]["panels"]["envent"]["pin"])
    census = week / "cards/TP181-class/result.json"
    row = next(r for r in lane.read(census)["rows"] if r["study"] == "TP83")
    require_pin(repo / row["originalReport"], row["originalReportPin"])
    cal = repo / "docs/exchange/r42/block-06/results/TP160-events.json"
    require_pin(cal, SOURCE_CAL)
    m, mc, _ = margins(lane.read(cal)["aggregate"]["calibration"])
    frozen = week.parent / "nine-channel/tp30-frozen-a"
    require_pin(frozen / "receipt.json", meta["source"]["sourcePins"]["original"])
    order = saved(
        frozen, "envent-profile-forecasts.npz", lane.read(frozen / "receipt.json")
    )
    with np.load(order, allow_pickle=False) as o:
        ids = [lane.string_pin("R37:23:envent:" + key) for key in o["ids"].astype(str)]
    with (
        np.load(src, allow_pickle=False) as z,
        np.load(archive, allow_pickle=False) as a,
    ):
        order_map = {key: i for i, key in enumerate(a["id"])}
        ix = np.array([order_map[key] for key in ids])
        if (
            len(set(ids)) != len(order_map)
            or not np.array_equal(z["word"], a["emotion"][ix])
            or not np.array_equal(
                z["own"], a["Y"][ix, RATINGS.index("self_responsblt")]
            )
            or len(set(zip(z["writer"], a["writer"][ix], strict=True))) != 2379
        ):
            raise ValueError("Original order or writer coverage differs")
        plain, text = event_plain_rows(week, a["id"])
        keep = ~z["fitted"] & np.isfinite(z["rose"]) & np.isfinite(z["own"])
        if unseen:
            keep &= ~np.isin(z["writer"], np.unique(z["writer"][z["fitted"]]))
        plain = plain[ix[keep]]
        other = signed(a["W"])[ix[keep]]
        writer = z["writer"][keep]
        tag = z["tagWeights"]
        head = z["prideWeight"]
        y = (z["x"] @ (head - tag.T @ np.linalg.lstsq(tag.T, head, rcond=None)[0]))[
            keep
        ]
        _, label = np.unique(z["word"][keep], return_inverse=True)
        y -= (np.bincount(label, weights=y) / np.bincount(label))[label]
        y /= y.std()
        x = np.column_stack([z["own"][keep], z["rose"][keep]])
        x = (x - x.mean(0)) / x.std(0)
        x = np.column_stack([x, x.prod(axis=1)])
        draws = z["draws"]
        shared = len(set(writer) & set(z["writer"][z["fitted"]]))
    if unseen:
        if shared or len(set(writer)) != 1095 or len(y) >= 4624:
            raise ValueError("Writer exclusion differs from the bound comparison")
        _, writer = np.unique(writer, return_inverse=True)
        draws = np.random.default_rng(23).integers(0, 1095, (2000, 1095), dtype=np.uint16)
    elif (len(y), len(set(writer)), draws.shape) != (4624, 1702, (2000, 2379)):
        raise ValueError("TP83 primary size differs")
    replay = regression(x, y, label, writer, draws[:0], check)[0]
    vals = regression(
        np.column_stack([x, (plain - plain.mean(0)) / plain.std(0)]),
        y,
        label,
        writer,
        draws,
        check,
    )
    effects = {}
    for i, k in enumerate(TERMS):
        lo, hi = np.quantile(vals[1:, i], [0.025, 0.975])
        effects[k] = {"est": float(vals[0, i]), "lo": float(lo), "hi": float(hi)}
        if i < 3:
            effects[k].update(
                original=prior["estimates"][k]["value"], replay=float(replay[i])
            )
    corr = float(
        pd.DataFrame({"B": plain[:, 1], "W": other})
        .groupby(writer)
        .mean()
        .corr()
        .iloc[0, 1]
    )
    if not 0 < corr <= 1 or not np.isfinite(other).all():
        raise ValueError("Missing agreement")
    op = operator(week)
    # This is a separate raw prediction target. The full-sample word means
    # used for the original slopes would leak held-out outcomes into this fit.
    with np.load(src, allow_pickle=False) as z:
        raw = (z["x"] @ (head - tag.T @ np.linalg.lstsq(tag.T, head, rcond=None)[0]))[
            keep
        ]
        a, b = z["own"][keep] - 3, z["rose"][keep]
    fit = op.run(
        raw,
        np.column_stack([a, b, a * b]),
        plain,
        group=writer,
        n_folds=5,
        B=2000,
        n_shuffle=200,
        seed=0,
        rel_b=[1.0, corr],
        score_names=["projectedPride"],
    )
    t = effects["own"]
    return {
        "slopes": effects,
        "predictive": fit,
        "agreement": corr,
        "sharedWriters": shared,
        "reports": len(y),
        "writers": len(set(writer)),
        "word": "kept"
        if t["lo"] > 0
        else "gone"
        if t["hi"] <= 0 or (-0.05 < t["lo"] and t["hi"] < 0.05)
        else "could not say",
        "sourceWord": op.word(fit, m, mc),
        "margins": [m, mc],
        "pins": {
            "original": ORIGINAL,
            "source": lane.pin(src),
            "events": lane.pin(archive),
            "order": lane.pin(order),
            "classification": lane.pin(census),
            "operator": lane.pin(Path(op.__file__)),
            "calibration": SOURCE_CAL,
            "text": lane.pin(text),
        },
    }
