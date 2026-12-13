"""Run a registered made world in its own output folder after the host replay."""

import csv
import os
import sys

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cpu import guarded_child
from w39_week42_topup import BUNDLE_PIN


def calibrate(week, name, dest, check):
    host = "workstation" if os.name == "nt" else "spark"
    qual = week / "cards" / ("TP182-qualify-" + host) / "result.json"
    evidence = lane.read(qual)
    if name.startswith("TP173-cal-"):
        script, operator = "adds", "lead"
        bind = "TP173-bind-" + name.removeprefix("TP173-cal-")
    elif name == "TP174-cal":
        script, operator, bind = "diff", "diff", "TP174-bind"
    else:
        script, operator, bind = "events", "blocks", "TP175-bind"
    test = evidence["selftests"]["operators"][operator]
    lines = evidence["replay"]["lines"]
    dependencies = {"binding": lane.pin(week / "cards" / bind / "result.json"),
                    "qualification": lane.pin(qual), "script": lane.pin(week / "bundle43" / f"pf_{script}.py")}
    if evidence["bundlePin"] != BUNDLE_PIN:
        raise ValueError("Qualification used another bundle")
    require_pin(week / "bundle43/ops" / f"op_{operator}.py", test["sha256"])
    replayed = any(line.startswith(f"pf_{script}.txt: " + state)
                   for line in lines for state in ("identical", "within one run", "differs"))
    if not test["passed"] or not replayed:
        return {"state": "blocked", "reason": "The required operator or replay failed.", "pins": dependencies}
    data = lane.read(week / "cards" / bind / "result.json")
    if script == "adds":
        settings = {k: v for k, v in data["settings"].items() if k.startswith("PF_")}
        if not data["scriptAcceptsWeights"]:
            return {"state": "blocked", "settings": settings, "pins": dependencies,
                    "reason": "The measured coefficient is negative. The supplied script rejects negative weights."}
    elif script == "diff":
        counts = sorted(row["events"] for row in data["feelings"].values())
        settings = {"PF_EVENTS": ",".join(str(v) for v in counts[:2])}
    else:
        settings = data["calibration"]
    output = dest / f"pf_{script}.tsv"
    partial = output.with_suffix(".partial")
    env = {k: v for k, v in os.environ.items() if not k.startswith("PF_")}
    env.update({k: str(v) for k, v in settings.items()})
    env.update(PF_PROCS="1", PF_OUT=str(partial), OPENBLAS_NUM_THREADS="1",
               OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    rc = guarded_child([sys.executable, "-B", str(week / "bundle43" / f"pf_{script}.py")], check, env=env)
    if rc or not partial.is_file():
        raise RuntimeError("Calibration failed: " + name)
    text = partial.read_text(encoding="utf8").splitlines()
    footer = [line for line in text if line.startswith("#")]
    rows = list(csv.DictReader([line for line in text if line and not line.startswith("#")], delimiter="\t"))
    if not rows or not footer:
        raise ValueError("Missing calibration table or margins")
    partial.replace(output)
    return {"state": "complete", "pins": dependencies, "settings": settings,
            "tablePin": lane.pin(output), "table": rows, "notes": footer}
