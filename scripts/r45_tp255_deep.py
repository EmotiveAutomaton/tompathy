"""Tier one. A separate shard namespace, no original panel re-execution."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_tp255_cal import bank

HOST = "B"
NEEDS = ("TP255-cal",)


def run(w, root, check):
    prior = lane.read(root / "results/TP255-cal.json")["result"]
    assert prior["panelsPerBank"] == 200
    assert lane.pin(Path(__file__).with_name("r45_stats.py")) == prior["operator"]
    assert (
        lane.pin(Path(__file__).with_name("r45_tp255_cal.py"))
        == "2c451d09f3aee5b229fe69620812cd484d4971f3e1ec8f50a72ebc0371faf504"
    )
    dest = root / "reserve1"
    dest.mkdir(exist_ok=True)
    new = bank(dest, check, 200, 1000)
    total = {}
    for k, row in prior["panels"].items():
        assert row["passes"]
        t = {
            a: (np.array(row[a]) + new["panels"][k][a]).tolist()
            for a in ("confound", "degenerate", "planted")
        }
        x, y = t["confound"][0], t["degenerate"][0]
        a, b, c = t["planted"]
        t["passes"] = max(x, y) <= 50 and x + y <= 90 and a <= b <= c and b >= 800
        total[k] = t
    return {
        "eligible": all(v["passes"] for v in total.values()),
        "prior": prior["shards"],
        "new": new,
        "pooled": total,
        "panelsPerBank": 1000,
    }
