"""Tier one. Keep all three marginal sham rates visible next to the joint screen."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_tp260_cal import shams

HOST = "W"
NEEDS = ("TP260-cal",)


def run(w, root, check):
    old = lane.read(root / "results/TP260-cal.json")["result"]
    assert old["panels"] == 200 and old["operator"] == lane.pin(
        Path(__file__).with_name("r45_voice.py")
    )
    rows = []
    for i in range(200, 1000):
        if i % 10 == 0:
            check()
        r = np.random.default_rng(seed(f"TP260:sham:{i}"))
        a, b = r.normal(size=(2, 32, 20, 14))
        rows.append(shams(r, a, b))
    counts = np.sum(rows, axis=0)
    wins = int(sum(a and b for a, b, _ in rows))
    joint = old["falseBoth"] + wins
    return {
        "eligible": joint <= 50,
        "panels": 1000,
        "newFalseBoth": wins,
        "falseBoth": joint,
        "newMarginals": counts.tolist(),
        "marginals": (counts + old["marginals"]).tolist(),
    }
