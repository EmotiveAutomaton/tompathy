"""Bind Round 41 paths to the packet commit and arm one supervised runner per free lane."""

import json
import subprocess
import sys
from pathlib import Path

import w39_register as reg
from w39_leg40 import shafile
from w39_leg40_block import dump, launch, remote
from w39_lock import END, check
from w39_week41 import BUNDLE_PIN, CARDS, FILLERS, JOBS, PACKET, PACKET_PIN

CARRIED = {"TP128-blog-plain", "TP132-tag-halves-atob", "TP132-tag-halves-btoa"}
CARRIED_CONTROLS = {"TP128-blog-rotations", "TP128-blog-topics100"}


def registration():
    commit = subprocess.check_output(
        ["git", "log", "-1", "--format=%H", "--", PACKET], text=True
    ).strip()
    if (
        not commit
        or reg.sha(subprocess.check_output(["git", "show", commit + ":" + PACKET]))
        != PACKET_PIN
    ):
        raise ValueError("Missing packet registration")
    if shafile(reg.ROOT / "docs/exchange/PREFLIGHT_2026-12-05.zip") != BUNDLE_PIN:
        raise ValueError("Bundle differs from registration")
    return commit


def unit(plan, name, files, pins):
    wk = plan["week"]
    host, device = plan["lane"].split("_")
    gpu = device == "gpu"
    if gpu:
        if name not in JOBS or (host == "spark") != name.startswith("Q"):
            raise ValueError("Wrong GPU lane or unknown job")
    elif (
        name != "selftests"
        and name not in CARRIED
        and name not in CARRIED_CONTROLS
        and (not name.startswith("TP") or int(name[2:].split("-")[0]) not in CARDS)
    ):
        raise ValueError("Unknown CPU unit")
    script = reg.DRIVERS[device]
    exe = (
        "/home/agent/venvs/engine/bin/python"
        if host == "spark"
        else (reg.WEEK.parent / "readers-venv/Scripts/python.exe").as_posix()
    )
    target = (
        f"jobs/{name}/done.json"
        if gpu
        else (
            "week41/selftests/result.json"
            if name == "selftests"
            else f"cards/{name}/result.json"
        )
    )
    return {
        "id": name,
        "cmd": [
            exe,
            "-B",
            script,
            wk,
            *([name] if gpu else ["card40" if name in CARRIED else "card41", name]),
        ],
        "script": script,
        "scriptPin": plan["code"][script],
        "cwd": plan["cwd"],
        "needs": [],
        "needs_files": [wk + "/" + f for f in files],
        "inputPins": pins,
        "expected": [wk + "/" + target],
        "packetPin": PACKET_PIN,
        "bundlePin": BUNDLE_PIN,
        "filler": name in FILLERS,
        "report": "docs/exchange/r48/"
        + ("R40-" if name in CARRIED else "R41-")
        + name
        + ".md",
        **(
            {"rosterMilestone": wk + "/jobs/" + name + "/roster-prefix.json"}
            if name in ("G33", "G35")
            else {}
        ),
    }


def start(number, lanes):
    check(reg.WEEK)
    revision = registration()
    folder = reg.WEEK / f"week41/blocks/{number:02d}"
    public = reg.ROOT / f"docs/exchange/r41/block-{number:02d}"
    if (folder / "armed.json").exists():
        raise ValueError("Block already armed")
    hosts = sorted({lane.split("_")[0] for lane in lanes})
    topic_script = "TP128-blog-topics100" in lanes.get("spark_cpu", {})
    reg.freeze(
        4100 + number,
        public,
        hosts=hosts,
        draft=True,
        extra_scripts=("day_topic",) if topic_script else (),
    )
    queues = {}
    for label, names in lanes.items():
        host = label.split("_")[0]
        plan = reg.build(
            label, PACKET_PIN, BUNDLE_PIN, 4100 + number, public, draft=True
        )
        plan.update(
            block=number,
            deadline_unix=END,
            units=[],
            state_dir=plan["week"] + f"/week41/blocks/{number:02d}/" + label,
        )
        code = json.loads((public / (host + "-code.json")).read_bytes())
        plan["code"].update(
            {k: v for k, v in code.items() if k.startswith("scripts/w39_week41")}
        )
        for name, refs in names.items():
            carried = None
            if name in CARRIED_CONTROLS:
                if label != "spark_cpu":
                    raise ValueError("The carried blog vectors are held on Spark")
                if name == "TP128-blog-topics100":
                    plan["code"]["scripts/day_topic.py"] = code["scripts/day_topic.py"]
                plan["code"]["scripts/w39_leg40_blog_slopes.py"] = code[
                    "scripts/w39_leg40_blog_slopes.py"
                ]
            if name in CARRIED:
                if label != "spark_cpu":
                    raise ValueError("Carried unit is registered on Spark CPU")
                old = reg.ROOT / "docs/exchange/r40/block-41/spark_cpu.json"
                carried = next(
                    u for u in json.loads(old.read_bytes())["units"] if u["id"] == name
                )
                plan["code"].update(
                    {k: v for k, v in code.items() if k.startswith("scripts/w39_leg40")}
                )
            if host == "spark":
                pins = remote(
                    "import hashlib,json\nfrom pathlib import Path\nw=Path("
                    + repr(plan["week"])
                    + ")\nprint(json.dumps({str(w/p):hashlib.file_digest((w/p).open('rb'),'sha256').hexdigest() for p in "
                    + repr(refs)
                    + "}))"
                )
            else:
                pins = {(reg.WEEK / f).as_posix(): shafile(reg.WEEK / f) for f in refs}
            entry = unit(plan, name, refs, pins)
            if carried is not None:
                if not all(pins.get(k) == v for k, v in carried["inputPins"].items()):
                    raise ValueError(
                        "Carried unit inputs differ from the original registration"
                    )
                entry["originalPacketPin"] = carried["packetPin"]
                entry["originalBundlePin"] = carried["bundlePin"]
            before = {u["id"] for u in plan["units"]}
            for successor, predecessor in (
                ("Q76", "Q75"),
                ("Q77", "Q76"),
                ("G45", "G35"),
                ("G46", "G45"),
                ("G47", "G46"),
            ):
                if name == successor and predecessor in before:
                    entry["needs"].append(predecessor)
            if name == "TP158-TP136":
                entry["needs"].extend(
                    n for n in ("TP136-needs", "TP136-topics") if n in before
                )
            if "TP158-" + name in before:
                entry["needs"].append("TP158-" + name)
            if name.startswith("TP159-") and name.removeprefix("TP159-") in before:
                entry["needs"].append(name.removeprefix("TP159-"))
            plan["units"].append(entry)
        queues[label] = plan
        dump(folder / (label + ".json"), plan)
        dump(public / (label + ".json"), plan)
    launch(number, lanes, folder, public, queues, revision, "week41")


if __name__ == "__main__":
    start(int(sys.argv[1]), json.loads(Path(sys.argv[2]).read_bytes()))
