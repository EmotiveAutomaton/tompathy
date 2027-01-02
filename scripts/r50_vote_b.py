"""Primary components only. One lane lease per registered block."""

import os
import sys
import time
from pathlib import Path

import day_topic_spark as host
import r50_primary_lock as lock
import rapid_gpu
import word_table_lane as lane

UNITS = ["TP295-rooms"]
QUEUES = {
    "vote": ("cpu", UNITS),
    "approval": ("cpu", ["TP296-awry"]),
    "pairs": ("cpu", ["TP294-track2"]),
    "training": ("cpu", ["TP294-track2"]),
    "relations": ("cpu", ["TP294-track2"]),
    "pressure": ("cpu", ["TP295-q113"]),
    "Q113": ("gpu", ["TP295-q113"]),
}
SEAL = "a11f52dad307e587b2a8a48fd8be00c71202ca524a5d009a2ba4c54416d8068c"


def permit(root, plan):
    reg = lock.check(root, plan["block"])
    path = root / plan["block"] / "request.json"
    require(
        plan["phase"] == "stage1"
        and plan["authorization"] == SEAL == lane.pin(root / "STAGE1"),
        "Stage 1",
    )
    require(
        plan["request"] == lane.pin(path)
        and plan["job"] == plan["step"] in QUEUES
        and plan["lane"] == QUEUES[plan["step"]][0],
        "request",
    )
    request = lane.read(path)
    for key in (
        "lane",
        "step",
        "job",
        "units",
        "parents",
        "component",
        "authorization",
    ):
        require(request[key] == plan[key], "request mismatch")
    component, parents = {
        "approval": ("approval-head", {"TP296-bind-B", "TP296-cal-B"}),
        "vote": (
            "room-choices",
            {"TP296-bind-B", "TP296-cal-B", "TP295-bind", "TP295-cal-C"},
        ),
        "Q113": (
            "primary-histories",
            {"TP295-bind", "TP294-cal-writer", "TP295-cal-A91", "TP295-cal-A92"},
        ),
        "pressure": (
            "pressure-audit",
            {
                "TP294-bind",
                "TP294-cal-writer",
                "TP295-bind",
                "TP295-cal-A91",
                "TP295-cal-A92",
            },
        ),
        "relations": (
            "training-relations",
            {"TP294-bind", "TP295-bind", "TP294-cal-verifier"},
        ),
        "training": ("adapter-inputs", {"TP294-bind", "TP295-bind", "TP294-cal-mini"}),
        "pairs": (
            "pair-support",
            {
                "TP294-bind",
                "TP295-bind",
                "TP294-cal-mini",
                "TP294-cal-verifier",
                "TP294-cal-writer",
                "TP294-cal-g91",
            },
        ),
    }[plan["job"]]
    require(
        request["component"] == component and set(request["parents"]) == parents,
        "bindings",
    )
    require(
        set(plan["units"]) <= set(reg["allowed"])
        and plan["units"] == QUEUES[plan["step"]][1],
        "wrong component",
    )
    for k, h in request["parents"].items():
        require(
            h == reg["parents"][k] == lane.pin(root / "results" / (k + ".json")),
            "parent",
        )
    for k, h in request["scripts"].items():
        require(plan["scripts"][k] == h, "component operator")
    require(request["scripts"]["r50_primary_lock.py"] == reg["lock"], "lock")
    if plan["job"] == "Q113":
        from r50_histories import permit_writer

        permit_writer(root, reg, request, plan)
        return reg
    if plan["job"] in {"pairs", "pressure", "training", "relations"}:
        for filename in (
            "r50_contest.py",
            "r50_pilot.py",
            "r50_cuda.py",
            "r50_lock.py",
        ):
            require(
                request["scripts"][filename] == reg["scripts"][filename],
                "registered reader controls",
            )
        for key in parents:
            if "-cal-" in key:
                require(
                    lane.read(root / "results" / (key + ".json"))["result"]["passed"],
                    "qualification",
                )
        return reg
    cells = lane.read(root / "results/TP296-cal-B.json")["result"]["cells"]
    if plan["job"] == "approval":
        require(all(cells[k]["passed"] for k in ("S2", "S3")), "approval controls")
        return reg
    require(
        cells["prism"]["passed"]
        and lane.read(root / "results/TP295-cal-C.json")["result"]["passed"],
        "controls",
    )
    prev = root / "jan01a-b06/components/TP295-rooms.json"
    require(
        lane.pin(prev)
        == "73b7b8532e0f55981d3dfd573ee8349a5b18490191551cd491c4aa2c5d58eb25",
        "layout",
    )
    return reg


def compute(root, plan, unit, controls):
    if plan["job"] == "Q113":
        from r50_histories import run
    elif plan["job"] == "relations":
        from r50_relations import run
    elif plan["job"] == "training":
        from r50_training import run
    elif plan["job"] == "pressure":
        from r50_pressure import run
    elif plan["job"] == "pairs":
        from r50_pairs import run
    elif plan["job"] == "approval":
        from r50_approval import run
    else:
        from r50_vote import run

    return run(root, plan, unit, controls)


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
    registered = permit(root, plan)
    allowed = set(registered["allowed"])
    require(
        plan["lane"] in ("cpu", "gpu")
        and plan["units"]
        and set(plan["units"]) <= allowed,
        "Unregistered component",
    )
    require(
        plan["gear"] == 2 and plan["identity"] == registered["identity"],
        "Gear or packet",
    )
    require(len(set(plan["units"])) == len(plan["units"]), "Duplicate")
    lock.check(root, block, [w])
    require(
        plan["units"] == QUEUES[plan["step"]][1]
        and plan["lane"] == QUEUES[plan["step"]][0],
        "Unregistered phase",
    )
    require(
        registered["review"] == plan["review"]
        and registered["protocol"] == plan["protocol"],
        "Unverified registration",
    )
    os.umask(0o077)
    os.sched_setaffinity(0, {0})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    gpu = plan["lane"] == "gpu"
    shared = rapid_gpu.lock_path(w) if gpu else host.LOCK
    if gpu:
        require(shared == Path("/home/agent/gpu.lock"), "Wrong GPU lease")
    require(
        os.sched_getaffinity(0) == {0} and os.getpriority(os.PRIO_PROCESS, 0) >= 10,
        "CPU admission",
    )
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
    # Acquire only the registered lane. An incumbent keeps its lease.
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
                    for path, pin in completed.items():
                        rapid_gpu.require_pin(path, pin)
                    controls.large = False
                    lane.write(
                        out / "progress.json",
                        {
                            "step": unit,
                            "done": len(completed),
                            "total": len(plan["units"]),
                        },
                    )
                    controls.check()
                    dest = out / "components" / (unit + ".json")
                    dest.parent.mkdir(exist_ok=True)
                    require(
                        not dest.exists()
                        and not (root / "results" / dest.name).exists(),
                        "Completed unit",
                    )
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
                    res = compute(root, plan, unit, controls)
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
