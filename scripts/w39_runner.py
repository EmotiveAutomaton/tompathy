"""Dispatch one committed block lane. Jobs park cooperatively so their owned model can unload."""

import argparse
import os
import subprocess
import time
from pathlib import Path

import word_table_lane as lane
from w39_lock import END, SafetyStop, check


def ready_files(unit):
    return all(Path(path).is_file() for path in unit["needs_files"])


def verify(plan):
    if plan["deadline_unix"] != END or plan.get("yield_files"):
        raise ValueError("Wrong deadline or unsupported yield files")
    cwd = Path(plan["cwd"])
    for name, digest in plan["code"].items():
        file = (cwd / name).resolve()
        if not file.is_relative_to(cwd.resolve()) or lane.pin(file) != digest:
            raise ValueError("Registration differs: " + name)
    for name, digest in lane.read(cwd / "code.json").items():
        file = (cwd / name).resolve()
        if not file.is_relative_to(cwd.resolve()) or lane.pin(file) != digest:
            raise ValueError("Snapshot differs: " + name)
    ids = []
    for u in plan["units"]:
        if u["id"] in ids or set(u["needs"]) - set(ids) or not u["expected"]:
            raise ValueError("Duplicate or misordered unit or missing outputs")
        if not u["cmd"] or not all(isinstance(arg, str) for arg in u["cmd"]):
            raise ValueError("Expected an argument vector")
        if u["scriptPin"] != plan["code"][u["script"]]:
            raise ValueError("Unit module differs")
        ids.append(u["id"])


def run(queue, arm):
    plan = lane.read(queue)
    verify(plan)
    week, sd = Path(plan["week"]), Path(plan["state_dir"])
    check(week, sd)
    stamp = lane.read(arm)
    from w39_lock import BLOCK_SECONDS

    if (
        stamp["block"] != plan["block"]
        or stamp["block_end_unix"] - stamp["armed_unix"] != BLOCK_SECONDS
        or stamp["queues"].get(plan["lane"]) != lane.pin(queue)
    ):
        raise ValueError("Arming record differs from committed queue")
    until = stamp["block_end_unix"]
    sd.mkdir(parents=True, exist_ok=True)
    state = {
        u["id"]: {"state": "pending", "tries": 0, "seconds": 0} for u in plan["units"]
    }
    terminal = {"done", "failed", "blocked", "waiting"}
    registered = [u for u in plan["units"] if not u["filler"]]
    start = time.time()
    idle = 0.0

    def save():
        lane.write(
            sd / "status.json",
            {
                "updated": lane.now(),
                "lane": plan["lane"],
                "owner": owner,
                "queuePin": lane.pin(queue),
                "idleSeconds": idle,
                "units": state,
            },
        )

    def eligible(u):
        entry = state[u["id"]]
        return (
            entry["state"] not in terminal
            and entry.get("after", 0) <= time.time()
            and ready_files(u)
            and all(state[d]["state"] == "done" for d in u["needs"])
        )

    with lane.lease(sd / "runner.lock"):
        if (sd / "owner.json").exists():
            raise ValueError(
                "Block lane already armed; inspect its exact owner and preserve state"
            )
        owner = {**lane.identity(), "at": lane.now()}
        lane.write(sd / "owner.json", owner)
        if plan["lane"] == "workstation_gpu":
            lane.write(week / "workstation-dispatcher.json", owner)
        save()
        try:
            while True:
                check(week, sd)
                if (sd / "RETIRE").exists():
                    break
                for u in registered:
                    e = state[u["id"]]
                    if e["state"] in terminal:
                        continue
                    if any(
                        state[d]["state"] in ("failed", "blocked") for d in u["needs"]
                    ):
                        e.update(state="blocked", reason="Predecessor failed")
                    elif time.time() >= until and (
                        not ready_files(u)
                        or e["state"] == "retry_wait"
                        or any(state[d]["state"] == "waiting" for d in u["needs"])
                    ):
                        e.update(
                            state="waiting",
                            reason="File or admission unavailable at block end",
                        )
                done = all(state[u["id"]]["state"] in terminal for u in registered)
                if done and not (sd / "BLOCK_DONE.json").exists():
                    save()
                    lane.write(
                        sd / "BLOCK_DONE.json",
                        {
                            "owner": owner,
                            "listed": len(registered),
                            "at": lane.now(),
                            "units": state,
                        },
                    )
                unit = next((u for u in registered if eligible(u)), None)
                if unit is None and not any(
                    state[u["id"]]["state"] == "retry_wait" for u in registered
                ):
                    fillers = [u for u in plan["units"] if u["filler"] and eligible(u)]
                    # Preserve queue order within each phase. The signed roster of each filler comes first.
                    unit = min(fillers, key=lambda u: bool(u.get("rosterMilestone") and Path(u["rosterMilestone"]).is_file()), default=None)
                if unit is None:
                    if done and all(
                        state[u["id"]]["state"] in terminal for u in plan["units"]
                    ):
                        break
                    before = time.time()
                    time.sleep(15)
                    idle += time.time() - before
                    save()
                    continue
                e = state[unit["id"]]
                if any(lane.pin(Path(path)) != digest for path, digest in unit.get("inputPins", {}).items()):
                    e.update(state="failed", reason="Registered input receipt changed", ended=lane.now())
                    save()
                    continue
                e.update(state="running", tries=e["tries"] + 1, started=lane.now())
                park = sd / (unit["id"] + "-park-" + str(e["tries"]))
                env = {
                    **os.environ,
                    **plan.get("environment", {}),
                    "W39_PARK": str(park),
                    "W39_BLOCK_DIR": str(sd),
                    "W39_FETCH_MARKER_PIN": unit.get("transferReceiptPin", ""),
                }
                with (sd / (unit["id"] + ".log")).open("ab") as log:
                    proc = subprocess.Popen(
                        unit["cmd"],
                        cwd=plan["cwd"],
                        env=env,
                        stdin=subprocess.DEVNULL,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                    )
                    e["pid"] = proc.pid
                    save()
                    before = time.time()
                    while proc.poll() is None:
                        if unit["filler"] and (
                            (sd / "RETIRE").exists()
                            or any(eligible(u) for u in registered)
                        ):
                            park.touch(exist_ok=True)
                        time.sleep(1)
                    code = proc.wait()
                e.update(
                    exit=code,
                    ended=lane.now(),
                    seconds=e["seconds"] + time.time() - before,
                    nativeExited=True,
                )
                if code == 0 and all(Path(p).is_file() for p in unit["expected"]):
                    e.update(state="done")
                elif code == 76 and park.exists():
                    e.update(state="pending", after=0)
                elif code in (74, 75):
                    e.update(state="retry_wait", after=time.time() + 60)
                else:
                    e.update(
                        state="failed",
                        reason="Missing registered output"
                        if code == 0
                        else f"Worker exit {code}",
                    )
                save()
        except SafetyStop as exc:
            lane.write(sd / "safety.json", {"at": lane.now(), "reason": str(exc)})
        finally:
            save()
            lane.write(
                sd / "runner-exit.json",
                {"owner": owner, "at": lane.now(), "wall": time.time() - start},
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("queue", type=Path)
    parser.add_argument("arm", type=Path, nargs="?")
    args = parser.parse_args()
    if args.arm is None:
        verify(lane.read(args.queue))
    else:
        run(args.queue, args.arm)
