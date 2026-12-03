"""Start one committed GPU lane after its predecessor finishes and releases both locks."""

import os
import subprocess
import sys
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import lock_path
from w39_lock import check
from w39_runner import verify


def start(week, previous, current):
    prior = week / "blocks" / str(previous) / "workstation_gpu"
    block = week / "blocks" / str(current)
    queue = week / "queues" / f"block-{current:02d}" / "workstation_gpu.json"
    arm = block / "armed.json"
    plan = lane.read(queue)
    stamp = lane.read(arm)
    check(week, block)
    if os.name != "nt" or (week / "workstation-gpu-hold.json").exists():
        return 75
    if stamp["block"] != current or stamp["queues"]["workstation_gpu"] != lane.pin(queue):
        raise ValueError("GPU handoff registration differs")
    verify(plan)
    owner = lane.read(prior / "owner.json")
    if lane.read(prior / "runner-exit.json")["owner"] != owner:
        raise ValueError("Predecessor release differs")
    from ctypes import WinDLL, byref, get_last_error, WinError
    from ctypes.wintypes import BOOL, DWORD, FILETIME, HANDLE
    lib = WinDLL("kernel32", use_last_error=True)
    lib.OpenProcess.argtypes = [DWORD, BOOL, DWORD]
    lib.OpenProcess.restype = HANDLE
    handle = lib.OpenProcess(0x1000, False, owner["pid"])
    if handle:
        try:
            times = [FILETIME() for _ in range(4)]
            if not lib.GetProcessTimes(HANDLE(handle), *[byref(t) for t in times]):
                raise WinError(get_last_error())
            created = times[0].dwHighDateTime << 32 | times[0].dwLowDateTime
            if created == owner["createdTicks"] and not (times[1].dwLowDateTime or times[1].dwHighDateTime):
                return 75
        finally:
            lib.CloseHandle(HANDLE(handle))
    elif get_last_error() != 87:
        raise WinError(get_last_error())
    if (block / "workstation_gpu/owner.json").exists():
        raise ValueError("An owner already exists for the successor")
    with lane.lease(prior / "runner.lock"), lane.lease(lock_path(week.parent / "rapid-20261127")):
        pass
    env = {**os.environ, **plan["environment"]}
    for key in ("W39_BLOCK_DIR", "W39_PARK", "W39_FETCH_MARKER_PIN"):
        env.pop(key, None)
    with (block / "workstation_gpu-launch.log").open("xb") as log:
        proc = subprocess.Popen([sys.executable, "-B", "scripts/w39_runner.py", str(queue), str(arm)],
            env=env, cwd=plan["cwd"], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NEW_PROCESS_GROUP)
    lane.write(block / "workstation_gpu-launch.json", {"at": lane.now(), "launcherPid": proc.pid,
               "registrationCommit": stamp["registeredCommit"], "queuePin": lane.pin(queue), "previous": owner})
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(start(Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])))
    except lane.Busy:
        raise SystemExit(74)
