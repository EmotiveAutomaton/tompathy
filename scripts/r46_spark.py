"""Single admitted dec26a lane on Spark. Historical snapshots supply code and inputs only."""

import os
import sys
import time
from contextlib import nullcontext
from pathlib import Path

import day_topic_spark as host
import r46_lock as lock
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
    gpu = plan["lane"] == "gpu"
    spot = gpu and plan["units"] == ["G86-tiebreak"]
    ratings = gpu and plan.get("component") == "small-ratings-v1"
    require(
        (
            gpu
            and "gatePins" in plan
            and (
                plan["units"] == ["Q105", "G86"] or (spot and "pair" in plan) or ratings
            )
        )
        or (
            plan["lane"] == "cpu"
            and all(
                x.startswith("TP") and not x.startswith("TP263-") for x in plan["units"]
            )
        ),
        "Wrong lane",
    )
    lock.check(root, block, [w])
    component = plan.get("component")
    policy = "policy" in plan
    activation = "activation" in plan
    if activation:
        import r46_activation

        require(
            not gpu
            and component is None
            and not policy
            and plan["units"] == [r46_activation.UNIT]
            and plan["activation"]
            == {"rules": r46_activation.RULES, "sources": r46_activation.PINS},
            "Invalid routing supplement",
        )
    if policy:
        import r46_policy_eval

        r46_policy_eval.validate(root, plan)
    quest = component == "quest-bind-v1"
    if quest or "quest" in plan or "TP274-r48-external-bench" in plan["units"]:
        import r46_quest

        registered = lane.read(root / "registration.json")["units"]
        r46_quest.validate(plan, registered)
    elif ratings:
        import r46_smalljudge

        require(
            plan["units"] in (r46_smalljudge.tr.UNITS, r46_smalljudge.tr.UNITS[1:])
            and set(plan["units"])
            <= set(lane.read(root / "registration.json")["units"])
            and plan["ratings"]["rules"] == r46_smalljudge.RULES
            and not (spot or activation or policy),
            "Invalid small-generator rating component",
        )
    elif component is not None:
        import r46_range
        import r46_transfer

        require(
            not gpu
            and (
                (
                    component == r46_transfer.PREFIX
                    and plan["units"] == r46_transfer.UNITS
                )
                or (
                    component == r46_range.COMPONENT
                    and plan["units"] in (r46_transfer.UNITS, r46_transfer.UNITS[1:])
                    and "previous" in plan
                )
            )
            and set(plan["units"])
            <= set(lane.read(root / "registration.json")["units"]),
            "Unregistered CPU generation component",
        )
    if set(plan["units"]) & {"TP271-ext-room", "TP268-human", "TP269-human"}:
        require(
            not gpu and lane.read(root / "room-parent.json") == plan["roomParent"],
            "Missing or changed bank verification",
        )
    os.umask(0o077)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    shared = rapid_gpu.lock_path(w) if gpu else host.LOCK
    if gpu:
        import r46_gpu

        r46_gpu.validate(root, plan["gatePins"])
        require(shared == Path("/home/agent/gpu.lock"), "Wrong shared GPU lock")
        if spot:
            import r46_spot

            require(
                rapid_gpu.C == (r46_spot.MODEL, r46_spot.PIN)
                and r46_spot.UNIT in lane.read(root / "registration.json")["units"],
                "Unregistered judge",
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
    with lane.lease(shared), lane.lease(host.LOCK) if spot else nullcontext():
        require(not (out / "owner.json").exists(), "Block already ran")
        lane.write(out / "owner.json", owner)
        try:
            if host.available() < 14 or host.c_resident():
                raise lane.Busy("Spark admission")
            if component is not None:
                (out / "components").mkdir()
            with lane.core.Guard(out, 0, deadline=float("inf")) as thermal:
                for unit in plan["units"]:
                    controls.check()
                    dest = root / "results" / (unit + ".json")
                    require(not dest.exists(), "Completed unit")
                    if component is not None:
                        dest = out / "components" / (unit + ".json")
                        require(not dest.exists(), "Component already recorded")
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
                    if spot:
                        res = r46_spot.benchmark(root, out, controls)
                    elif ratings:
                        res = r46_smalljudge.run(root, out, unit, controls)
                    elif gpu:
                        res = r46_gpu.benchmark(root, out, controls, unit)
                    elif activation:
                        res = r46_activation.compute(root, plan, controls.check)
                    elif policy:
                        res = r46_policy_eval.compute(
                            w, root, plan["policy"], unit, controls.check
                        )
                    elif quest:
                        res = r46_quest.run(plan, registered, controls.check)
                    elif component == "small-range-v1":
                        res = r46_range.run(root, unit, plan, controls.check)
                    elif component is not None:
                        res = r46_transfer.run(root, unit, plan, controls.check)
                    else:
                        import r46_units

                        res = r46_units.compute(w, root, unit, controls.check)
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
