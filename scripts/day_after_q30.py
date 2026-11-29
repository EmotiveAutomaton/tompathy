"""Release the parked Q24b only after Q30's exact terminal and complete archive audit."""

import json
import os
import select
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from day_archive_audit import audit, read, sha

BASE = Path("/home/agent/tompathy-open")
DAY = BASE / "day-20261128"
WEEK = BASE / "week-20261122"
RAPID = BASE / "rapid-20261127"
CONTROL = DAY / "after-Q30-filler"
FILLER = WEEK / "jobs/Q24b"
SOURCE = DAY / "archive-b/jobs/Q30"
MARKERS = (WEEK / "priority.pending", FILLER / "YIELD")
END = 1795968000


def now():
    return datetime.now(UTC).isoformat()


def save(name, value):
    with (CONTROL / name).open("x", encoding="utf8") as f:
        json.dump(value, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())


def native(pid):
    p = Path("/proc") / str(pid) / "stat"
    try:
        fields = p.read_text().rsplit(")", 1)[1].split()
    except FileNotFoundError:
        return None
    return None if fields[0] == "Z" else fields[19]


def check():
    if time.time() >= END or any(
        (d / "STOP").exists()
        for d in (
            CONTROL,
            DAY,
            DAY / "archive-b",
            DAY / "archive",
            SOURCE,
            FILLER,
            WEEK,
            RAPID,
            BASE / "person-teacher-20261121",
            BASE / "person-teacher-20261121/cb",
            BASE / "word-table-20261120",
        )
    ):
        raise RuntimeError("Study cutoff or STOP")


def binds(p, owner):
    return (
        read(p / "owner.json") == owner
        and Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        == owner["bootId"]
    )


def validate_markers(cfg):
    for p, entry in zip(MARKERS, cfg["markers"], strict=True):
        if (
            p.is_symlink()
            or not p.is_file()
            or (p.stat().st_ino, sha(p), p.stat().st_mtime_ns)
            != (entry["inode"], entry["sha256"], entry["mtimeNs"])
            or p.with_name(p.name + ".round38-released").exists()
        ):
            raise ValueError("Priority marker ownership, content or timestamp changed")


def prior_results(cfg):
    for name, folder in (
        ("Q35", DAY / "jobs/Q35"),
        ("Q36", DAY / "jobs/Q36"),
        ("Q33", DAY / "archive-b/jobs/Q33"),
    ):
        h = cfg["completed"][name]
        rel = read(folder / "released.json")
        if (
            sha(folder / "receipt.json") != h
            or read(folder / "complete.json") != {"sourceReceiptPin": h}
            or rel["owner"] != read(folder / "owner.json")
            or rel["exitCode"] != 0
            or not all(
                rel[k] for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
            )
        ):
            raise ValueError("Unverified earlier priority job")
    q31 = RAPID / "jobs/Q31"
    for k, h in cfg["q31Terminal"].items():
        if k not in ("owner.json", "failed.json", "released.json") or sha(q31 / k) != h:
            raise ValueError("The preserved Q31 terminal changed")
    if (
        set(cfg["q31Terminal"]) != {"owner.json", "failed.json", "released.json"}
        or (q31 / "receipt.json").exists()
        or read(q31 / "released.json")["exitCode"] != 1
    ):
        raise ValueError("Unexpected Q31 terminal state")


def filler(cfg):
    f = cfg["filler"]
    if (
        not binds(FILLER, f)
        or native(f["pid"]) != str(f["startTicks"])
        or any(
            (FILLER / name).exists()
            for name in ("complete.json", "failed.json", "released.json")
        )
    ):
        raise ValueError("The original parked filler is no longer eligible")


def run(pin):
    import fcntl

    plan = CONTROL / "plan.json"
    if sha(plan) != pin:
        raise ValueError("Handoff registration changed")
    cfg = read(plan)
    if any(
        sha(Path(__file__).with_name(k)) != cfg["scripts"][k]
        for k in ("day_archive_audit.py", "day_after_q30.py")
    ):
        raise ValueError("Collector or observer code differs")
    q = cfg["q30"]
    if not binds(SOURCE, q) or native(q["pid"]) != str(q["startTicks"]):
        raise ValueError("Q30 identity differs before event attachment")
    check()
    prior_results(cfg)
    filler(cfg)
    validate_markers(cfg)
    fd = os.pidfd_open(q["pid"])
    try:
        if native(q["pid"]) != str(q["startTicks"]):
            raise ValueError("Q30 changed during event attachment")
        monitor = select.poll()
        monitor.register(fd, select.POLLIN)
        save(
            "armed.json",
            {
                "at": now(),
                "pid": os.getpid(),
                "startTicks": native(os.getpid()),
                "bootId": q["bootId"],
                "plan": pin,
            },
        )
        while not monitor.poll(60000):
            check()
    finally:
        os.close(fd)
    while not (SOURCE / "released.json").exists():
        check()
        time.sleep(2)
    check()
    result = audit("Q30")
    if result["owner"] != q or result["sourceArchivePin"] != cfg["storyPin"]:
        raise ValueError("The completed Q30 result differs")
    save("q30-verified.json", result)
    with Path("/home/agent/gpu.lock").open("rb") as lock:
        while True:
            check()
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                time.sleep(15)
        check()
        prior_results(cfg)
        filler(cfg)
        validate_markers(cfg)
        # Keep YIELD in place until both recorded guards have been verified under the lock.
        for path in MARKERS:
            path.rename(path.with_name(path.name + ".round38-released"))
        save(
            "released.json",
            {
                "at": now(),
                "plan": pin,
                "q30Receipt": result["sourceReceiptPin"],
                "fillerOwner": cfg["filler"],
                "archivedMarkers": cfg["markers"],
            },
        )


if __name__ == "__main__":
    try:
        run(sys.argv[1])
    except Exception as exc:
        save("failed.json", {"at": now(), "reason": str(exc)})
        raise
