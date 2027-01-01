"""Workstation, one counted process. Never acquires the workstation GPU."""

import os
import runpy
import shutil
import sys
import time
from pathlib import Path

import r50_lock as lock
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
        raise ValueError("invalid Round 50 workstation or Spark gear")
    if (
        control["ownerReserved"] is not True
        or control["reservationPin"] != RESERVATION
        or hold_pin != RESERVATION
    ):
        raise ValueError("workstation GPU reservation missing or changed")


def compute(w, root, name, check):
    if "bind" in name:
        from r50_speech import bind
        return bind(root,name,check)
    if name.startswith("TP292-"):
        from r50_support import compute as run_control
    elif name.startswith("TP293-"):
        from r50_live import compute as run_control
    else:
        from r50_layout import compute_w as run_control
    return run_control(root,name,check)


WORK=("TP292-bind","TP293-bind","TP296-bind-W","TP292-cal","TP292-cal-tonic",
      "TP293-cal","TP293-cal-stream","TP296-cal-W")


def run(block, units):
    # Windows strips empty variables from a child environment.
    os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
    benchmark_priority(1)
    w = Path(".local/week-20261129").resolve()
    root = w.parent / lock.IDENTITY
    sl = Path("../SoundingLine/sounding-line").resolve()
    out = root / block
    assert block.startswith("jan01a-w") and units and os.name == "nt"
    lock.check(root, block, [w])
    reg=lane.read(root/"qualification.json")
    assert reg["phase"]=="stage0" and reg["end"] is None
    assert set(units)<=set(reg["allowed"]) and set(units)<=set(WORK)
    assert lane.pin(root/"qualification.json")==lane.read(root/"continuation.json")["qualification"]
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
                *Path("scripts").glob("r50_*.py"),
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
    public = Path("docs/exchange/r50/jan01a")
    assert reg["packet"] == lane.pin(Path("TOMPATHY_0.3_ENGINE_PACKET_2027-01-01.md"))
    for key, filename in (
        ("review", "REVIEW_AT_LAUNCH.md"),
        ("protocol", "STAGE0.md"),
        ("inventory", "UNITS.json"),
    ):
        assert reg[key] == lane.pin(public / filename)
    plan["registration"] = lane.pin(root / "qualification.json")
    plan["gearControl"] = control
    plan["reservation"] = reservation
    destination=root/"results"
    if "TP292-cal" in units and (destination/"TP292-cal.json").is_file():
        assert units==["TP292-cal"]
        plan["search"]=lane.pin(public/"SEARCH_CONTROL.md")
        plan["prior"]=lane.pin(destination/"TP292-cal.json")
        if (public/"SEARCH_CONTROL.json").exists():
            plan["rank"]=lane.pin(public/"RANK_CONTROL.md")
            plan["selection"]=lane.pin(public/"SEARCH_CONTROL.json")
        destination=out/"components"
        destination.mkdir()
    if "TP293-cal" in units:
        assert units==["TP293-cal"]
        plan["correction"]=lane.pin(public/"TP293_ESTIMAND.md")
        plan["prior"]=lane.pin(destination/"TP293-cal.json")
        destination=out/"components"
        destination.mkdir()
    for name in units:
        assert not (destination/(name+".json")).exists()
    snap = out / "snapshot"
    snap.mkdir()
    for f, h in plan["scripts"].items():
        source = (
            Path("engine/tompathy_engine/serve" if f == "r45_voice.py" else "scripts")
            / f
        )
        shutil.copyfile(source, snap / f)
        assert lane.pin(snap / f) == h
    for package in ("cones","tompathy","undertoms"):
        for source in (Path("engine")/package).glob("*.py"):
            name=package+"/"+source.name
            (snap/package).mkdir(exist_ok=True)
            plan["scripts"][name]=lane.pin(source)
            shutil.copyfile(source,snap/name)
            assert lane.pin(snap/name)==plan["scripts"][name]
    for filename in ("r45_endpoint.py", "r45_voice.py", "app.py"):
        source=Path("engine/tompathy_engine/serve")/filename
        name="serve/"+filename
        (snap/"serve").mkdir(exist_ok=True)
        plan["scripts"][name]=lane.pin(source)
        shutil.copyfile(source,snap/name)
        assert lane.pin(snap/name)==plan["scripts"][name]
    sys.path.insert(0, str(snap))
    lane.write(out / "plan.json", plan)
    lease = runpy.run_path(str(snap / "engine-two-day-job.py"))["lease"]

    def check():
        lock.check(
            root, block, [w, w / "week42", w.parent / "bench", w.parent / "word-table"]
        )
        assert lane.pin(hold) == plan["reservation"]
        guard()

    large_units = ("TP292-search", "TP293-distill")
    with lease(
        sl,
        out,
        large=any(n.startswith(large_units) for n in units),
        card="ToMpathy-" + block,
    ):
        for name in units:
            check()
            dest = destination / (name+".json")
            assert not dest.exists()
            t = time.time()
            lane.write(out / "active.json", {"unit": name, "started": t})
            try:
                if "rank" in plan:
                    from r50_rank import replay
                    result=replay(root,check,plan)
                elif "search" in plan:
                    from r50_discovery import calibrate
                    result=calibrate(root,check)
                else:
                    result=compute(w,root,name,check)
                if name=="TP293-cal-stream":
                    for f,h in plan["scripts"].items():
                        if f.startswith("serve/"):
                            assert lane.pin(Path("engine/tompathy_engine")/f)==h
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
