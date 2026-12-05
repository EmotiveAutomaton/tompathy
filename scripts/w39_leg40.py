"""Round 40 registration and guarded dispatch. Queue bindings are slices of this registry."""

import csv
import hashlib
import importlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import word_table_lane as lane
from w39_leg40_bundle import BUNDLE_PIN, PACKET_PIN, use_operators
from w39_lock import END

PACKET = "TOMPATHY_0.3_ENGINE_TWO_DAY_PACKET_2026-12-03.md"
JOBS = {
    "Q53": "waves+pilot/timing",
    "G29": "waves+pilot/timing",
    "Q54": "pilot/close_hurting",
    "G30": "pilot/close_hurting",
    "Q55": "gate124/chat6000",
    "G31": "gate124/chat6000",
    "Q59": "gate124/events6100",
    "G34": "gate124/events6100",
    "Q56": "TP127/matched-comments",
    "G32": "TP127/matched-comments",
    "Q57": "Q45/TP120-openings",
    "Q60": "chat+events+changed-stories/words",
    "Q61": "TP108a/talk-vectors",
    "Q62": "TP129/partner-ratings",
    "G36": "TP116/blind-prompt",
    "Q58": "Q45/roster-first-timing",
    "G33": "Q45/roster-first-need-excluding-G24",
    "G35": "Q45/roster-first-timing",
}
CARDS = {
    "TP114": ("keys_carry", "TP100 TP110 TP113 Q60"),
    "TP115": ("factored", "TP100 TP110"),
    "TP116": ("sign_match", "TP100 G36"),
    "TP117": ("topics", "waves cosowell"),
    "TP118": ("topics", "TP117 need-marks"),
    "TP119": ("topics", "TP117 need-support"),
    "TP120": ("person_slopes topics", "Q45 Q57"),
    "TP121": ("taught own_cross", "need-support taught-head"),
    "TP122": ("own_cross", "saved channel and source ratings"),
    "TP123": ("cell_contrast", "Q53 G29"),
    "TP124": ("cotravel", "Q54 G30"),
    "TP125": ("cotravel", "GoEmotions"),
    "TP126": ("own_cross", "TP108a Q61"),
    "TP127": ("", "change-my-view STAGED Q56 G32"),
    "TP128": ("", "R39 carried outputs"),
    "TP129": ("own_cross", "partner-ratings source"),
    "TP130": ("", "hour48 filed-reports"),
    "TP131": ("", "landed-card inputs"),
    "TP132": ("", "met-verdict inputs"),
    "TP133": ("topics", "TP118 atlas inputs"),
    "TP134": ("factored sign_match", "TP115 TP116 transfer arrays"),
}
FIELDS = {
    "timing": ("ahead", "landed", "neither"),
    "close_hurting": ("hurting", "close", "none"),
}


def shafile(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    lane.write(path, value)


def selftests(week, check, *, install=use_operators, dest_folder="leg40", bundle=BUNDLE_PIN, count=14):
    import contextlib
    import io
    import traceback

    folder = install(week)
    dest = week / dest_folder / "selftests"
    dest.mkdir(exist_ok=True, parents=True)
    results = {}
    for file in sorted(folder.glob("op_*.py")):
        check()
        key = file.stem[3:]
        result_file = dest / (key + ".json")
        pin = shafile(file)
        if result_file.exists():
            r = lane.read(result_file)
            if r["sha256"] != pin:
                raise ValueError("Changed previously tested operator")
        else:
            before = time.monotonic()
            log = io.StringIO()
            try:
                with contextlib.redirect_stdout(log):
                    module = importlib.import_module(file.stem)
                    if Path(module.__file__).resolve() != file.resolve():
                        raise ValueError("Wrong operator folder")
                    module.selftest()
                r = {"passed": True}
            except Exception:  # noqa: BLE001 -- each supplied operator must report its own independent outcome
                r = {"passed": False, "error": traceback.format_exc().splitlines()[-1]}
            r.update(
                sha256=pin,
                seconds=time.monotonic() - before,
                output=log.getvalue()[-500:],
            )
            write(result_file, r)
        results[key] = r
    if len(results) != count:
        raise ValueError("Bundle operator count differs")
    write(
        dest / "result.json",
        {"bundle": bundle, "operators": results, "at": lane.now()},
    )
    return 0


def saved_table(week, check):
    bundle = week / "bundle40"
    root = week.parent.parent / "docs/exchange/r39"
    out = week / "cards/TP114"
    out.mkdir(parents=True, exist_ok=True)
    table = out / "tp114_saved.txt"
    env = dict(os.environ)
    for key in ("TP114_M_EVENTS", "TP114_M_STORIES", "PF_OUT"):
        env.pop(key, None)
    check()
    if not table.exists():
        tmp = table.with_suffix(".new")
        subprocess.run(
            [sys.executable, "-B", str(bundle / "tp114_saved.py"), str(root), str(tmp)],
            env=env,
            check=True,
        )
        os.replace(tmp, table)
    rows = table.read_text(encoding="utf8").splitlines()
    ref = (bundle / "tp114_saved.txt").read_text(encoding="utf8").splitlines()
    if len(rows) - 2 < 65:
        raise ValueError("Fewer than 65 saved transfer cells")
    cells = list(csv.DictReader(rows[1:], delimiter="\t"))
    raw, extra = {}, []
    for name in ("TP110-TP100-stories-agreed", "TP113-TP100-stories-tags-in"):
        file = root / "block-11/results" / (name + ".json")
        raw[name] = shafile(file)
        for pair, c in lane.read(file)["result"]["tables"].items():
            r = c["result"]
            if r.get("void") or r.get("diff_SEV_ONE") is None:
                continue
            lo, hi = r["diff_SEV_ONE_lo"], r["diff_SEV_ONE_hi"]
            role, ch = pair.split("/")
            extra.append(
                {
                    "file": name,
                    "source": "stories",
                    "reader": role,
                    "channel": ch,
                    "d": r["diff_SEV_ONE"],
                    "lo": lo,
                    "hi": hi,
                    "call": "several"
                    if lo > 0
                    else "one as well"
                    if hi <= 0
                    else "could not say",
                    "last_week": c["operatorVerdicts"]["several_beats_one"]["word"],
                }
            )

    def decide(supplement):
        calls = {}
        for ch in sorted({r["channel"] for r in cells}):
            main = [
                r
                for r in cells
                if r["channel"] == ch and r["file"].startswith("TP100-")
            ]
            agreed = [
                r
                for r in cells + supplement
                if r["channel"] == ch and r["file"].startswith("TP110")
            ]
            double = any(
                {
                    r["reader"]
                    for r in main
                    if r["source"] == src and r["last_week"] == "met"
                }
                == {"B", "W"}
                for src in ("events", "stories")
            )
            missed = any(r["last_week"] == "missed" for r in main + agreed)
            calls[ch] = (
                "several"
                if double and not missed
                else "one key"
                if len(main) == 4 and all(r["call"] == "one as well" for r in main)
                else "could not say"
            )
        return calls

    result = {
        "card": "TP114(a)",
        "sourcePins": raw,
        "tablePin": shafile(table),
        "suppliedScriptPin": shafile(bundle / "tp114_saved.py"),
        "referencePin": shafile(bundle / "tp114_saved.txt"),
        "normalizedLinesIdentical": rows == ref,
        "referenceRows": len(ref) - 2,
        "rows": len(cells),
        "savedTableVerdicts": decide([]),
        "supplementalRows": len(extra),
        "supplemental": extra,
        "withBlock11Agreed": decide(extra),
        "baseTable": cells,
        "limit": "Both the need and timing are reader judgments. Agreement with a channel head is measured here.",
    }
    write(out / "part-a.json", result)
    return 0


def card(week, name, check):
    use_operators(week)
    if name == "selftests":
        return selftests(week, check)
    if name == "TP114-a":
        return saved_table(week, check)
    core = name.split("-")[0]
    if core not in CARDS:
        raise ValueError("Unregistered card " + name)
    tested = lane.read(week / "leg40/selftests/result.json")["operators"]
    required = {
        "TP125-chat-acceptance": "cell_contrast",
        "TP125-chat-loss": "",
        "TP132-partner": "own_cross",
        "TP132-competence": "own_cross",
        "TP132-tags-events": "factored",
        "TP132-tags-stories": "factored",
        "TP132-tags-reverse": "factored",
        "TP131-tags-events": "factored keys_carry",
        "TP131-tags-reverse": "factored keys_carry",
        "TP131-tags-stories": "factored keys_carry",
        "TP131-story-halves": "factored keys_carry",
        "TP132-story-atob": "factored",
        "TP132-tag-halves-atob": "factored",
        "TP132-tag-halves-btoa": "factored",
        "TP132-story-sketch": "sign_match",
        "TP128-direct-spread": "keys_carry",
        "TP128-blog-plain": "person_slopes",
        "TP132-story-btoa": "factored",
        "TP132-sketch": "sign_match",
        "TP131-recall-timing": "cell_contrast",
        "TP132-recall-timing": "cell_contrast",
        "TP132-matrix-events": "factored",
        "TP132-matrix-reverse": "factored",
        "TP132-matrix-stories": "factored",
    }.get(name, CARDS[core][0])
    for op in required.split():
        if not tested[op]["passed"]:
            raise ValueError("Own operator selftest failed: " + op)
    if os.name == "posix":
        from w39_cpu import guarded_child

        return guarded_child(
            [
                sys.executable,
                "-B",
                str(Path(__file__).with_name("w39_leg40_matrix.py")),
                str(week),
                name,
            ],
            check,
        )
    from w39_leg40_matrix import measure

    return measure(week, name, check)


def unit(plan, name, bindings, expected, files=()):
    gpu = plan["lane"].endswith("_gpu")
    core = name.split("-")[0]
    transfer = (
        name
        in (
            "upload-G29",
            "upload-G30",
            "upload-G31",
            "upload-G32",
            "upload-G34",
            "upload-G36-profile",
            "upload-TP125-counts",
        )
        and plan["lane"] == "workstation_cpu"
    )
    if (gpu and name not in JOBS) or (
        not gpu and name != "selftests" and core not in CARDS and not transfer
    ):
        raise ValueError("Unknown registered unit " + name)
    script = "scripts/w39_gpu.py" if gpu else "scripts/w39_cpu.py"
    wk = plan["week"]
    exe = (
        "/home/agent/venvs/engine/bin/python"
        if plan["lane"].startswith("spark")
        else str(Path(wk).parent / "readers-venv/Scripts/python.exe")
    )
    args = (
        [name]
        if gpu
        else ["upload", name.removeprefix("upload-")]
        if transfer
        else ["card40", name]
    )
    return {
        "id": name,
        "cmd": [exe, "-B", script, wk, *args],
        "script": script,
        "scriptPin": plan["code"][script],
        "cwd": plan["cwd"],
        "needs": [],
        "needs_files": [wk + "/" + p for p in files],
        "inputPins": bindings,
        "expected": [wk + "/" + expected],
        "packetPin": PACKET_PIN,
        "bundlePin": BUNDLE_PIN,
        "filler": name in ("Q58", "G33", "G35"),
        **(
            {"rosterMilestone": wk + "/jobs/" + name + "/roster-prefix.json"}
            if name in ("G33", "G35")
            else {}
        ),
        "report": "docs/exchange/r48/R40-" + name + ".md",
    }


def plan(lane_name, number, public, names):
    import w39_register as reg

    plan = reg.build(
        lane_name, PACKET_PIN, BUNDLE_PIN, 400 + number, public, draft=True
    )
    host = lane_name.split("_")[0]
    pins = json.loads((public / (host + "-code.json")).read_bytes())
    plan["block"] = number
    plan["deadline_unix"] = END
    plan["state_dir"] = plan["week"] + f"/leg40/blocks/{number:02d}/" + lane_name
    plan["code"].update(
        {k: v for k, v in pins.items() if k.startswith("scripts/w39_leg40")}
    )
    plan["packetPin"] = PACKET_PIN
    plan["bundlePin"] = BUNDLE_PIN
    plan["units"] = []
    for name, expected, files, bindings in names:
        plan["units"].append(unit(plan, name, bindings, expected, files))
    return plan
