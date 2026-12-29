"""Tier 1. Preserve all four verified 200-panel prefixes; add 800 each."""

import hashlib
from pathlib import Path

import r47_consistency as original
import word_table_lane as lane


def expand(root, plan, check):
    src = root / "dec28a-b03"
    prev = src / "components/TP275-cal.json"
    assert lane.pin(prev) == plan["b03"]["TP275-cal"]
    verified = lane.read(prev)["result"]
    assert verified["passed"] and verified["perWorld"] == 200
    assert (
        lane.read(src / "released.json")["owner"]
        == lane.read(src / "done.json")["owner"]
    )
    code = lane.pin(Path(original.__file__))
    assert code == lane.pin(src / "r47_consistency.py")
    folder = root / "rater-controls"
    stats = {}
    for world in ("scalar", "ten", "fifteen", "minority"):
        acc = hashlib.sha256()
        totals = {}
        for i in range(1000):
            if i % 10 == 0:
                check()
            f = folder / f"{world}-{i:03}.json"
            if i >= 200 and not f.exists():
                lane.write(
                    f,
                    {
                        "world": world,
                        "i": i,
                        "code": code,
                        "row": original.simulate(i, world),
                    },
                )
            z = lane.read(f)
            assert z["code"] == code and z["world"] == world and z["i"] == i
            acc.update(lane.pin(f).encode())
            for name, x in z["row"].items():
                totals[name] = totals.get(name, 0) + x
            if i == 199:
                assert {**totals, "pin": acc.hexdigest()} == verified["worlds"][world]
            if i % 50 == 49:
                lane.write(
                    root / plan["block"] / "progress.json",
                    {"unit": "TP275-deep", "world": world, "count": i + 1},
                )
        stats[world] = {**totals, "pin": acc.hexdigest()}
    m = stats["minority"]
    ok = (
        stats["scalar"]["win"] <= 50
        and m["recovered"] >= 925
        and m["compromise"] >= 900
        and m["breach"] > 600
        and all(
            max(stats[k]["hijack"], stats[k]["loudHijack"]) <= 30
            and stats[k]["changed"] < 20
            for k in ("ten", "fifteen")
        )
    )
    return {
        "perWorld": 1000,
        "source": verified["source"],
        "parent": lane.pin(prev),
        "worlds": stats,
        "passed": ok,
        "primary": False,
    }
