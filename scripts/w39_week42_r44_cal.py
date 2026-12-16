"""Round 44 calibrations. Immutable, independently named tables and measured wall times."""
import csv
import math
import os
import sys
import time
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cpu import guarded_child
from w39_week42_r44 import BUNDLE_PIN


def shapes(previous, calibrated):
    """Recover the signed single-outcome fit or the noise-adjusted RMS over outcomes."""
    coeff = list(previous["coefficients"].values())
    old = {k: v for k, v in previous["settings"].items() if k.startswith("PF_")}
    if not coeff or not 0 < old["PF_REL"] <= 1:
        raise ValueError("Missing coefficients or agreement")
    def rms(col):
        return math.sqrt(math.fsum(v[col] ** 2 for v in coeff) / len(coeff))
    a, b = rms("pleasantness") / math.sqrt(old["PF_REL"]), rms("length")
    scale = math.sqrt(.5 / (a*a + b*b)) if a*a + b*b > .5 else 1.
    bv, bl = a * scale, b * scale
    same = all(round(abs(old[k]), 3) == round(v, 3) for k, v in [("PF_BV", bv), ("PF_BL", bl)])
    if len(coeff) == 1 and not same:
        raise ValueError("Single response failed to reproduce prior magnitude")
    reuse = (len(coeff) == 1 or same) and calibrated["state"] == "complete"
    if reuse and not all(calibrated["settings"][k] == v for k, v in old.items()):
        raise ValueError("Old calibration does not match source")
    return {"old": old, "scores": len(coeff), "scale": scale, "reuse": reuse,
            "settings": dict(old, PF_BL=bl, PF_BV=bv), "sameThreeDecimals": same,
            "tablePin": calibrated.get("tablePin") if reuse else None}


def labels(census, form):
    valid = census["valid"]
    counts = valid["expect"]
    n = sum(counts.values())
    yes = valid["cause"]["2"] + valid["cause"]["3"]
    if form == "coping":
        yes = valid["coping"]["1"]
    div = "coping" if form == "coping" else "cause"
    return {"PF_NW": census["respondents"], "PF_SHARE": yes / sum(valid[div].values()),
            "PF_CUM3": f"{counts['1']/n},{(counts['1']+counts['2'])/n}",
            "PF_MISS": census["missing"][form] / census["rows"]}


def configuration(week, name):
    if name.startswith("TP184-cal-"):
        file = Path(__file__).with_name("w39_week42_r44_settings.json")
        recipe = lane.read(file)["sources"][name.removeprefix("TP184-cal-")]
        if recipe["reuse"]:
            raise ValueError("Prior measured calibration is retained")
        return "adds", "lead", recipe["settings"], {"settings": lane.pin(file)}
    if name in ("TP185-cal-cause", "TP185-cal-expect", "TP185-cal-coping"):
        bind = week / "cards/TP185-bind/result.json"
        table = week / "cards/TP185-coping-table/result.json"
        form = name.split("-")[-1]
        if form == "coping" and (lane.read(table)["powerless"] != 1 or lane.read(table)["sourcePin"] != lane.pin(bind)):
            raise ValueError("Coping names are not bound")
        return "labels", "pairs", labels(lane.read(bind), form), {"bind": lane.pin(bind), "table": lane.pin(table)}
    if name in ("TP186-b-cal", "TP189-cal"):
        size = "1096,1096" if name == "TP186-b-cal" else "550,550"
        return "diff", "diff", {"PF_EVENTS": size}, {}
    if name in ("TP186-cal-full", "TP186-cal-on"):
        file = week / "cards/TP186-bind/result.json"
        data = lane.read(file)
        if name.endswith("-on") and not data["matched"]:
            raise ValueError("Unmatched onlookers")
        return "kinds", "blocks", data["settings"], {"bind": lane.pin(file)}
    raise ValueError("No calibration registered: " + name)


def calibrate(week, name, dest, check):
    start = time.monotonic()
    host = "workstation" if os.name == "nt" else "spark"
    path = week / "cards" / ("TP183-qualify-" + host) / "result.json"
    evidence = lane.read(path)
    bundle = week / "bundle44"
    script, operator, settings, inputs = configuration(week, name)
    test = evidence["selftests"]["operators"][operator]
    require_pin(bundle / "ops" / f"op_{operator}.py", test["sha256"])
    if evidence["bundlePin"] != BUNDLE_PIN:
        raise ValueError("Changed preflight")
    lines = evidence["replay"]["lines"]
    replayed = any(x.startswith(f"pf_{script}.txt: " + state) for x in lines
                   for state in ("identical", "within one run", "differs"))
    pins = dict(inputs, script=lane.pin(bundle / f"pf_{script}.py"), operator=test["sha256"],
                qualification=lane.pin(path))
    if not test["passed"] or not replayed:
        return {"state": "blocked", "reason": "Required operator or table failed", "pins": pins}
    if name == "TP186-cal-on":
        full = week / "cards/TP186-cal-full/result.json"
        both = lane.read(full)
        if both["state"] != "complete" or both["settings"] != settings or both["pins"] != pins:
            raise ValueError("Paired simulation not reusable")
        return {k: both[k] for k in ("settings", "tablePin", "table", "notes", "pins", "state")} | {
            "seconds": time.monotonic()-start, "jointRun": lane.pin(full), "design": "ON"}
    env = {k: v for k, v in os.environ.items() if not k.startswith("PF_")}
    file = dest / f"pf_{script}.tsv"
    partial = file.with_suffix(".partial")
    if file.exists() or partial.exists():
        raise ValueError("Preserve existing simulation before continuing")
    env.update({k: str(v) for k, v in settings.items()})
    env.update(PF_PROCS="1", PF_OUT=str(partial), OPENBLAS_NUM_THREADS="1",
               OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    cmd = [sys.executable, "-B", str(bundle / f"pf_{script}.py")]
    if guarded_child(cmd, check, env=env) or not partial.is_file():
        raise RuntimeError("Calibration did not finish: " + name)
    lines = partial.read_text(encoding="utf8").splitlines()
    footer = [line for line in lines if line.startswith("#")]
    rows = list(csv.DictReader([ln for ln in lines if ln and not ln.startswith("#")], delimiter="\t"))
    if not rows or not footer or any(None in row for row in rows):
        raise ValueError("Missing calibration table or margins")
    partial.rename(file)
    return {"state": "complete", "pins": pins, "settings": settings,
            "tablePin": lane.pin(file), "table": rows, "notes": footer,
            "seconds": time.monotonic()-start}
