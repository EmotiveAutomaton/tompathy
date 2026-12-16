"""TP184. Reapply the registered lead rule to the frozen TP173 comparison roster."""

import importlib.util
import math
from pathlib import Path

import w39_week42_topup_reread as old
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44 import ADDENDUM_PIN, BUNDLE_PIN, PACKET_PIN

MANIFEST = "week42/inputs/r44-add-reread/manifest.json"
PRIOR = "7e1dc97b641d303d58657e06987c25f2a3e964c4eade59a65d468d584c1c61d1"
BIND = "d360c54946ccbd56f2aea517a866ddc9cd2aaac6dabead17db178192e3092465"


def units(settings):
    if set(settings) != set(old.SOURCES) or {
        s for s, x in settings.items() if x["reuse"]
    } != {"forum", "stories"}:
        raise ValueError(
            "TP184 needs seven new margins and the two registered retained ones"
        )
    return {
        s: old.calibration_unit(s) if x["reuse"] else "TP184-cal-" + s
        for s, x in settings.items()
    }


def prepare(week, repo):
    """Create a separate immutable roster only after all nine tables have landed."""
    archive = repo / "docs/exchange/r42"
    recipes = lane.read(Path(__file__).with_name("w39_week42_r44_settings.json"))[
        "sources"
    ]
    names = ["TP173-reread", "TP184-bind", *old.parents(True), *units(recipes).values()]
    files = {}
    for name in names:
        matches = list(archive.glob(f"block-*/results/{name}.json"))
        if len(matches) != 1:
            raise ValueError("Expected exactly one filed result for " + name)
        path = matches[0]
        doc = lane.read(path)
        require_pin(path.parents[1] / "armed.json", doc["armPin"])
        if doc["unit"] != name or doc["aggregate"]["unit"] != name:
            raise ValueError("Wrong input for " + name)
        files[name] = {
            "path": path.relative_to(repo).as_posix(),
            "sha256": lane.pin(path),
            "sourceReceiptPin": doc["sourceReceiptPin"],
        }
    if (
        files["TP173-reread"]["sourceReceiptPin"] != PRIOR
        or files["TP184-bind"]["sourceReceiptPin"] != BIND
    ):
        raise ValueError("Prior comparison or approved settings changed")
    path = week / MANIFEST
    if path.exists():
        if lane.read(path) != files:
            raise ValueError("Frozen TP184 inputs changed")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        lane.write(path, files)
    return files


def new_margin(data, expected):
    if (data["packetPin"], data["addendumPin"], data["bundlePin"]) != (
        PACKET_PIN,
        ADDENDUM_PIN,
        BUNDLE_PIN,
    ):
        raise ValueError("Mismatched TP184 registration")
    if data["state"] != "complete" or data["settings"] != expected:
        raise ValueError("Missing calibration or mismatched panel")
    rows = data["table"]
    null = [r for r in rows if float(r["bx"]) == 0]
    planted = [r for r in rows if float(r["bx"]) > 0]
    if (len(null), len(planted), len({r["cell"] for r in rows}), len(rows)) != (
        11,
        6,
        17,
        17,
    ):
        raise ValueError("Incomplete source grid")
    if any(
        int(r["n"]) != expected["PF_N"]
        or int(r["worlds"]) != (100 if float(r["bx"]) == 0 else 20)
        for r in rows
    ):
        raise ValueError("Changed panel size")
    notes = {
        z[0]: z[1:]
        for text in data["notes"]
        if len(z := text.removeprefix("# ").split("\t")) > 1
    }
    m = float(notes["m_adds"][0])
    first = next((r for r in planted if float(r["met_at_margin"]) >= 0.8), None)
    recovered = float(first["adds_med"]) if first else None
    printed = notes["smallest planted add recovered"][0]
    if (
        not math.isfinite(m)
        or m != max(0.0, *(float(r["adds_p95"]) for r in null))
        or recovered != (None if printed == "none in this table" else float(printed))
    ):
        raise ValueError("Table does not reproduce the printed margin or sensitivity")
    return {
        "margin": m,
        "nullCell": notes["m_adds"][-1],
        "smallestRecovered": recovered,
    }


def _key(row):
    return tuple(row[k] for k in ("unit", "source", "panel", "form", "score"))


def compare(op, sources, data, prior, bounds, check):
    originals = {_key(r): r for r in prior["panels"]}
    if len(originals) != len(prior["panels"]):
        raise ValueError("Duplicate prior comparison")
    rows, main = [], {}
    for name, source in sources.items():
        check()
        for panel, form, result, primary in old.panels(name, data[name]):
            for score in ("mean", *result.get("scores", {})):
                row = dict(
                    unit=name,
                    source=source,
                    panel=panel,
                    form=form,
                    **old.read_add(op, result, score, bounds[source]),
                )
                original = originals.pop(_key(row), None)
                if not original or any(
                    row[k] != original[k]
                    for k in ("add", "operatorVerdict", "operatorReason")
                ):
                    raise ValueError(
                        "The forecast, operator or comparison differed from TP173"
                    )
                rows.append(row)
                if primary and score == "mean":
                    if (
                        source in main
                        or original["call"] != prior["primaryBySource"][source]
                    ):
                        raise ValueError("Wrong headline panel")
                    main[source] = row["call"]
    if originals or set(main) != set(prior["primaryBySource"]):
        raise ValueError("Unmatched earlier results")
    return rows, main


def measure(week, check):
    repo = week.parent.parent
    files = lane.read(week / MANIFEST)
    setting_file = Path(__file__).with_name("w39_week42_r44_settings.json")
    recipes = lane.read(setting_file)["sources"]
    selected = units(recipes)
    sources = old.parents(True)
    expected = {"TP173-reread", "TP184-bind", *sources, *selected.values()}
    if set(files) != expected:
        raise ValueError("Missing or unexpected source")
    data, pins = {}, {}
    for name, item in files.items():
        check()
        path = (repo / item["path"]).resolve()
        if (
            not path.is_relative_to((repo / "docs/exchange/r42").resolve())
            or path.name != name + ".json"
        ):
            raise ValueError("Unexpected source path")
        require_pin(path, item["sha256"])
        doc = lane.read(path)
        require_pin(path.parents[1] / "armed.json", doc["armPin"])
        if (
            doc["sourceReceiptPin"] != item["sourceReceiptPin"]
            or doc["unit"] != name
            or doc["aggregate"]["unit"] != name
        ):
            raise ValueError("Source binding changed")
        data[name], pins[name] = doc["aggregate"], doc["sourceReceiptPin"]
    prior = data["TP173-reread"]
    if (
        pins["TP173-reread"] != PRIOR
        or pins["TP184-bind"] != BIND
        or not prior["fullTalk"]
        or recipes != data["TP184-bind"]["sources"]
        or any(prior["sourcePins"][n] != pins[n] for n in sources)
    ):
        raise ValueError("Original full panels or source bindings changed")
    qual = lane.read(week / "cards/TP183-qualify-workstation/result.json")
    tested = qual["selftests"]["operators"]["lead"]
    opfile = week / "bundle44/ops/op_lead.py"
    if (
        not tested["passed"]
        or qual["bundlePin"] != BUNDLE_PIN
        or tested["sha256"] != prior["operatorPin"]
    ):
        raise ValueError("Need the identical qualified operator")
    require_pin(opfile, tested["sha256"])
    spec = importlib.util.spec_from_file_location("r44_op_lead", opfile)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    bounds = {}
    for s, name in selected.items():
        cal, shape = data[name], recipes[s]
        if shape["reuse"]:
            if pins[name] != shape["priorPin"] or cal["tablePin"] != shape["tablePin"]:
                raise ValueError("Changed retained calibration")
            bounds[s] = old.calibration(cal)
        else:
            if (
                cal["pins"]["operator"] != tested["sha256"]
                or cal["pins"]["settings"] != lane.pin(setting_file)
                or cal["pins"]["script"] != lane.pin(week / "bundle44/pf_adds.py")
            ):
                raise ValueError("Calibration used another operator, script or binding")
            bounds[s] = new_margin(cal, shape["settings"])
    rows, main = compare(op, sources, data, prior, bounds, check)
    return {
        "calibrations": bounds,
        "panels": rows,
        "primaryBySource": main,
        "displayCount": old.display_count(list(main.values())),
        "sourcePins": pins,
        "manifestPin": lane.pin(week / MANIFEST),
        "operatorPin": lane.pin(opfile),
        "limit": "Only the eight registered TP160 means count. Secondary and TP163 rows are reported separately.",
    }
