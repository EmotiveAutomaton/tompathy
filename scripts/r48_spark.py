"""Single admitted dec29a CPU lane on Spark. Historical snapshots supply code and inputs only."""

import os
import sys
import time
from pathlib import Path

import day_topic_spark as host
import r48_lock as lock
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
    old = w.parent / "r47/dec28a/dec28a-b17"
    require(
        lane.read(old / "released.json")["owner"]
        == lane.read(old / "failed.json")["owner"]
        == lane.read(old / "owner.json"),
        "Incomplete previous block",
    )
    require(plan["handoff"] == lane.pin(old / "plan.json"), "Previous plan changed")
    os.umask(0o077)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    gpu = plan["lane"] == "gpu"
    shared = rapid_gpu.lock_path(w) if gpu else host.LOCK
    if gpu:
        require(shared == Path("/home/agent/gpu.lock"), "Wrong GPU lease")
        require(
            (plan["units"], plan["step"])
            in (
                (["TP281-prosthetic-gpu"], "primary-107"),
                (["TP282-arena-gpu"], "primary-108"),
            ),
            "Unregistered GPU work",
        )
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
                queue = plan
                completed = {}
                for unit in queue["units"]:
                    controls.check()
                    if queue["step"] == "post-history":
                        from r48_queue import resolve

                        plan = resolve(queue, unit)
                        for path, digest in completed.items():
                            rapid_gpu.require_pin(path, digest)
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

                    for name, pin in plan.get("parents", {}).items():
                        require(name in registered["units"], "unregistered dependency")
                        rapid_gpu.require_pin(root / "results" / (name + ".json"), pin)
                    if gpu:
                        if plan["step"] == "primary-107":
                            import r48_arena

                            res = r48_arena.run(root, plan, unit, controls)
                        else:
                            import r48_interaction

                            res = r48_interaction.run(root, plan, unit, controls)
                    elif plan["step"] == "transfer-b":
                        require(
                            plan["units"] == ["TP285-transfer"],
                            "Unexpected Spark transfer unit",
                        )
                        import r48_transfer_b

                        res = r48_transfer_b.run(root, plan, controls.check)
                    elif plan["step"] == "score-108":
                        require(
                            plan["units"] == ["TP282-arena-gpu", "TP282-ext-traps"],
                            "Unexpected Q108 analysis",
                        )
                        import r48_resolution

                        res = r48_resolution.run(root, plan, unit, controls.check)
                    elif plan["step"] == "score-107":
                        require(
                            plan["units"]
                            == ["TP281-prosthetic-gpu", "TP281-ext-length"],
                            "Unexpected Q107 analysis",
                        )
                        import r48_select

                        res = r48_select.run(root, plan, unit, controls.check)
                    elif plan["step"] in ("community-omit", "room-supplements"):
                        expected = ["TP285-ext-largest"]
                        if plan["step"] == "room-supplements":
                            expected.append("TP285-reactions")
                        require(plan["units"] == expected, "Unexpected analysis")
                        if unit == "TP285-ext-largest":
                            import r48_largest

                            res = r48_largest.run(root, plan, unit, controls.check)
                        else:
                            import r48_rooms

                            res = r48_rooms.run(root, plan, unit, controls.check)
                    else:
                        require(plan["step"] == "capped-room", "Unexpected CPU step")
                        import r48_history

                        res = r48_history.run(root, plan, unit, controls.check)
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
                    if queue["step"] == "post-history":
                        written = lane.read(dest)
                        require(
                            written["owner"] == owner
                            and written["unit"] == unit
                            and written["plan"] == lane.pin(out / "plan.json"),
                            "Unbound unit receipt",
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
