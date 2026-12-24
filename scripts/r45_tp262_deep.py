"""Tier one. Preserve paired innovations and all previous calls."""

from pathlib import Path

import word_table_lane as lane
from r45_tp262_cal import bank

HOST = "B"
NEEDS = ("TP262-cal",)


def run(w, root, check):
    assert (
        lane.pin(Path(__file__).with_name("r45_tp262_cal.py"))
        == "039ff0ca1d9b87ca7bba537adee88556cfbdfd7a7aee62f12ee494a9861f4753"
    )
    old = lane.read(root / "results/TP262-cal.json")["result"]
    assert old["perArm"] == 200 and all(v["qualified"] for v in old["arms"].values())
    new = bank(check, 200, 1000)
    total = {}
    for k, v in old["arms"].items():
        total[k] = {u: v[u] + new["arms"][k][u] for u in ("false", "planted")}
        total[k]["qualified"] = total[k]["false"] <= 50
    return {
        "eligible": all(t["qualified"] for t in total.values()),
        "new": new,
        "pooled": total,
        "perArm": 1000,
    }
