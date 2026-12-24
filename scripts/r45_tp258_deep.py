"""Tier one. Extend the original three 100-panel worlds to 1,000 each."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_tp258_cal import panel

HOST = "B"
NEEDS = ("TP258-encode",)


def run(w, root, check):
    assert (
        lane.pin(Path(__file__).with_name("r45_tp258_cal.py"))
        == "f5db522a94a965a88abf8b80e51d3de645837579433f643edb519ac3ae06bdf6"
    )
    # Counts already published in R45-TP258-cal. Check again on filing.
    old = {"null": [0, 0], "shiftBoth": 100, "recovery": [28, 100, 100]}
    dest = root / "reserve1" / "258"
    dest.mkdir(exist_ok=True, parents=True)
    total = {}
    parity = 0.0
    for world in ("glass", "shift", "plant"):
        stats = []
        for i in range(100, 1000, 10):
            check()
            p = dest / f"{world}-{i}.json"
            if not p.exists():
                lane.write(
                    p,
                    {
                        "first": i,
                        "world": world,
                        "values": [panel(world, j) for j in range(i, i + 10)],
                    },
                )
            block = lane.read(p)
            assert (
                block["first"] == i
                and block["world"] == world
                and len(block["values"]) == 10
            )
            stats.extend(block["values"])
            lane.write(
                root / "TP258-deep-progress.json", {"world": world, "completed": i + 10}
            )
        gains = np.asarray([[r["gains"] for r in row] for row in stats])
        assert np.isfinite(gains).all()
        if world == "glass":
            added = (gains[:, 0, :2] >= 0.005).sum(0)
            prior = old["null"]
        elif world == "shift":
            added = np.array([(gains[:, 0, 2:4] >= 0.005).all(1).sum()])
            prior = [old["shiftBoth"]]
        else:
            added = (gains[:, :, 1] >= 0.005).sum(0)
            prior = old["recovery"]
        total[world] = {
            "added": added.tolist(),
            "all": (added + prior).tolist(),
            "maxClamp": max(z["clamp"] for row in stats for z in row),
            "maxCov": max(z["cov"] for row in stats for z in row),
        }
    for i in range(20):
        check()
        rng = np.random.default_rng(seed(f"TP258-QR-v-SVD:{i}"))
        x = rng.normal(size=(500, 38))
        y = rng.normal(size=500)
        u, d, v = np.linalg.svd(x, full_matrices=False)
        for penalty in (0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0):
            qr = np.linalg.qr(
                np.vstack([x, np.sqrt(penalty) * np.eye(38)]), mode="reduced"
            )
            est = np.linalg.solve(qr[1], qr[0][: len(y)].T @ y)
            parity = max(
                parity,
                float(np.max(abs(est - v.T @ ((d / (d * d + penalty)) * (u.T @ y))))),
            )
    a, b, c = total["plant"]["all"]
    return {
        "eligible": max(total["glass"]["all"]) <= 100
        and total["shift"]["all"][0] >= 800
        and a <= b <= c
        and b >= 800
        and max(x["maxClamp"] for x in total.values()) < 1e-6,
        "worlds": total,
        "parent": "b6999aaf609a5ef25bfcadf9c995f8f02f2c4c39299a3b6357dd49fe756480af",
        "panelsPerWorld": 1000,
        "solverDelta": parity,
        "review": parity > 1e-10,
    }
