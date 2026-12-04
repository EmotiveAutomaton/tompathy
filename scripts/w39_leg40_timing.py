"""TP123's bridge from the two new report judgments to last week's sentence-derived timing."""

import json

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_anxiety_loss import agreed
from w39_leg40 import write
from w39_rosters import Q36_ORDER, copied, pilot
from w39_source import WAVES

VALUES = ("neither", "ahead", "landed")


def paired_timing(week, items):
    values, pins = [], {}
    for job, role in (("Q53", "B"), ("G29", "W")):
        folder = week / "jobs" / job
        rec = lane.read(folder / "done.json")
        require_pin(folder / "rows.jsonl", rec["rowsPin"])
        pins[job] = lane.pin(folder / "done.json")
        codes = []
        with (folder / "rows.jsonl").open(encoding="utf8") as file:
            for item, row in zip(items, map(json.loads, file), strict=True):
                if item["id"] != row["id"]:
                    raise ValueError("Timing order differs from the source")
                answer = row["values"][role + "-r40_timing"]
                codes.append(
                    VALUES.index(answer["timing"]) if answer is not None else -1
                )
        values.append(np.array(codes))
    return np.column_stack(values), pins


def compare(old, new):
    ok = (old >= 0) & (new >= 0)
    counts = np.bincount(3 * old[ok] + new[ok], minlength=9).reshape(3, 3)
    n = int(counts.sum())
    chance = int(counts.sum(0) @ counts.sum(1))
    denom = n * n - chance
    return {
        "pairs": n,
        "matrix": counts.tolist(),
        "kappa": (int(counts.trace()) * n - chance) / denom if denom else None,
    }


def bridge(week, check):
    waves, sample = copied(week, WAVES), pilot(week)
    both, pins = paired_timing(week, waves + sample)
    panel = both[len(waves) :]
    meta = lane.read(week / "copies/key-timing.json")
    path = week / "copies" / meta["file"]
    require_pin(path, meta["pin"])
    old = {}
    with np.load(path, allow_pickle=False) as d:
        for name in ("ed", "envent"):
            old.update(zip(d[name + "Ids"].tolist(), d[name + "Timing"], strict=True))
    prior = np.array([old[r["id"]] for r in sample], dtype=np.int64)
    agreed_old, agreed_new = agreed(*prior.T), agreed(*panel.T)
    check()
    results = {
        "agreed": compare(agreed_old, agreed_new),
        "B": compare(prior[:, 0], panel[:, 0]),
        "W": compare(prior[:, 1], panel[:, 1]),
        "agreedChat": compare(agreed_old[:1000], agreed_new[:1000]),
        "agreedEvents": compare(agreed_old[1000:], agreed_new[1000:]),
    }
    value = results["agreed"]["kappa"]
    write(
        week / "cards/TP123-bridge/result.json",
        {
            "card": "TP123-bridge",
            "counts": {
                "waves": len(waves),
                "pilot": len(sample),
                "newTimingAgreedWaves": int(np.sum(agreed(*both[: len(waves)].T) >= 0)),
                "newTimingAgreedPilot": int(np.sum(agreed_new >= 0)),
                "oldTimingAgreedPilot": int(np.sum(agreed_old >= 0)),
            },
            "tables": results,
            "labels": list(VALUES),
            "pilotOrder": Q36_ORDER,
            "sourceReceipts": pins,
            "oldTimingPin": meta["pin"],
            "crossSourceDescriptive": value is None or value < 0.6,
            "rule": "For the primary bridge both readers must agree within each method. Per-reader results use that reader's available marks. Neither is a valid category; missing, mixed and disagreeing timing is excluded.",
        },
    )
    return 0
