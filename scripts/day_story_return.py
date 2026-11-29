"""Verify the exact TP85 CPU release and collect its aggregate-only bundle."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

DAY = Path("/home/agent/tompathy-open/day-20261128")
JOB = "TP85-stories"
PLAN = "828032046aec016e92008905cacb62d8aa3a7b9ede63289043d033502fbb2ddb"
SOURCE = "50ee468762c6507745ef66e0a99808ad832775f01078096ef88d9a0f8da0f4e1"
TABLES = {"census.json", "build-a.json", "build-b.json"}
FILES = TABLES | {
    "owner.json",
    "receipt.json",
    "released.json",
    "complete.json",
    "heartbeat.json",
    "thermal.jsonl",
}


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify():
    import fcntl

    area = DAY / (JOB + "-a")
    if {f.name for f in area.iterdir()} != FILES or sha(DAY / (JOB + ".json")) != PLAN:
        raise ValueError("Unexpected source registration or result inventory")
    owner, release, rec = (
        read(area / f"{k}.json") for k in ("owner", "released", "receipt")
    )
    if (
        owner != rec["owner"]
        or owner != release["owner"]
        or owner["job"] != JOB
        or owner["registration"] != PLAN
        or release["exitCode"] != 0
        or not release["nativeExited"]
        or not release["cpuLeaseReacquired"]
        or rec["result"]["Q30"] != SOURCE
        or owner["bootId"]
        != Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    ):
        raise ValueError("Unverified source or terminal release")
    proc = Path("/proc") / str(owner["pid"]) / "stat"
    if (
        proc.exists()
        and proc.read_text().rsplit(")", 1)[1].split()[19] == owner["startTicks"]
    ):
        raise ValueError("Original worker remains live")
    with (DAY.parent / "rapid-20261127/TP61-vector-cpu.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if any(
            (area / f).is_symlink() or not 0 < (area / f).stat().st_size <= 2_000_000
            for f in FILES
        ):
            raise ValueError("Unregistered link or size")
        pins = {f: sha(area / f) for f in sorted(FILES)}
        if read(area / "complete.json") != {
            "sourceReceiptPin": pins["receipt.json"]
        } or rec["result"]["files"] != {f: pins[f] for f in TABLES}:
            raise ValueError("Unbound output")
        return {
            "files": pins,
            "sourceReceiptPin": pins["receipt.json"],
            "owner": owner,
            "nativeExited": True,
            "cpuLeaseReacquired": True,
        }


def receive():
    script = Path(__file__).resolve()
    raw = subprocess.check_output(["git", "show", "HEAD:scripts/day_story_return.py"])
    if raw != script.read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Commit the reviewed verifier before use on Spark")
    audit = json.loads(
        subprocess.check_output(
            ["ssh", "-o", "BatchMode=yes", "spark", "python3", "-B", "-", "verify"],
            input=raw,
        )
    )
    if set(audit["files"]) != FILES:
        raise ValueError("Unexpected returned names")
    root = Path(".local/day-20261128")
    dest = root / ("verified-TP85-stories-" + audit["sourceReceiptPin"][:12])
    dest.mkdir(exist_ok=True)
    if {p.name for p in dest.iterdir()} - FILES:
        raise ValueError("Unexpected file in private result directory")
    for name, h in audit["files"].items():
        path = dest / name
        if not path.exists():
            tmp = path.with_suffix(path.suffix + ".partial")
            subprocess.run(
                ["scp", "-B", f"spark:{DAY.as_posix()}/{JOB}-a/{name}", str(tmp)],
                check=True,
            )
            if sha(tmp) != h:
                raise ValueError("Transfer differs")
            tmp.rename(path)
        if sha(path) != h:
            raise ValueError("Different existing file")
    audit.update(mirror=dest.as_posix(), collectorPin=hashlib.sha256(raw).hexdigest())
    marker = root / (JOB + "-transfer.json")
    if marker.exists():
        if read(marker) != audit:
            raise ValueError("Preserve prior audit")
    else:
        with marker.open("x", encoding="utf8") as stream:
            json.dump(audit, stream, indent=2)
    return {"files": len(FILES), "sourceReceiptPin": audit["sourceReceiptPin"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("verify", "receive"))
    print(json.dumps((verify if parser.parse_args().action == "verify" else receive)()))
