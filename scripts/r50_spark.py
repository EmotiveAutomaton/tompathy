"""Round 50. Exclusive, outcome-blind qualification. No CPU decoding."""
import os
import sys
import time
from pathlib import Path

import day_topic_spark as host
import r50_lock as lock
import rapid_gpu
import word_table_lane as lane


QUEUES = {
    "pilot": ("gpu", ["TP294-cal-writer","TP294-cal-g91","TP294-cal-mini",
                      "TP295-cal-A91","TP295-cal-A92","TP295-cal-B"]),
    "bind": ("cpu", ["TP294-bind","TP295-bind","TP296-bind-B","TP295-cal-C",
                     "TP295-ext-clickers","TP294-cal-verifier"]),
    "rebind": ("cpu", ["TP295-bind","TP296-bind-B","TP295-cal-C",
                       "TP295-ext-clickers","TP294-cal-verifier"]),
    "layouts": ("cpu", ["TP296-cal-B"]),
}


def compute(root, plan, unit, controls):
    if plan["lane"] == "gpu":
        if unit=="TP294-cal-mini":
            from r50_mini import compute as run
        elif unit=="TP295-cal-B":
            from r50_disclosure import compute as run
        else:
            from r50_pilot import compute as run
    elif unit.startswith("TP295-cal-C") or unit=="TP295-ext-clickers":
        from r50_mixture import compute as run
    elif unit=="TP294-cal-verifier":
        from r50_floor import run
    elif unit=="TP296-cal-B":
        from r50_layout import compute as run
    else:
        from r50_bind import compute as run
    return run(root,plan,unit,controls)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def run(root, block):
    w = root.parent.parent / "week-20261129"
    out = root / block
    plan = lane.read(out / "plan.json")
    require(
        plan["block"] == block
        and plan["packet"] == lock.PACKET
        and plan["identity"] == lock.IDENTITY,
        "Plan mismatch",
    )
    for f, h in plan["scripts"].items():
        rapid_gpu.require_pin(out / f, h)
    registered = lane.read(root / "qualification.json")
    allowed = set(registered["allowed"])
    require(
        plan["lane"] in ("cpu", "gpu")
        and plan["units"]
        and set(plan["units"]) <= allowed,
        "Unregistered CPU work",
    )
    require(
        plan["gear"] == 2 and plan["identity"] == registered["identity"],
        "Gear or packet",
    )
    require(len(set(plan["units"])) == len(plan["units"]), "Duplicate")
    lock.check(root, block, [w])
    require(plan["units"] == QUEUES[plan["step"]][1] and plan["lane"] == QUEUES[plan["step"]][0], "Unregistered phase")
    require(registered["review"] == plan["review"] and registered["protocol"] == plan["protocol"], "Unverified registration")
    os.umask(0o077)
    os.sched_setaffinity(0, {0})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    gpu = plan["lane"] == "gpu"
    shared = rapid_gpu.lock_path(w) if gpu else host.LOCK
    if gpu:
        require(shared == Path("/home/agent/gpu.lock"), "Wrong GPU lease")
    require(os.sched_getaffinity(0) == {0} and os.getpriority(os.PRIO_PROCESS, 0) >= 10, "CPU admission")
    require(os.environ["CUDA_VISIBLE_DEVICES"] == ("0" if gpu else ""), "device")
    owner = lane.identity()
    started = time.time()

    class Controls:
        def check(self):
            lock.check(
                root,
                block,
                [
                    w,
                    w / "week42",
                    host.DAY,
                    host.OLD,
                    *(
                        w.parent / x
                        for x in (
                            "week-20261122",
                            "person-teacher-20261121",
                            "person-teacher-20261121/cb",
                            "word-table-20261120",
                        )
                    ),
                ],
            )
            thermal.check()
            if host.available() < (15 if getattr(self, "large", False) else 14):
                raise lane.Busy("Spark RAM floor")

    controls = Controls()
    # Role C runs alone. A busy CPU lock leaves the incumbent in place.
    with lane.lease(shared):
        require(not (out / "owner.json").exists(), "Block already ran")
        lane.write(out / "owner.json", owner)
        try:
            if host.available() < 14 or (gpu and host.c_resident()):
                raise lane.Busy("Spark admission")
            with lane.core.Guard(out, 0, deadline=float("inf")) as thermal:
                queue = plan
                completed = {}
                for unit in queue["units"]:
                    controls.check()
                    for path,pin in completed.items():
                        rapid_gpu.require_pin(path,pin)
                    controls.large = unit == "TP295-cal-A92"
                    controls.check()
                    dest = root/"results"/(unit+".json")
                    dest.parent.mkdir(exist_ok=True)
                    require(not dest.exists(), "Completed unit")
                    begin = time.time()
                    lane.write(
                        out / "active.json",
                        {
                            "unit": unit,
                            "started": begin,
                            "owner": owner,
                            "plan": lane.pin(out / "plan.json"),
                        },
                    )

                    for name, pin in plan.get("parents", {}).items():
                        require(name in registered["units"], "unregistered dependency")
                        rapid_gpu.require_pin(root / "results" / (name + ".json"), pin)
                    res = compute(root,plan,unit,controls)
                    controls.check()
                    lane.write(
                        dest,
                        {
                            "identity": lock.IDENTITY,
                            "block": block,
                            "unit": unit,
                            "owner": owner,
                            "plan": lane.pin(out / "plan.json"),
                            "started": begin,
                            "ended": time.time(),
                            "result": res,
                        },
                    )
                    completed[dest] = lane.pin(dest)
            lane.write(
                out / "done.json",
                {"owner": owner, "started": started, "ended": time.time()},
            )
        except BaseException as exc:
            lane.write(
                out / "failed.json",
                {"owner": owner, "error": type(exc).__name__, "at": time.time()},
            )
            raise
        finally:
            lane.write(out / "exiting.json", {"owner": owner, "at": time.time()})


if __name__ == "__main__":
    folder = Path(sys.argv[1]) / sys.argv[2]
    try:
        run(Path(sys.argv[1]), sys.argv[2])
    finally:
        if (folder / "exiting.json").exists() and lane.read(folder / "exiting.json")[
            "owner"
        ] == lane.identity():
            lane.write(
                folder / "released.json", {"owner": lane.identity(), "at": time.time()}
            )
