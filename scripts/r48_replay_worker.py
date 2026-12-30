"""Run the fixed-prediction audit under the original Spark CPU admission controls."""
import os
import sys
import time
from pathlib import Path

import day_topic_spark as host
import r48_lock as lock
import word_table_lane as lane


def run(out):
    root = out.parent
    w = root.parents[1] / "week-20261129"
    plan = lane.read(out / "plan.json")
    parent = root / plan["parent"]
    assert plan["block"] == out.name and plan["packet"] == lock.PACKET
    assert plan["gear"] == 2 and plan["lane"] == "cpu"
    assert host.LOCK == w.parent / "rapid-20261127/TP61-vector-cpu.lock"
    for script, h in plan["scripts"].items():
        assert lane.pin(out / script) == h
    assert lane.pin(parent / "plan.json") == plan["prior"]
    for file in ("owner", "done", "exiting", "released"):
        receipt = lane.read(parent / (file + ".json"))
        assert (receipt if file == "owner" else receipt["owner"]) == plan["owner"]
    source = plan["first"]
    previous = root / source["block"]
    assert lane.pin(previous / "plan.json") == source["plan"]
    assert lane.read(previous / "launch.json") == source
    assert lane.read(parent / "plan.json")["recovery"]["previous"] == source
    for name in ("failed", "exiting", "released"):
        assert lane.read(previous / (name + ".json"))["owner"] == source["owner"]
    assert os.environ["CUDA_VISIBLE_DEVICES"] == ""
    assert all(os.environ[k] == "1" for k in (
        "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "OMP_NUM_THREADS"
    ))
    os.umask(0o077)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    owner = lane.identity()
    lock.check(root, out.name, [w])
    shared = [w, w / "week42", host.DAY, host.OLD] + [
        w.parent / x for x in ("week-20261122", "person-teacher-20261121",
                               "person-teacher-20261121/cb", "word-table-20261120")
    ]
    try:
        with lane.lease(host.LOCK):
            assert not (out / "owner.json").exists()
            lane.write(out / "owner.json", owner)
            try:
                if host.available() < 14 or host.c_resident():
                    raise lane.Busy("Spark admission")
                with lane.core.Guard(out, 0, deadline=float("inf")) as thermal:
                    def check():
                        lock.check(root, out.name, shared)
                        thermal.check()
                        if host.available() < 8:
                            raise lane.Busy("Spark RAM floor")

                    check()
                    if plan.get("unit") == "TP282-ext-disclosure":
                        import r48_disclosure as audit
                    else:
                        import r48_replay_b as audit
                    report = audit.replay(root, plan["receipts"], check)
                    check()
                    lane.write(out / "replay.json", dict(
                        owner=owner, plan=lane.pin(out / "plan.json"), **report
                    ))
                lane.write(out / "done.json", {"owner": owner, "at": time.time()})
            except BaseException as error:
                lane.write(out / "failed.json", {
                    "owner": owner, "at": time.time(), "error": type(error).__name__
                })
                raise
            finally:
                lane.write(out / "exiting.json", {"owner": owner, "at": time.time()})
    finally:
        path = out / "exiting.json"
        if path.exists() and lane.read(path)["owner"] == owner:
            lane.write(out / "released.json", {"owner": owner, "at": time.time()})


if __name__ == "__main__":
    run(Path(sys.argv[1]))

