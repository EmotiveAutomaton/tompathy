"""Single admitted dec28a CPU lane on Spark. Historical snapshots supply code and inputs only."""

import os
import sys
import time
from pathlib import Path

import day_topic_spark as host
import r47_lock as lock
import rapid_gpu
import word_table_lane as lane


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
    registered = lane.read(root / "registration.json")
    allowed = set(registered["units"])
    if plan["units"] == ["TP275-ext-slot"]:
        require(
            plan.get("audit")
            == "67c17af9bae2280ecd5acd351a6fb42ca07bc13c11f0742dcbf25de32f252683"
            and plan.get("phase") == "slot"
            and plan.get("parents", {}).get("TP275-panels")
            == "61df20076b7b38689eb904d82072ed6563bde3717d249720aa77612d86d63135",
            "Missing or altered slot protocol or parent",
        )
        allowed.add("TP275-ext-slot")
    require(
        plan["lane"] == "cpu"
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
    old = w.parent / "r46/dec26a/dec26a-b22"
    require(
        lane.read(old / "released.json")["owner"]
        == lane.read(old / "done.json")["owner"]
        == lane.read(old / "owner.json"),
        "Incomplete previous block",
    )
    require(plan["handoff"] == lane.pin(old / "plan.json"), "Previous plan changed")
    os.umask(0o077)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    shared = host.LOCK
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
            if host.available() < 8:
                raise lane.Busy("Spark RAM floor")

    controls = Controls()
    # Role C runs alone. A busy CPU lock leaves the incumbent in place.
    with lane.lease(shared):
        require(not (out / "owner.json").exists(), "Block already ran")
        lane.write(out / "owner.json", owner)
        try:
            if host.available() < 14 or host.c_resident():
                raise lane.Busy("Spark admission")
            with lane.core.Guard(out, 0, deadline=float("inf")) as thermal:
                for unit in plan["units"]:
                    controls.check()
                    if plan.get("component"):
                        require(
                            plan["component"] == "pre-score-audit", "component binding"
                        )
                        dest = out / "components" / (unit + ".json")
                        dest.parent.mkdir(exist_ok=True)
                    else:
                        dest = root / "results" / (unit + ".json")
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
                    import r47_open

                    for name, pin in plan.get("parents", {}).items():
                        require(name in registered["units"], "unregistered dependency")
                        rapid_gpu.require_pin(root / "results" / (name + ".json"), pin)
                    res = r47_open.compute(root, plan, unit, controls.check)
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
