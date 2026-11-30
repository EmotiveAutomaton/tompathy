"""Register the second week block from Block 1's verified terminal states."""

import json
from pathlib import Path

import w39_register as reg

LOCAL = ("prepare-carry", "upload-carry", "prepare-TP75-blog-agreement")
REPLAYS = {"replay-settings", "replay-settings_ext", "replay-slopes"}


def register():
    dest = reg.ROOT / "docs/exchange/r39/block-02"
    block = 2
    if (reg.WEEK / "blocks/2/armed.json").exists():
        raise ValueError("Block 2 already armed")
    captured = json.loads((reg.WEEK / "close1-spark.json").read_text(encoding="utf-8-sig"))
    packet, bundle = reg.freeze(block, dest)
    for lane in ("workstation_gpu", "workstation_cpu", "spark_cpu", "spark_gpu"):
        plan = reg.build(lane, packet, bundle, block, dest)
        if lane == "workstation_gpu":
            if plan["units"] or not (reg.WEEK / "workstation-gpu-hold.json").is_file():
                raise ValueError("Workstation GPU must remain parked")
        elif lane == "workstation_cpu":
            candidates = {u["id"]: u for u in plan["units"]}
            plan["units"] = [candidates[i] for i in LOCAL]
            if any(Path(p).exists() for u in plan["units"] for p in u["expected"]):
                raise ValueError("Prior local output requires reconciliation")
        else:
            previous = captured[lane]["status"]["units"]
            plan["units"] = [u for u in plan["units"] if previous.get(u["id"], {}).get("state") != "done"
                             and u["id"] not in ("Q38-embeddings", "card-TP99")]
            for unit in plan["units"]:
                unit["needs"] = [n for n in unit["needs"] if previous.get(n, {}).get("state") != "done"]
                if previous.get(unit["id"], {}).get("state") == "failed":
                    unit["crossBlockRetry"] = 1
            if lane == "spark_cpu":
                plan["environment"]["W39_PINNED_REPLAY"] = "1"
                # Repair admissions first, then start ready cards before the long sensitivity replays.
                plan["units"].sort(key=lambda u: (0 if u["id"].startswith("source-") else
                                                  2 if u["id"] in REPLAYS else 1))
            if lane == "spark_gpu":
                # Dispatchers resume the saved filler prefix only while listed work waits.
                for unit in plan["units"]:
                    if unit["id"] == "Q45":
                        unit["resume"] = "Original pinned B-need rows and ordered roster; validate before append."
        ids = set()
        for u in plan["units"]:
            if u["id"] in ids or set(u["needs"]) - ids:
                raise ValueError("Repeated or misordered unit")
            ids.add(u["id"])
        reg.dump(dest / (lane + ".json"), plan)
        print(lane, len(ids), sum((u["estimatedHours"] or 0) for u in plan["units"] if not u["filler"]))


if __name__ == "__main__":
    register()
