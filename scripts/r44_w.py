"""Workstation, one counted process. Never acquires the workstation GPU."""

import os
import runpy
import sys
import time
from pathlib import Path

import r44_lock as lock
import word_table_lane as lane
from tompathy_engine.eval.back_half.resources import benchmark_priority, guard


def compute(w, root, name, check):
    import r44_workstation

    return r44_workstation.compute(w, root, name, check)


def run(block, units):
    benchmark_priority(1)
    w = Path(".local/week-20261129").resolve()
    root = w.parent / lock.IDENTITY
    sl = Path("../SoundingLine/sounding-line").resolve()
    out = root / block
    assert block.startswith("dec22a-w") and units and os.name == "nt"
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
                *Path(__file__).parent.glob("r44_*.py"),
                Path("scripts/engine-two-day-job.py"),
            ]
        },
    }
    lane.write(out / "plan.json", plan)
    lease = runpy.run_path("scripts/engine-two-day-job.py")["lease"]

    def check():
        lock.check(
            root, block, [w, w / "week42", w.parent / "bench", w.parent / "word-table"]
        )
        guard()

    with lease(sl, out, card="ToMpathy-" + block):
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
