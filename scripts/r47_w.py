"""Workstation, one counted process. Never acquires the workstation GPU."""

import os
import runpy
import shutil
import sys
import time
from pathlib import Path

import r47_lock as lock
import word_table_lane as lane
from tompathy_engine.eval.back_half.resources import benchmark_priority, guard


def compute(w, root, name, check):
    import r47_units

    return r47_units.compute(w, root, name, check)


def run(block, units):
    # Windows strips empty variables from a child environment.
    os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
    benchmark_priority(1)
    w = Path(".local/week-20261129").resolve()
    root = w.parent / lock.IDENTITY
    sl = Path("../SoundingLine/sounding-line").resolve()
    out = root / block
    assert block.startswith("dec28a-w") and units and os.name == "nt"
    lock.check(root, block, [w])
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
    public = Path("docs/exchange/r47/dec28a")
    assert reg["packet"] == lane.pin(Path("TOMPATHY_0.3_ENGINE_PACKET_2026-12-28.md"))
    for key, filename in (
        ("review", "GPT_PREFLIGHT_REVIEW.md"),
        ("protocol", "REGISTRATION.md"),
        ("inventory", "UNITS.json"),
    ):
        assert reg[key] == lane.pin(public / filename)
    plan["registration"] = lane.pin(root / "registration.json")
    additions = set()
    if {"TP277-ext-edge", "TP276-ext-shock"}.intersection(units):
        digest = lane.pin(public / "EDGE_ADDENDUM.md")
        assert (
            digest == "67e9c3ac855e8893109580415f5fb61905ba47edd9290b9f392b5b738c899e1a"
        )
        plan["supplement"] = digest
        additions.add("TP277-ext-edge")
    if "TP275-ext-near" in units:
        assert units == ["TP275-ext-near"]
        plan["supplement"] = lane.pin(public / "NEAR_ADDENDUM.md")
        assert (
            plan["supplement"]
            == "7cc334228161deb53f192141722c8c559eb17a869e57b38075f37096cb45db63"
        )
        additions.add("TP275-ext-near")
    if "TP275-panels" in units:
        assert units == ["TP275-panels"]
        plan["panelProtocol"] = lane.pin(public / "PANEL_W.md")
        plan["panelControl"] = lane.pin(public / "results/TP275-cal.json")
        plan["panelSource"] = lane.pin(root / "results/TP275-bind.json")
    control = lane.read(root / "continuation.json")["gearControl"]
    assert control["workstation"] == control["spark"] == 2 and control["ownerReserved"]
    plan["gearControl"] = control
    hold = w / "workstation-gpu-hold.json"
    plan["reservation"] = lane.pin(hold)
    assert (
        plan["reservation"]
        == "fd8e24d6c6d7c93e7748bd8c19f43a2b1434bd699a16c8a4ff68cbb5d5a3170e"
    )
    for name in units:
        assert (name in reg["units"] or name in additions) and name.startswith(
            (
                "TP275-bind",
                "TP275-panels",
                "TP275-ext-near",
                "TP275-opt-dices990",
                "TP277-",
                "TP278-",
                "TP280-",
                "TP276-",
            )
        )
        assert not (root / "results" / (name + ".json")).exists()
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
        guard()

    large_units = (
        "TP276-rooms",
        "TP278-transport",
        "TP277-cone",
        "TP277-layer",
        "TP277-ext-carrier",
        "TP277-hud",
        "TP278-transfer",
        "TP278-7encoder",
    )
    with lease(
        sl,
        out,
        large=any(n.startswith(large_units) for n in units),
        card="ToMpathy-" + block,
    ):
        for name in units:
            check()
            dest = root / "results" / (name + ".json")
            assert not dest.exists()
            t = time.time()
            lane.write(out / "active.json", {"unit": name, "started": t})
            try:
                result = compute(w, root, name, check)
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
