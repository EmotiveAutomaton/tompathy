"""TP123. Compare ahead and landed reports within reader B's need and direction strata."""

from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy import sparse
from w39_anxiety_loss import agreed, outside_tags, standardized
from w39_cards import CHANNELS
from w39_carry import load
from w39_frozen import Q21, REG
from w39_key_events import arm_inputs, intercept
from w39_leg40 import write
from w39_leg40_timing import paired_timing
from w39_leg40_topics import marks
from w39_rosters import copied, pilot
from w39_source import WAVES
from w39_waves import frozen


def panels(week, check):
    folder, source = load(week)
    timing = lane.read(week / "copies/key-timing.json")
    old = week / "copies" / timing["file"]
    require_pin(old, timing["pin"])
    ids = np.load(folder / "envent-ids.npy", allow_pickle=False)
    with np.load(old, allow_pickle=False) as d:
        if not np.array_equal(ids, d["enventIds"]):
            raise ValueError("Event timing order differs")
        when = agreed(*d["enventTiming"].T)
    with np.load(folder / "envent-mark.npz", allow_pickle=False) as d:
        x, tags, weight, score, writer, mark = (
            d[k] for k in ("x", "tags", "channels", "scores", "writer", "mark")
        )
    event = {
        "x": x,
        "tags": tags,
        "weight": weight,
        "score": score,
        "writer": writer,
        "key": arm_inputs(when, mark),
        "kind": np.zeros(len(x), int),
        "labels": source["panels"]["envent"]["channels"],
    }

    rows, features = frozen(week, WAVES, ("ten", "x"), check)
    wave_items = copied(week, WAVES)
    if [r["id"] for r in rows] != [r["id"] for r in wave_items]:
        raise ValueError(
            "Worry Waves timing and frozen vectors have different ordering"
        )
    answers, _ = paired_timing(week, wave_items + pilot(week))
    need = marks(week, WAVES, rows, "B")
    need["timing"] = agreed(*answers[: len(rows)].T)
    require_pin(fit.ROOT / "registration.json", REG)
    model_path = fit.MODELS / "channels.npz"
    require_pin(
        model_path, lane.read(fit.ROOT / "registration.json")["models"]["channels.npz"]
    )
    q21 = fit.ROOT / "jobs/Q21"
    require_pin(q21 / "receipt.json", Q21)
    require_pin(
        q21 / "pride.npz", lane.read(q21 / "receipt.json")["outputs"]["pride.npz"]
    )
    with (
        np.load(model_path, allow_pickle=False) as d,
        np.load(q21 / "pride.npz", allow_pickle=False) as p,
    ):
        cols = np.arange(9)[d["active"]].tolist() + [9]
        weight = np.vstack((d["parameters"][:-1].T, p["theta"].reshape(-1)[:-1]))
    live = {
        "x": features["x"],
        "tags": tags,
        "weight": weight,
        "score": features["ten"][:, cols],
        "writer": np.array([r["writer"] for r in rows]),
        "key": need,
        "kind": np.unique([r["kind"] for r in rows], return_inverse=True)[1],
        "labels": [CHANNELS[j] for j in cols],
    }
    return {"live": live, "recall": event}


def matched_bootstrap(op, y, a, b, strata, writer, seed, expected, draws=2000):
    """Use the operator's original eligible strata and independently resample whole writers."""
    _, ix = np.unique(strata, return_inverse=True)
    _, who = np.unique(writer, return_inverse=True)
    n = int(ix.max()) + 1
    eligible = (np.bincount(ix[a], minlength=n) >= op.MIN_PER_CELL) & (
        np.bincount(ix[b], minlength=n) >= op.MIN_PER_CELL
    )
    if not eligible.any():
        return np.full(draws, np.nan)
    codes = np.cumsum(eligible) - 1
    counts = np.zeros((int(who.max()) + 1, int(eligible.sum()), 4))
    for mask, start in ((a, 0), (b, 2)):
        used = mask & eligible[ix]
        idx = (who[used], codes[ix[used]])
        np.add.at(counts[:, :, start], idx, 1)
        np.add.at(counts[:, :, start + 1], idx, y[used])

    def statistic(q):
        return op._strat_from(*(q[..., i] for i in range(4)))

    if not np.isclose(statistic(counts.sum(0)), expected, atol=1e-10):
        raise ValueError("Cross-source contrast differs from the filed source operator")
    rng = np.random.default_rng(seed)
    matrix = sparse.csr_matrix(counts.reshape(len(counts), -1).T)
    samples = []
    for start in range(0, draws, 100):
        size = min(100, draws - start)
        w = op._boot_counts(rng, len(counts), size)
        samples.append(statistic((matrix @ w.T).T.reshape(size, -1, 4)))
    return np.concatenate(samples)


def measure(week, check):
    import op_cell_contrast as op

    out = week / "cards/TP123-timing"
    tables, support, boot = {}, {}, {}
    seeds = np.random.SeedSequence(23).spawn(2)
    for (source, p), seed in zip(panels(week, check).items(), seeds, strict=True):
        x, weight, key = p["x"], p["weight"], p["key"]
        for w, prob in zip(weight, p["score"].T, strict=True):
            intercept(x, w, prob)
        weight = outside_tags(weight, p["tags"])
        y = standardized(x @ weight.T)
        ok = (key["need"] >= 0) & (key["direction"] >= 0)
        a, b = ok & (key["timing"] == 1), ok & (key["timing"] == 2)
        strata = np.unique(
            np.column_stack((key["need"], key["direction"], p["kind"])),
            axis=0,
            return_inverse=True,
        )[1].reshape(-1)
        support[source] = {
            "rows": len(x),
            "writers": len(np.unique(p["writer"])),
            "ahead": int(a.sum()),
            "landed": int(b.sum()),
            "noAgreedTiming": int((key["timing"] < 0).sum()),
            "neither": int((key["timing"] == 0).sum()),
            "missingStrata": int((~ok).sum()),
            "available": p["labels"],
            "unavailable": [k for k in CHANNELS if k not in p["labels"]],
        }
        rotated = []
        for j in range(200):
            if j % 20 == 0:
                check()
            rotated.append(heads(weight, "TP123", "rot", j))
        rotated = np.stack(rotated)
        tables[source] = {}
        for col, ch in enumerate(p["labels"]):
            check()
            cell = out / "cells" / (source + "-" + ch + ".json")
            if not cell.exists():
                null = standardized(x @ rotated[:, col, :].T).T
                result = op.run(
                    y[:, col], a, b, strata, p["writer"], y_rot=null, B=2000, seed=23
                )
                write(
                    cell,
                    {"result": result, "call": op.verdict(result, "higher")["word"]},
                )
            row = lane.read(cell)
            tables[source][ch] = row
            if ch == "FEAR" and not row["result"]["void"]:
                boot[source] = matched_bootstrap(
                    op,
                    y[:, col],
                    a,
                    b,
                    strata,
                    p["writer"],
                    seed,
                    row["result"]["strat"],
                )
    diff = {}
    for ch in CHANNELS:
        if all(
            ch in tables[src] and not tables[src][ch]["result"]["void"]
            for src in tables
        ):
            diff[ch] = (
                tables["live"][ch]["result"]["strat"]
                - tables["recall"][ch]["result"]["strat"]
            )
    interval, valid_draws, other_range = None, 0, None
    if len(boot) == 2:
        delta = boot["live"] - boot["recall"]
        valid_draws = int(np.isfinite(delta).sum())
        if valid_draws:
            interval = np.nanpercentile(delta, [2.5, 97.5]).tolist()
    other = [v for k, v in diff.items() if k != "FEAR"]
    if other:
        other_range = [min(other), max(other)]
    bridge = week / "cards/TP123-bridge/result.json"
    proof = lane.read(bridge)
    write(
        out / "result.json",
        {
            "card": "TP123-timing",
            "counts": support,
            "tables": tables,
            "differences": diff,
            "fearInterval": interval,
            "independentWriterDraws": valid_draws,
            "otherRange": other_range,
            "fearWithinOtherRange": other_range[0] <= diff["FEAR"] <= other_range[1]
            if other_range and "FEAR" in diff
            else None,
            "bridgePin": lane.pin(bridge),
            "bridgeKappa": proof["tables"]["agreed"]["kappa"],
            "crossSourceDescriptive": proof["crossSourceDescriptive"],
            "operatorPin": lane.pin(Path(op.__file__)),
            "limit": "Worry Waves asks about worry. Timing is a whole-report judgment there and a sentence-derived judgment in recalled events.",
        },
    )
    return 0
