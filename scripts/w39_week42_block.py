"""Bind Round 42 blocks to the packet commit and arm the existing supervised lanes."""

import json
import sys
from pathlib import Path

import w39_register as reg
import w39_week42_topup as topup
import w39_week42_r44 as current
from w39_leg40 import shafile
from w39_leg40_block import dump, launch, remote
from w39_lock import END, check
from w39_week42 import (
    BUNDLE_PIN,
    CARDS,
    CARRIED,
    FILLERS,
    JOBS,
    PACKET_PIN,
    registration,
)


def unit(plan, name, refs, pins):
    host, device = plan["lane"].split("_")
    gpu = device == "gpu"
    if gpu:
        if name not in (JOBS.keys() | topup.READER_JOBS | current.READER_JOBS) or (host == "spark") != name.startswith("Q"):
            raise ValueError("Invalid Round 42 GPU lane: " + name)
    elif not name.startswith("TP") or (int(name[2:].split("-")[0]) not in CARDS and not topup.is_unit(name) and not current.is_unit(name)):
        raise ValueError("Invalid Round 42 card: " + name)
    wk = plan["week"]
    actual = CARRIED.get(name, name)
    kind = "card41" if name in CARRIED else "card42"
    script = reg.DRIVERS[device]
    exe = (
        "/home/agent/venvs/engine/bin/python"
        if host == "spark"
        else (reg.WEEK.parent / "readers-venv/Scripts/python.exe").as_posix()
    )
    target = f"jobs/{name}/done.json" if gpu else f"cards/{actual}/result.json"
    return {
        "id": name,
        "cmd": [exe, "-B", script, wk, *([name] if gpu else [kind, actual])],
        "cwd": plan["cwd"],
        "script": script,
        "scriptPin": plan["code"][script],
        "needs": [],
        "expected": [wk + "/" + target],
        "needs_files": [wk + "/" + path for path in refs],
        "inputPins": pins,
        "packetPin": current.PIN45 if current.new45(name) else current.PACKET_PIN if current.is_unit(name) else topup.PACKET_PIN if topup.is_unit(name) else PACKET_PIN,
        "bundlePin": current.BUNDLE_PIN if current.is_unit(name) else topup.BUNDLE_PIN if topup.is_unit(name) else BUNDLE_PIN,
        "filler": name in FILLERS or name.split("-")[0] == "TP181",
        "report": "docs/exchange/r48/"
        + ("R41-" if name in CARRIED else "R42-")
        + actual
        + ".md",
    }


def start(number, lanes, *, prepare_only=False):
    check(reg.WEEK)
    interrupt = {"TP197-bind", "TP198-bind"}
    if any(interrupt.intersection(entries) for entries in lanes.values()):
        from w39_week42_interrupt import SHEET, SHEET_PIN
        if set(lanes) != {"workstation_cpu"} or shafile(reg.ROOT / SHEET) != SHEET_PIN:
            raise ValueError("Amendment II requires the pinned local sheet and a CPU-only queue")
    revision = registration(reg.ROOT)
    has_topup = any(topup.is_unit(name) for entries in lanes.values() for name in entries)
    if has_topup:
        revision = topup.registration(reg.ROOT)
    has44 = any(current.is_unit(name) for entries in lanes.values() for name in entries)
    if has44:
        revision = current.registration(reg.ROOT)
    has45 = any(current.new45(name) for entries in lanes.values() for name in entries)
    if has45:
        revision = current.registration45(reg.ROOT)
    if (
        not lanes
        or not all(lanes.values())
        or set(lanes) - {"workstation_cpu", "workstation_gpu", "spark_cpu", "spark_gpu"}
    ):
        raise ValueError("Invalid or empty lane")
    folder = reg.WEEK / f"week42/blocks/{number:02d}"
    public = reg.ROOT / f"docs/exchange/r42/block-{number:02d}"
    if (folder / "armed.json").exists():
        raise ValueError("Round 42 block already armed")
    hosts = sorted({label.split("_")[0] for label in lanes})
    reg.freeze(4200 + number, public, hosts=hosts, draft=True)
    queues = {}
    for label, entries in lanes.items():
        host = label.split("_")[0]
        plan = reg.build(
            label, PACKET_PIN, BUNDLE_PIN, 4200 + number, public, draft=True
        )
        plan.update(
            block=number,
            deadline_unix=END,
            units=[],
            state_dir=plan["week"] + f"/week42/blocks/{number:02d}/" + label,
        )
        if has_topup:
            plan["topupPacketPin"] = topup.PACKET_PIN
            plan["topupBundlePin"] = topup.BUNDLE_PIN
            if label.endswith("_cpu"):
                plan["fillerFamily"] = "TP181"
        if has44:
            plan.update(packet44Pin=current.PACKET_PIN, addendum44Pin=current.ADDENDUM_PIN,
                        bundle44Pin=current.BUNDLE_PIN)
            if label.endswith("_cpu"):
                plan["fillerFamily"] = "ID/IE"
        if has45:
            plan["packet45Pin"] = current.PIN45
        if interrupt.intersection(entries):
            plan["interruptPin"] = SHEET_PIN
        code = json.loads((public / (host + "-code.json")).read_bytes())
        if current.LOCAL16.intersection(entries):
            if (label != "workstation_cpu" or shafile(reg.ROOT / current.SHEET16) != current.PIN16
                    or code.get("scripts/tp197_line.py") != current.LINE_PIN):
                raise ValueError("Unbound December 16 CPU unit or altered analyst module")
            plan["packet16Pin"] = current.PIN16
            plan["code"]["scripts/tp197_line.py"] = current.LINE_PIN
        plan["code"].update(
            {k: v for k, v in code.items() if k.startswith("scripts/w39_week42")}
        )
        expected = {}
        dependencies = {}
        external = set()
        for name, refs in entries.items():
            dependencies[name] = [expected[p] for p in refs if p in expected]
            external.update(p for p in refs if p not in expected)
            actual = CARRIED.get(name, name)
            product = (
                "jobs/" + name + "/done.json"
                if label.endswith("_gpu")
                else "cards/" + actual + "/result.json"
            )
            expected[product] = name
        files = sorted(external)
        if host == "spark":
            pins = remote(
                "import hashlib,json\nfrom pathlib import Path\nw=Path("
                + repr(plan["week"])
                + ")\nprint(json.dumps({str(w/p):hashlib.file_digest((w/p).open('rb'),'sha256').hexdigest() for p in "
                + repr(files)
                + "}))"
            )
        else:
            pins = {(reg.WEEK / p).as_posix(): shafile(reg.WEEK / p) for p in files}
        for name, refs in entries.items():
            selected = {
                plan["week"] + "/" + p: pins[plan["week"] + "/" + p]
                for p in refs
                if p in external
            }
            entry = unit(plan, name, refs, selected)
            entry["needs"] = dependencies[name]
            plan["units"].append(entry)
        queues[label] = plan
        dump(folder / (label + ".json"), plan)
        dump(public / (label + ".json"), plan)
    if prepare_only:
        return queues
    launch(number, lanes, folder, public, queues, revision, "week42")


if __name__ == "__main__":
    start(int(sys.argv[1]), json.loads(Path(sys.argv[2]).read_bytes()))
