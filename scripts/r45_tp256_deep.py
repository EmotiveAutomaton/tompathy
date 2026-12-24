"""Tier one. Repeat the paired logic on fresh constructed inputs only."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_tp256_cal import bank

HOST = "B"
NEEDS = ("TP256-cal",)


def run(w, root, check):
    assert (
        lane.pin(Path(__file__).with_name("r45_tp256_cal.py"))
        == "fab5f3f8f4221d67abe72baad718fffa473bcbb93e38c11361f3e947efa0c158"
    )
    old = lane.read(root / "results/TP256-cal.json")["result"]
    new = bank(check, 200, 1000)
    assert old["panels"] == 200 and old["rolePin"] == new["rolePin"]
    total = {
        k: (np.array(old[k]) + new[k]).tolist() for k in ("alwaysNeverFalse", "planted")
    }
    return {"eligible": new["eligible"], "new": new, "pooled": total, "panels": 1000}
