"""The registered two-category TP124 pilot gate. Both readers must answer the identical roster."""

import json

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_rosters import Q36_ORDER, pilot


def gate(week, check):
    items = pilot(week)
    counts = [[0, 0], [0, 0]]
    missing = {"B": 0, "W": 0, "both": 0}
    refs = {}
    answers = []
    for job, role in (("Q54", "B"), ("G30", "W")):
        root = week / "jobs" / job
        done = lane.read(root / "done.json")
        refs[job] = lane.pin(root / "done.json")
        require_pin(root / "rows.jsonl", done["rowsPin"])
        with (root / "rows.jsonl").open(encoding="utf8") as stream:
            labels = []
            for item, obs in zip(items, map(json.loads, stream), strict=True):
                if obs["id"] != item["id"]:
                    raise ValueError("TP124 pilot ordering differs")
                ans = obs["values"][role + "-r40_close_hurting"]
                if ans is not None and ans.get("close_hurting") not in (
                    "hurting",
                    "close",
                    "none",
                ):
                    raise ValueError("TP124 response outside the frozen choices")
                labels.append(
                    None if ans is None else int(ans["close_hurting"] == "hurting")
                )
            answers.append(labels)
    check()
    for b, w in zip(*answers, strict=True):
        if b is None or w is None:
            missing["B"] += b is None
            missing["W"] += w is None
            missing["both"] += b is None and w is None
        else:
            counts[b][w] += 1
    n = sum(map(sum, counts))
    expected = sum(sum(counts[i]) * sum(r[i] for r in counts) for i in range(2))
    observed = n * (counts[0][0] + counts[1][1])
    k = (observed - expected) / (n * n - expected) if n * n > expected else None
    value = {
        "card": "TP124-gate",
        "rows": len(items),
        "usable": n,
        "matrixBRowsWColumns": counts,
        "order": ["close or none", "hurting"],
        "missing": missing,
        "threshold": 0.6,
        "kappa": k,
        "passed": k is not None and k >= 0.6,
        "pilotRoster": Q36_ORDER,
        "sourceReceipts": refs,
    }
    write(week / "cards/TP124-gate/result.json", value)
    return 0
