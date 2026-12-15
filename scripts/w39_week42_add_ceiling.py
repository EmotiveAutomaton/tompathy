"""Bound the display count using the fixed necessary condition on the original operator."""



import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup_reread import MANIFEST


def upper(row):
    if row["call"] in ("adds", "void"):
        return 1
    if row["call"] != "unavailable" or row["operatorVerdict"] != "met":
        return 0
    return int(row["add"] is None or row["add"]["est"] >= 0)


def measure(week, check):
    spec = lane.read(week.parents[1] / "scripts/w39_week42_add_ceiling.json")
    source = week / "cards/TP173-reread/result.json"
    require_pin(source, spec["parentPin"])
    parent = lane.read(source)
    bindings = lane.read(week / MANIFEST)["files"]
    output = {}
    for row in parent["panels"]:
        if not row["unit"].startswith("TP160-") or row["form"] != "registered" or row["score"] != "mean":
            continue
        check()
        binding = bindings[row["unit"]]
        path = week.parents[1] / binding["path"]
        require_pin(path, binding["sha256"])
        if row["panel"] != lane.read(path)["aggregate"]["primary"]:
            continue
        key = row["source"]
        if key in output or row["call"] != parent["primaryBySource"][key]:
            raise ValueError("Primary source differs from the registered reread")
        output[key] = dict(row, possible=upper(row))
    if len(output) != 8:
        raise ValueError("Eight primary comparisons are required")
    return {"sources": output, "ceiling": sum(row["possible"] for row in output.values()),
            "parentPin": spec["parentPin"]}
