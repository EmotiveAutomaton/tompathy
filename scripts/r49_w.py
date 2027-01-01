"""Workstation, one counted process. Never acquires the workstation GPU."""

import os
import runpy
import shutil
import sys
import time
from pathlib import Path

import r49_lock as lock
import r49_stage as stage
import word_table_lane as lane
from tompathy_engine.eval.back_half.resources import benchmark_priority, guard


RESERVATION = "fd8e24d6c6d7c93e7748bd8c19f43a2b1434bd699a16c8a4ff68cbb5d5a3170e"


def check_gear(control, hold_pin):
    """Both workstation gears allow one counted CPU thread. Only Spark can use CUDA."""
    local = control["workstation"]
    spark = control["spark"]
    if (
        type(local) is not int
        or local not in (1, 2)
        or type(spark) is not int
        or spark != 2
    ):
        raise ValueError("invalid Round 49 workstation or Spark gear")
    if (
        control["ownerReserved"] is not True
        or control["reservationPin"] != RESERVATION
        or hold_pin != RESERVATION
    ):
        raise ValueError("workstation GPU reservation missing or changed")


def compute(w, root, name, check):
    import r49_units

    return r49_units.compute(w, root, name, check)


def run(block, units):
    # Windows strips empty variables from a child environment.
    os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
    benchmark_priority(1)
    w = Path(".local/week-20261129").resolve()
    root = w.parent / lock.IDENTITY
    sl = Path("../SoundingLine/sounding-line").resolve()
    out = root / block
    assert block.startswith("dec30a-w") and units and os.name == "nt"
    lock.check(root, block, [w])
    units, phase = stage.prepare(root, units)
    control = lane.read(root / "continuation.json")["gearControl"]
    hold = w / "workstation-gpu-hold.json"
    reservation = lane.pin(hold)
    check_gear(control, reservation)
    out.mkdir()
    (root / "results").mkdir(exist_ok=True)
    plan = {
        "identity": lock.IDENTITY,
        "block": block,
        "units": units,
        "owner": lane.identity(),
        "packet": lock.PACKET,
        "scripts": {
            p.name: lane.pin(p)
            for p in [
                *Path("scripts").glob("r49_*.py"),
                *Path("scripts").glob("r48_*.py"),
                *Path("scripts").glob("r47_*.py"),
                *Path("scripts").glob("r46_*.py"),
                Path("engine/tompathy_engine/serve/r45_voice.py"),
                Path("scripts/engine-two-day-job.py"),
                Path("scripts/word_table_lane.py"),
                Path("scripts/spark-reader-job.py"),
                *Path("scripts").glob("r45_*.py"),
                Path("scripts/r43_w.py"),
                Path("scripts/r43_lock.py"),
                Path("scripts/r43_tempo.py"),
                Path("scripts/r44_workstation.py"),
                Path("scripts/r44_lock.py"),
                Path("scripts/w39_dec19c_contracts.py"),
            ]
        },
    }
    assert len(set(units)) == len(units)
    reg = lane.read(root / "registration.json")
    public = Path("docs/exchange/r49/dec30a")
    assert reg["packet"] == lane.pin(Path("TOMPATHY_0.3_ENGINE_PACKET_2026-12-30.md"))
    for key, filename in (
        ("review", "GPT_PREFLIGHT_REVIEW.md"),
        ("protocol", "REGISTRATION.md"),
        ("inventory", "UNITS.json"),
    ):
        assert reg[key] == lane.pin(public / filename)
    plan["registration"] = lane.pin(root / "registration.json")
    plan["gearControl"] = control
    plan["reservation"] = reservation
    for name in units:
        assert name in reg["units"]
        assert not stage.result_path(root, name, phase).exists()
    if phase is not None:
        plan["phase"] = phase
        plan["supportPin"] = lane.pin(stage.result_path(root, stage.UNIT))
        stage.result_path(root, stage.UNIT, phase).parent.mkdir(exist_ok=True)
    snap = out / "snapshot"
    snap.mkdir()
    for f, h in plan["scripts"].items():
        source = (
            Path("engine/tompathy_engine/serve" if f == "r45_voice.py" else "scripts")
            / f
        )
        shutil.copyfile(source, snap / f)
        assert lane.pin(snap / f) == h
    sys.path.insert(0, str(snap))
    lane.write(out / "plan.json", plan)
    lease = runpy.run_path(str(snap / "engine-two-day-job.py"))["lease"]

    def check():
        lock.check(
            root, block, [w, w / "week42", w.parent / "bench", w.parent / "word-table"]
        )
        assert lane.pin(hold) == plan["reservation"]
        guard()

    large_units = ("TP287-extract", "TP287-cones", "TP287-infoloss", "TP290-bench", "TP291-limb-W")
    with lease(
        sl,
        out,
        large=any(n.startswith(large_units) for n in units),
        card="ToMpathy-" + block,
    ):
        for name in units:
            check()
            dest = stage.result_path(root, name, phase)
            assert not dest.exists()
            t = time.time()
            lane.write(out / "active.json", {"unit": name, "started": t})
            try:
                if phase is None:
                    result = compute(w, root, name, check)
                else:
                    from r49_projection import run as project

                    result = project(w, root, check)
            except Exception as exc:
                lane.write(
                    out / "failed.json", {"unit": name, "error": type(exc).__name__}
                )
                raise
            check()
            lane.write(
                dest,
                {
                    "identity": lock.IDENTITY,
                    "block": block,
                    "owner": plan["owner"],
                    "plan": lane.pin(out / "plan.json"),
                    "unit": name,
                    "started": t,
                    "ended": time.time(),
                    "result": result,
                },
            )
            print(name, "durable", flush=True)
        lane.write(out / "done.json", {"owner": plan["owner"], "ended": time.time()})


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
