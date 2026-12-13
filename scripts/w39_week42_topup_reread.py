"""Apply source-specific TP173 margins to the published TP160 and TP163 aggregates."""

import importlib.util
import math
import os

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup import BUNDLE_PIN, PACKET_PIN

SOURCES = ("stories", "coso", "negotiation", "forum", "talk", "waves-events", "events", "support", "waves")
OLDER = {
    "TP163-TP94a": "waves", "TP163-TP94b": "waves", "TP163-TP94g": "waves",
    "TP163-TP95": "events", "TP163-TP92a": "support", "TP163-TP92b": "support",
    "TP163-TP119-support": "support", "TP163-TP119-waves": "waves",
}
MANIFEST = "week42/inputs/add-reread/manifest.json"


def calibration_unit(source):
    suffix = "-census" if source in ("stories", "talk") else ""
    return "TP173-cal-" + source + suffix


def parents(full_talk):
    heads = {f"TP160-{s}": s for s in SOURCES if s not in ("waves", "waves-events", "talk")}
    heads["TP160-talk" if full_talk else "TP160-talk-early"] = "talk"
    heads["TP160-waves"] = "waves-events"
    return {**heads, **OLDER}


def prepare(week, repo):
    """Bind publicly landed aggregate files once all nine calibration dispositions exist."""
    archive = repo / "docs/exchange/r42"
    full_talk = any(archive.glob("block-*/results/TP160-talk.json"))
    names = list(parents(full_talk)) + [calibration_unit(s) for s in SOURCES]
    files = {}
    for name in names:
        matches = sorted(archive.glob(f"block-*/results/{name}.json"))
        if len(matches) != 1:
            raise ValueError(f"Expected one landed aggregate for {name}, found {len(matches)}")
        path = matches[0]
        envelope = lane.read(path)
        if envelope["unit"] != name or envelope["aggregate"]["unit"] != name:
            raise ValueError("Aggregate identity differs for " + name)
        require_pin(path.parents[1] / "armed.json", envelope["armPin"])
        files[name] = {"path": path.relative_to(repo).as_posix(), "sha256": lane.pin(path),
                       "sourceReceiptPin": envelope["sourceReceiptPin"]}
    manifest = {"fullTalk": full_talk, "files": files}
    dest = week / MANIFEST
    if dest.exists():
        if manifest != lane.read(dest):
            raise ValueError("A source changed after the TP173 reread was bound")
    else:
        dest.parent.mkdir(exist_ok=True, parents=True)
        lane.write(dest, manifest)
    return manifest


def calibration(data):
    if data["bundlePin"] != BUNDLE_PIN or data["packetPin"] != PACKET_PIN:
        raise ValueError("Unbound TP173 calibration")
    if data["state"] == "blocked":
        return {"margin": None, "reason": data["reason"], "smallestRecovered": None}
    if data["state"] != "complete":
        raise ValueError("TP173 requires a terminal calibration disposition")
    footer = {cells[0]: cells[1:] for note in data["notes"]
              if len(cells := note.removeprefix("# ").split("\t")) >= 2}
    margin = float(footer["m_adds"][0])
    rows = data["table"]
    nulls = [float(row["adds_p95"]) for row in rows if float(row["bx"]) == 0]
    if not math.isfinite(margin) or not nulls or abs(max(0.0, *nulls) - margin) > 1e-6:
        raise ValueError("Printed margin differs from the source's null cells")
    planted = footer["smallest planted add recovered"][0]
    return {"margin": margin, "nullCell": footer["m_adds"][-1],
            "smallestRecovered": None if planted == "none in this table" else float(planted)}


def read_add(op, result, score, bound):
    verdict = op.verdict(result, "adds", score=score)
    value = (result.get("mean") or {}) if score == "mean" else result.get("scores", {}).get(score, {})
    cell = value.get("adds")
    margin = bound["margin"]
    if verdict["verdict"] == "void":
        call = "void"
    elif margin is None:
        call = "unavailable"
    elif verdict["verdict"] == "met" and cell["est"] >= margin:
        call = "adds"
    else:
        call = "could not say"
    return {"score": score, "add": cell, "margin": margin, "operatorVerdict": verdict["verdict"],
            "operatorReason": verdict["reason"], "call": call}


def panels(name, data):
    if name.startswith("TP160-"):
        for panel, result in data["panels"].items():
            for form, forecast in result["results"].items():
                yield panel, form, forecast, panel == data["primary"] and form == "registered"
    else:
        pairs = data.get("pairs", {"all": data})
        for panel, item in pairs.items():
            for form, forecast in item["forms"].items():
                yield panel, form, forecast, False


def display_count(calls):
    if len(calls) != 8:
        raise ValueError("Display requires the eight registered source panels")
    clear = calls.count("adds")
    unknown = sum(c in ("void", "unavailable") for c in calls)
    if clear >= 3:
        rule = "three or more sources clear"
    elif clear + unknown < 3:
        rule = "fewer than three sources can clear"
    else:
        rule = "unresolved at the available source margins"
    return {"cleared": clear, "unavailableOrVoid": unknown, "sources": 8, "rule": rule}


def reread(week, check):
    repo = week.parent.parent
    roster = lane.read(week / MANIFEST)
    sources = parents(roster["fullTalk"])
    expected = set(sources) | {calibration_unit(s) for s in SOURCES}
    if set(roster["files"]) != expected:
        raise ValueError("Reread scope differs from the registered sources")
    data = {}
    for name, f in roster["files"].items():
        check()
        path = (repo / f["path"]).resolve()
        if not path.is_relative_to((repo / "docs/exchange/r42").resolve()) or path.name != name + ".json":
            raise ValueError("Unexpected aggregate path for " + name)
        require_pin(path, f["sha256"])
        doc = lane.read(path)
        if doc["sourceReceiptPin"] != f["sourceReceiptPin"] or doc["unit"] != name:
            raise ValueError("Reread source binding differs")
        data[name] = doc["aggregate"]
    host = "workstation" if os.name == "nt" else "spark"
    qual = lane.read(week / "cards" / ("TP182-qualify-" + host) / "result.json")
    tested = qual["selftests"]["operators"]["lead"]
    opfile = week / "bundle43/ops/op_lead.py"
    if not tested["passed"] or qual["bundlePin"] != BUNDLE_PIN:
        raise ValueError("TP173 needs the qualifying lead selftest on this host")
    require_pin(opfile, tested["sha256"])
    spec = importlib.util.spec_from_file_location("topup_op_lead", opfile)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    bounds = {s: calibration(data[calibration_unit(s)]) for s in SOURCES}
    rows, main = [], {}
    for name, source in sources.items():
        check()
        for panel, form, forecast, primary in panels(name, data[name]):
            for score in ("mean", *forecast.get("scores", {})):
                row = read_add(op, forecast, score, bounds[source])
                rows.append({"unit": name, "source": source, "panel": panel, "form": form, **row})
                if primary and score == "mean":
                    main[source] = row["call"]
    return {"calibrations": bounds, "panels": rows, "primaryBySource": main,
            "displayCount": display_count(list(main.values())), "fullTalk": roster["fullTalk"],
            "sourcePins": {k:v["sourceReceiptPin"] for k,v in roster["files"].items()},
            "manifestPin": lane.pin(week / MANIFEST), "operatorPin": lane.pin(opfile),
            "limit": "Each margin applies to its own source. The eight-source count selects the display rule."}
