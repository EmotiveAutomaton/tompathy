"""Run the new answer tests against the existing CPU snapshot under its single lock."""
import json
import os
import sys
import time
from pathlib import Path


def run16(w, sequence, code_pin, attempt):
    plan = json.loads((w / "week42/blocks/108/spark_cpu.json").read_bytes())
    snap = Path(plan["cwd"])
    sys.path[:0] = plan["environment"]["PYTHONPATH"].split(":")
    os.chdir(snap)
    os.umask(0o077)
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    import day_topic_spark as host
    import word_table_lane as lane
    from w39_lock import END, check

    host.END = END
    if END != 1797868800 or any(lane.pin(snap / k) != v for k, v in plan["code"].items()):
        raise ValueError("CPU snapshot differs")
    root = w / "week42/part-two-20261216"
    root.mkdir(exist_ok=True)
    dest = root / attempt
    dest.mkdir()
    owner = lane.identity()
    task = dict(owner=owner, codePin=code_pin, packetPin=SHEET16, units=sequence,
                basePin=lane.pin(w/"week42/blocks/108/spark_cpu.json"), started=time.time())
    lane.write(dest / "plan.json", task)
    with lane.lease(host.LOCK):
        lane.write(dest / "owner.json", owner)
        try:
            check(w, root)
            host.guard(root)
            if host.available() < 14 or host.c_resident():
                raise lane.Busy("Admission")
            with lane.core.Guard(root, 0, deadline=time.monotonic()+END-time.time()) as thermal:
                last = 0

                def guard():
                    nonlocal last
                    check(w, root)
                    host.guard(root)
                    thermal.check()
                    if time.monotonic()-last > 3:
                        last = time.monotonic()
                        if host.available() < 8 or host.c_resident():
                            raise lane.Busy("Memory floor")

                for name in sequence:
                    guard()
                    file = root / (name + ".json")
                    if file.exists():
                        raise ValueError("Unit already filed")
                    started = time.time()
                    lane.write(dest / "active.json", dict(unit=name, started=started, owner=owner))
                    if name == "TP199-count":
                        result = talk_count(w, root, guard)
                    else:
                        result = answer_unit(w, root, guard, name)
                    guard()
                    lane.write(file, dict(unit=name, owner=owner, codePin=code_pin, packetPin=SHEET16,
                                          planPin=lane.pin(dest / "plan.json"), attempt=attempt,
                                          started=started, ended=time.time(), result=result))
                    if name == "TP199-count" and not result["opened"]:
                        break
                lane.write(dest / "complete.json", dict(owner=owner, at=time.time()))
        except BaseException as exc:
            lane.write(dest / "failed.json", dict(owner=owner, at=time.time(), error=type(exc).__name__))
            raise
        finally:
            lane.write(dest / "exiting.json", dict(owner=owner, at=time.time()))
    lane.write(dest / "released.json", dict(owner=owner, at=time.time()))
    return owner

