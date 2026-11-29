"""Verify completed archive scoring on Spark. Return only aggregate counts and binding hashes."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path("/home/agent/tompathy-open/day-20261128/archive-b")
REG = "58f69857fbdc607a3bff1a73991d89343476c0cdecd46ba74ce6321781a768fa"


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def audit(job):
    if job not in ("Q33", "Q30") or sha(ROOT / "spark.json") != REG:
        raise ValueError("Unregistered archive job")
    area = ROOT / "jobs" / job
    rec = read(area / "receipt.json")
    owner = read(area / "owner.json")
    release = read(area / "released.json")
    if (
        owner != rec["owner"]
        or owner != release["owner"]
        or owner["job"] != job
        or owner["registration"] != REG
        or release["exitCode"] != 0
        or not all(
            release[k] for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
        )
        or rec["status"] != "complete"
        or owner["bootId"]
        != Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    ):
        raise ValueError("Missing matching terminal release")
    proc = Path("/proc") / str(owner["pid"]) / "stat"
    if (
        proc.exists()
        and proc.read_text().rsplit(")", 1)[1].split()[19] == owner["startTicks"]
    ):
        raise ValueError("Original worker remains live")
    names = {p.relative_to(area).as_posix() for p in area.rglob("*") if p.is_file()}
    expected = rec["artifacts"]
    if set(expected) | {"released.json", "complete.json", "receipt.json"} != names:
        raise ValueError("Terminal inventory differs")
    for name, digest in expected.items():
        f = area / name
        if (
            not f.resolve().is_relative_to(area.resolve())
            or f.is_symlink()
            or sha(f) != digest
        ):
            raise ValueError("Archive verification failed")
    source = sha(area / "receipt.json")
    if read(area / "complete.json") != {"sourceReceiptPin": source}:
        raise ValueError("Wrong completion hash")
    result = rec["result"]["frozen"]
    report = {
        "job": job,
        "sourceReceiptPin": source,
        "sourceArchivePin": rec["result"]["sourcePin"],
        "owner": owner,
        "release": release,
        "files": len(names),
        "coverage": {
            k: result[k]
            for k in (
                "rows",
                "orderedPin",
                "seconds",
                "speakerCount",
                "conversationCount",
                "blankMessages",
                "first100",
            )
        },
        "first1000": result.get("first1000"),
        "scope": "Verification in place. Only counts, timings and binding hashes returned.",
    }
    if job == "Q30":
        report.update(story_coverage(area, rec))
    return report


def story_coverage(area, rec):
    result = rec["result"]
    if (
        result["stories"],
        result["sentences"],
        result["writers"],
        result["frozen"]["rows"],
    ) != (2779, 49395, 2662, 49395):
        raise ValueError("Different recalled-story census")
    arms = {}
    for name, count in (("loss", 2779), ("sentence", 49395)):
        summary = read(area / name / "complete.json")
        protocol = area / name / "protocol.json"
        if (
            summary != result[name]
            or summary["rows"] != count
            or not 0 <= summary["valid"] <= count
            or summary["seconds"] <= 0
            or summary["protocolPin"] != sha(protocol)
            or read(protocol)["inputPin"] != summary["inputPin"]
        ):
            raise ValueError("Incomplete Q30 reader arm")
        arms[name] = {
            k: summary[k]
            for k in ("rows", "valid", "seconds", "protocolPin", "inputPin")
        }
    return {
        "stories": result["stories"],
        "sentences": result["sentences"],
        "writers": result["writers"],
        "readerArms": arms,
        "combinedFirst100": result["combinedFirst100"],
    }


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1])))
