"""Workstation, one counted process. Never acquires the workstation GPU."""

import os
import runpy
import shutil
import sys
import time
from pathlib import Path

import r50_primary_lock as lock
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


DIAGNOSTICS = ["TP292-ext-count","TP292-channels","TP292-tonic"]


def partner_parent(root, reg):
    for item in ("TP293-bind","TP293-cal-stream"):
        assert lane.pin(root/"results"/(item+".json"))==reg["parents"][item]
    prior = root/"results/TP293-cal.json"
    item = "TP293-cal"
    v = lane.read(root/"jan01a-w05-verified.json")
    row, pin = v["results"][item]
    assert v["ok"] and v["nativeExited"]
    saved = root/"jan01a-w05/components/TP293-cal.json"
    assert pin==reg["parents"][item]==lane.pin(saved) and row==lane.read(saved)
    a = row["result"]
    assert a["priorPin"]==lane.pin(prior) and a["original"]==lane.read(prior)["result"]
    assert a["passed"] and a["panels"]==200 and a["false"]<=8 and a["recovered"]>=188 and a["leakage"]<.15
    assert lane.pin(Path("docs/exchange/r50/jan01a/TP293_ESTIMAND.md"))=="082df0e5df95e08b4d6ea9811cc4b859b27896129a3f5bfb7a88668dd8673634"


def compute(root, out, component, check, name):
    if component == "phase_diagnostic":
        from r50_phase import run
        return run(root, out, check)
    if component == "multiscale":
        from r50_multiscale import run
        return run(root, out, check)
    if component=="deal_subset":
        from r50_deals import run
        return run(root,out,check)
    if component=="local_rooms":
        from r50_local_rooms import run
        return run(root,out,name,check)
    if component=="forum":
        from r50_forum import run
        return run(root,out,check)
    if component=="speech_decision":
        from r50_speech_decision import run
        return run(root,out,name,check)
    if component=="live_transfer":
        from r50_live_transfer import run
        return run(root,out,check)
    if component=="dual_score":
        from r50_dual_score import run
        return run(root,out,name,check)
    if component=="dual_maps":
        from r50_dual_maps import run
        return run(root,out,check)
    if component=="dual_input":
        from r50_dual_input import run
        return run(root,out,check)
    if component=="diagnostics":
        from r50_diagnostics import run
        return run(root,out,name,check)
    if component=="quarters":
        from r50_quarters import run
    elif component=="sensitivity":
        from r50_sensitivity import run
    elif component=="support":
        from r50_outer import run
    elif component=="search":
        from r50_fit import run
    else:
        raise ValueError("Unauthorised component")
    return run(root,out,check)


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
    reg=lane.read(root/"STAGE1")
    assert reg["phase"]=="stage1" and reg["end"] is None
    assert set(units)<=set(reg["allowed"]) and units in (["TP297-limb-W2"], ["TP297-limb-W1"], ["TP296-casino"], ["TP296-multipico","TP295-rooms","TP296-rooms"], ["TP296-awry"], ["TP292-search"], ["TP292-test"], DIAGNOSTICS, ["TP293-test","TP296-C2"], ["TP293-live"], ["TP293-dual"], ["TP293-dual", "TP293-distill"])
    assert lane.pin(root/"qualification.json")==lane.read(root/"continuation.json")["qualification"]
    assert lane.read(root/"continuation.json")["primary"]==lane.pin(root/"STAGE1")
    request = lane.read(root/(block+"-request.json"))
    assert request["authorization"]==lane.pin(root/"STAGE1") and request["units"]==units
    assert (request["component"] == "multiscale") == (units == ["TP297-limb-W1"])
    assert (request["component"] == "phase_diagnostic") == (units == ["TP297-limb-W2"])
    if request["component"] == "phase_diagnostic":
        assert request["audit"] == lane.pin(root/"jan01a-w16-audit.json")
        assert request["verification"] == lane.pin(root/"jan01a-w18-verified.json")
        assert request["method"] == lane.pin(Path("docs/exchange/r50/jan01a/PHASE_PLAN.md"))
        assert request["operators"]["r50_phase.py"] == lane.pin(Path("scripts/r50_phase.py"))
        filed = lane.read(root/"continuation.json")
        assert "TP297-limb-W2" not in filed["filed"]
        assert filed["decisions"]["TP293-test"]["verdict"] == "Missed"
        assert filed["decisions"]["TP293-test"]["source"] == request["parent"]
        assert lane.read(root/"jan01a-w18-verified.json")["results"]["TP293-test"][1] == request["parent"]
        assert lane.read(root/"jan01a-w16-audit.json")["receipts"]["TP293-distill"] == request["distill"]
    elif request["component"] == "multiscale":
        assert units == ["TP297-limb-W1"]
        assert request["audit"] == lane.pin(root/"jan01a-w12-audit.json")
        assert request["verification"] == lane.pin(root/"jan01a-w11-verified.json")
        assert request["method"] == lane.pin(Path("docs/exchange/r50/jan01a/MULTISCALE_PLAN.md"))
        assert request["operators"]["r50_multiscale.py"] == lane.pin(Path("scripts/r50_multiscale.py"))
        assert lane.pin(root/"results/TP293-bind.json") == reg["parents"]["TP293-bind"]
        filed = lane.read(root/"continuation.json")
        assert "TP297-limb-W1" not in filed["filed"]
        assert filed["decisions"]["TP292-test"]["verdict"] == "Against"
        assert filed["decisions"]["TP292-test"]["source"] == request["parent"]
        assert lane.read(root/"jan01a-w11-verified.json")["results"]["TP292-test"][1] == request["parent"]
    elif request["component"]=="deal_subset":
        assert units==["TP296-casino"]
        assert request["audit"]==lane.pin(root/"jan01a-w21-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w21-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/C1_NEGOTIATION.md"))
        assert request["approval"]==lane.pin(root/"jan01a-b08-verified.json")
        for parent in ("TP296-bind-W","TP296-cal-W"):
            assert lane.pin(root/"results"/(parent+".json"))==reg["parents"][parent]
        assert lane.read(root/"results/TP296-cal-W.json")["result"]["cells"]["casino-deal"]["passed"]
    elif request["component"]=="local_rooms":
        assert units==["TP296-multipico","TP295-rooms","TP296-rooms"]
        assert request["audit"]==lane.pin(root/"jan01a-w20-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w20-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/ROOM_WORKSTATION.md"))
        assert request["vote"]==lane.pin(root/"jan01a-b02-verified.json")
        for parent in ("TP296-bind-W","TP296-cal-W"):
            assert lane.pin(root/"results"/(parent+".json"))==reg["parents"][parent]
        cells=lane.read(root/"results/TP296-cal-W.json")["result"]["cells"]
        assert all(cells[k]["passed"] for k in ("multipico","habermas"))
    elif request["component"]=="forum":
        assert units==["TP296-awry"]
        assert request["audit"]==lane.pin(root/"jan01a-w18-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w18-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/C1_FORUM.md"))
        assert request["approval"]==lane.pin(root/"jan01a-b08-verified.json")
        for parent in ("TP296-bind-W","TP296-cal-W"):
            assert lane.pin(root/"results"/(parent+".json"))==reg["parents"][parent]
        cells=lane.read(root/"results/TP296-cal-W.json")["result"]["cells"]
        assert all(cells[k]["passed"] for k in ("awry-wiki","awry-cmv"))
    elif request["component"]=="speech_decision":
        assert units==["TP293-test","TP296-C2"]
        assert request["audit"]==lane.pin(root/"jan01a-w17-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w17-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/PARTNER_SCORE.md"))
        partner_parent(root, reg)
    elif request["component"]=="live_transfer":
        assert units==["TP293-live"]
        assert request["audit"]==lane.pin(root/"jan01a-w15-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w15-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/STREAM_TRANSFER.md"))
        assert lane.read(root/"jan01a-w15-audit.json")["qualified"]
        assert lane.read(root/"results/TP293-cal-stream.json")["result"]["passed"]
        assert all(lane.pin(Path("engine")/key)==h for key,h in request["engine"].items())
        partner_parent(root, reg)
    elif request["component"]=="dual_score":
        assert units==["TP293-dual", "TP293-distill"]
        assert request["audit"]==lane.pin(root/"jan01a-w15-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w15-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/PARTNER_SCORE.md"))
        assert lane.read(root/"jan01a-w15-audit.json")["qualified"]
        assert lane.read(root/"jan01a-w15-request.json")["method"]==lane.pin(Path("docs/exchange/r50/jan01a/DUAL_CLOCK.md"))
        partner_parent(root, reg)
    elif request["component"]=="dual_maps":
        assert units==["TP293-dual"]
        assert request["audit"]==lane.pin(root/"jan01a-w14-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w14-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/DUAL_CLOCK.md"))
        assert request["method"]==lane.read(root/"jan01a-w14-request.json")["method"]
        partner_parent(root, reg)
    elif request["component"]=="dual_input":
        assert units==["TP293-dual"]
        assert request["audit"]==lane.pin(root/"jan01a-w13-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w13-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/DUAL_CLOCK.md"))
        partner_parent(root, reg)
    elif request["component"]=="diagnostics":
        assert units==DIAGNOSTICS
        assert request["audit"]==lane.pin(root/"jan01a-w12-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w12-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/SPEECH_DIAGNOSTICS.md"))
    elif request["component"]=="sensitivity":
        assert units==["TP292-test"]
        assert request["audit"]==lane.pin(root/"jan01a-w11-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w11-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/SPEECH_CLUSTER_CHECK.md"))
        assert request["operators"]["r50_outer.py"]==lane.read(root/"jan01a-w11/plan.json")["scripts"]["r50_outer.py"]
    elif request["component"]=="support":
        assert units==["TP292-test"] and request["audit"]==lane.pin(root/"jan01a-w10-audit.json")
        assert request["verification"]==lane.pin(root/"jan01a-w10-verified.json")
        assert request["method"]==lane.pin(Path("docs/exchange/r50/jan01a/SPEECH_SELECTION.md"))
        assert lane.pin(Path("engine/cones/support.py"))=="e45962ca3f7723ba74dbddad92f0a5b3904859f26b40d23bfbf4fb3ad4b48f82"
    else:
        assert units==["TP292-search"]
    assert lane.pin(root/"results/TP292-bind.json")==reg["parents"]["TP292-bind"]
    assert lane.pin(root/"results/TP292-cal.json")==reg["parents"]["TP292-cal"]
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
        ("protocol", "REGISTRATION.md"),
        ("inventory", "UNITS.json"),
    ):
        assert reg[key] == lane.pin(public / filename)
    plan.update(registration=lane.pin(root/"STAGE1"), phase="stage1", gearControl=control,
                reservation=reservation, component=request["component"], request=lane.pin(root/(block+"-request.json")))
    assert lane.pin(public/"RANK_CONTROL.json")==reg["rank"] and lane.read(public/"RANK_CONTROL.json")["result"]["passed"]
    assert all(plan["scripts"][k]==v for k,v in request["operators"].items())
    assert all(plan["scripts"][k]==reg["scripts"][k] for k in ("r50_rank.py","r50_primary_lock.py","r50_search.py"))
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

    large_units = ("TP297-limb-W2", "TP297-limb-W1", "TP296-casino", "TP295-rooms", "TP296-awry", "TP292-search", "TP292-test", "TP293-distill", "TP293-dual", "TP293-live", *DIAGNOSTICS)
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
                result=compute(root,out,plan["component"],check,name)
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
