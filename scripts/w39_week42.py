"""Round 42 packet registration and counted CPU card entry point."""

import os
import subprocess
import sys
from pathlib import Path

import word_table_lane as lane
from w39_leg40_bundle import unpack
from w39_week41 import use_operators as install_paths

PACKET = "TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-12-09.md"
PACKET_PIN = "754d1b7d9183d31ecd6063bfb439643f4c588752eec7233bb3b461f89033eb2b"
BUNDLE = "docs/exchange/PREFLIGHT_2026-12-09.zip"
BUNDLE_PIN = "088a16e302888dee28766887301b6f11e34aee213ae6b59c14b1b4ef2b8aafec"
HANDOFF = "docs/exchange/THEORY_HANDOFF_R42.md"
HANDOFF_PIN = "938feb8c9060db98b10e8a36f087beb873380507e6e9854952f6de9e6e494222"
FOLDERS = ("bundle42", "bundle41", "bundle40", "bundle")
OPERATORS = ("blocks", "lead", "rater")
JOBS = {
    "Q78": "battle-pilot",
    "G48": "battle-pilot",
    "G49": "stories",
    "G50": "coso",
    "G51": "negotiation",
    "G52": "forum",
    "G53": "talk-sample",
    "G54": "waves",
    "G55": "chat",
    "G56": "coso-other",
    "G57": "story-sentences",
    "G58": "talk-full",
    "Q79": "five-samples",
    "Q80": "talk-early",
    "Q81": "talk-rest",
    "Q82": "four-second-passes",
    "Q83": "remaining-second-passes",
    "Q84": "battle-expansion",
    "G59": "battle-expansion",
    "Q85": "blog-filler",
    "G60": "blog-filler",
    "Q86": "frozen-inventory",
    "Q87": "rater-vectors",
    "Q88": "rater-appraisals",
    "G61": "outcome-labels",
    "Q89": "outcome-labels",
    "G62": "revision-appraisals",
    "G63": "second-battle-gate",
    "Q90": "second-battle-draw",
    "Q91": "event-marks",
    "G64": "event-marks",
    "Q92": "request-clarity",
    "G65": "request-clarity",
    "G66": "independent-clarity",
    "G67": "small-talk",
    "Q93": "unread-edges",
}
FILLERS = {"Q85", "G60"}
CARDS = dict(
    enumerate(
        (
            "lead",
            "blocks",
            "arena",
            "plain",
            "rotations",
            "rater",
            "carried",
            "replay",
            "halves",
            "shuffles",
            "closing",
            "second-reader",
            "grids",
        ),
        start=160,
    )
)
CARRIED = {
    "TP166-TP156-negotiation-W": "TP156-TP139-negotiation-W",
    "TP166-TP152-talk-W": "TP152-talk-needs-W",
    "TP166-TP154-forum": "TP154-forum-need-agreement",
    "TP166-TP154-negotiation": "TP154-turns-need-agreement",
    "TP166-TP139-negotiation-B": "TP139-negotiation-B",
    "TP166-TP137-forum": "TP154-TP137-needs",
    "TP166-TP138-forum": "TP154-TP138-forum-marks",
    "TP166-TP147-blogs": "TP147-paired",
}


def install(week, archive):
    unpack(
        week,
        archive,
        pin=BUNDLE_PIN,
        folder="bundle42",
        prefix="PREFLIGHT_2026-12-09",
        handoff="THEORY_HANDOFF_R42.md",
        handoff_pin=HANDOFF_PIN,
    )


def use_operators(week):
    return install_paths(week, FOLDERS)


def registration(root):
    commit = subprocess.check_output(
        ["git", "log", "--diff-filter=A", "-1", "--format=%H", "--", PACKET],
        cwd=root,
        text=True,
    ).strip()
    import hashlib

    for name, expected in (
        (PACKET, PACKET_PIN),
        (BUNDLE, BUNDLE_PIN),
        (HANDOFF, HANDOFF_PIN),
    ):
        if not commit or lane.pin(root / name) != expected:
            raise ValueError("Week registration missing or changed: " + name)
        data = subprocess.check_output(["git", "show", commit + ":" + name], cwd=root)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Committed file differs: " + name)
    return commit


def suite(week, dest, mode, check, *, topup=False, round44=False):
    import signal
    import time

    version = 44 if round44 else (43 if topup else 42)
    bundle = week / f"bundle{version}"
    env = {
        **os.environ,
        "PF_PROCS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "PYTHONUTF8": "1",
        "PYTHONUNBUFFERED": "1",
    }
    if version == 42 and mode == "--all" and os.name == "nt":
        raise ValueError("Long replay is registered on the Spark CPU lane")
    replay = bundle / f"tools{version}" / "replay.py"
    cmd = [sys.executable, "-B", str(replay), mode]
    if round44 and mode == "--calls":
        cmd = [sys.executable, "-B", str(replay.with_name("calls_en.py"))]
    before = time.monotonic()
    check()
    with (dest / "replay.log").open("w", encoding="utf8") as log, subprocess.Popen(
        cmd,
        cwd=bundle,
        env=env,
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=os.name != "nt",
    ) as child:
        try:
            while child.poll() is None:
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    check()
        finally:
            if child.poll() is None:
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/PID", str(child.pid), "/T", "/F"],
                        stdout=subprocess.DEVNULL,
                        check=False,
                    )
                else:
                    os.killpg(child.pid, signal.SIGTERM)
                child.wait()
    check()
    lines = (dest / "replay.log").read_text(encoding="utf8").splitlines()
    result = {
        "mode": mode,
        "exit": child.returncode,
        "lines": lines,
        "seconds": time.monotonic() - before,
        "bundlePin": (lane.pin(week / "week42/intake/PREFLIGHT_2026-12-15.zip") if round44 else
                      lane.pin(week / "week42/intake/PREFLIGHT_2026-12-12.zip") if topup else BUNDLE_PIN),
    }
    if mode == "--selftests":
        result["operators"] = {
            name: {
                "passed": any(
                    l.startswith(("op_" + name + ".py: selftest ok", "op_" + name + ": selftest ok"))
                    for l in lines
                ),
                "sha256": lane.pin(bundle / "ops" / ("op_" + name + ".py")),
            }
            for name in (("blocks", "diff", "lead", "pairs") if round44 else
                         ("blocks", "diff", "lead") if topup else OPERATORS)
        }
    return result


def card(week, name, check):
    if name.partition("-")[0] in {f"TP{i}" for i in range(224, 236)}:
        from w39_dec19c import execute
        return execute(week, name, check)
    if name.partition("-")[0] in {f"TP{i}" for i in range(213, 224)}:
        from w39_dec18b import execute
        return execute(week, name, check)
    use_operators(week)
    dest = week / "cards" / name
    dest.mkdir(exist_ok=True, parents=True)
    import w39_week42_r44 as current
    if name == "TP162-format-W":
        from w39_week42_format import REG, measure
        from rapid_gpu import require_pin

        require_pin(week.parents[1] / "docs/exchange/r42/block-111/FORMAT_CHECK.md", REG)
        result = dict(measure(week, "W", check), unit=name, packetPin=PACKET_PIN, bundlePin=BUNDLE_PIN)
    elif current.is_unit(name):
        result = current.measure(week, name, dest, check)
    elif name.startswith("TP") and 173 <= int(name[2:].split("-")[0]) <= 182:
        from w39_week42_topup import measure

        result = measure(week, name, dest, check)
    elif name in ("TP167-selftests", "TP167-replay"):
        result = suite(
            week, dest, "--selftests" if name.endswith("selftests") else "--all", check
        )
    else:
        from w39_week42_cards import work

        result = work(week, name, check)
    check()
    lane.write(dest / "result.json", result)
    return 0


if __name__ == "__main__":
    install(Path(sys.argv[1]), Path(sys.argv[2]))
