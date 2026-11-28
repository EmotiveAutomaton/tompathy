"""Return only TP80's 13 registered aggregate files after exact native exit and CPU release."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

REMOTE = "/home/agent/tompathy-open/day-20261128"
JOB = "TP80-spark-a"
PLAN = "16f87051b4b8aba77fb0bd1b9477bfeea8a6a2d46aaf2e5456669d35793145aa"
STUDY = "258d14c8405973cb7db874895a18a46e054241c3638e89d39bf73aef7941f02d"
ALLOWED = {"plant.npz"} | {
    f"k{k}-{arm}-{f}.npz"
    for k in (30, 100, 300)
    for arm in ("held", "plant")
    for f in (0, 1)
}


def read(p):
    return json.loads(p.read_bytes())


def sha(p):
    with p.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def verify():
    import fcntl

    base = Path(REMOTE)
    src = base / JOB
    r = read(src / "receipt.json")
    owner = read(src / "owner.json")
    release = read(src / "released.json")
    if (
        r["owner"] != owner
        or release["owner"] != owner
        or release["exitCode"] != 0
        or not release["nativeExited"]
        or not release["cpuLeaseReacquired"]
        or owner["registration"] != PLAN
        or sha(base / "TP80-spark.json") != PLAN
        or owner["bootId"]
        != Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        or r["result"]["source"] != STUDY
        or owner["job"] != "TP80-spark"
        or (src / "failed.json").exists()
    ):
        raise ValueError("Wrong TP80 source or terminal state")
    stat = Path("/proc") / str(owner["pid"]) / "stat"
    if (
        stat.exists()
        and stat.read_text().rsplit(")", 1)[1].split()[19] == owner["startTicks"]
    ):
        raise RuntimeError("Original TP80 worker is still alive")
    with (base.parent / "rapid-20261127/TP61-vector-cpu.lock").open("rb") as f:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        pin = sha(src / "receipt.json")
        if read(src / "complete.json") != {"sourceReceiptPin": pin}:
            raise ValueError("Wrong terminal binding")
        expected = r["result"]["files"]
        if (
            set(expected) != ALLOWED
            or {p.name for p in (src / "export").iterdir()} != ALLOWED
        ):
            raise ValueError("Unexpected export inventory")
        files = {
            k: sha(src / k)
            for k in ("receipt.json", "owner.json", "complete.json", "released.json")
        }
        for name, h in expected.items():
            p = src / "export" / name
            if (
                p.is_symlink()
                or not 0 < p.stat().st_size < 1_000_000_000
                or sha(p) != h
            ):
                raise ValueError("TP80 export pin or size differs")
            files["export/" + name] = h
        return {
            "sourceReceiptPin": pin,
            "files": files,
            "nativeExited": True,
            "leaseReacquired": True,
        }


def receive(commit):
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("Use the verified committed collector")
    tool = f"{REMOTE}/tools/{commit}/day_topic_return.py"
    remote_pin = subprocess.check_output(
        ["ssh", "-o", "BatchMode=yes", "spark", "sha256sum", tool], text=True
    ).split()[0]
    if remote_pin != sha(Path(__file__)):
        raise ValueError("Remote collector differs")
    audit = json.loads(
        subprocess.check_output(
            ["ssh", "-o", "BatchMode=yes", "spark", "python3", "-B", tool, "verify"]
        )
    )
    names = {"export/" + name for name in ALLOWED} | {
        "receipt.json",
        "owner.json",
        "complete.json",
        "released.json",
    }
    if set(audit["files"]) != names or not re.fullmatch(
        "[a-f0-9]{64}", audit["sourceReceiptPin"]
    ):
        raise ValueError("Unexpected return roster or receipt")
    root = Path(".local/day-20261128")
    dest = root / ("verified-TP80-" + audit["sourceReceiptPin"][:12])
    (dest / "export").mkdir(parents=True, exist_ok=True)
    for name, h in audit["files"].items():
        p = dest / name
        if not p.exists():
            tmp = p.with_suffix(p.suffix + ".partial")
            subprocess.run(
                ["scp", "-B", f"spark:{REMOTE}/{JOB}/{name}", str(tmp)], check=True
            )
            if sha(tmp) != h:
                raise ValueError("Transfer differs")
            tmp.rename(p)
        if sha(p) != h:
            raise ValueError("Existing private copy differs")
    if read(dest / "complete.json") != {"sourceReceiptPin": sha(dest / "receipt.json")}:
        raise ValueError("Local terminal proof differs")
    audit.update(mirror=dest.as_posix(), collectorPin=remote_pin)
    marker = root / "TP80-spark-transfer.json"
    if marker.exists():
        if read(marker) != audit:
            raise ValueError("Existing audit differs")
    else:
        with marker.open("x", encoding="utf8") as out:
            out.write(json.dumps(audit, indent=2) + "\n")
    return {"files": len(names), "sourceReceiptPin": audit["sourceReceiptPin"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("verify", "receive"))
    parser.add_argument("--commit")
    opt = parser.parse_args()
    print(json.dumps(verify() if opt.action == "verify" else receive(opt.commit)))
