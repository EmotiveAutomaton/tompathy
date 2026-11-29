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


REPLY = "TP79-directed"
PEAK = "TP66-stories"
PEAK_PLAN = "1cb97bdfc15d44c3ce882462d2f9158b016ae87f435804790bbd76c795ee70e7"
TIMING = "TP65-stories"
OPENNESS = "TP76-openness"
INDEPENDENT = "TP65-76-independent-b"
STORY_PLANS = {
    JOB: PLAN,
    PEAK: PEAK_PLAN,
    TIMING: "82f726e85298095cf79d55aa71805e8088278b28b557f0ca67cc268fedab94bb",
    OPENNESS: "39f21891d089ccff9b999672678721c5b2a31d5b30a080b9901619bd99b422a9",
    INDEPENDENT: "5422fe4417c78edfc387b21f3dbdd6581d1b93132875abda55678938a9ecff2c",
}
REPLY_PLAN = "396ae30c1925c02b2dcb6af2186f7a31c0a8a8b52078ff48aa7c5adc35677390"
REPLY_SOURCE = "3f969483be34421e9ce2a0a03f9daf48dfb5e855a958bcce47c03fa936b026c4"
REPLY_TABLES = {"trained.json", "census.json", "control-counts.jsonl", "controls.json"}
REPLY_FILES = (FILES - TABLES) | REPLY_TABLES | {"progress.json"}


def returned_files(job):
    if job == INDEPENDENT:
        return (FILES - TABLES) | {"timing.json", "openness.json"}
    if job == OPENNESS:
        return FILES | {"pilot.json", "progress.json"}
    return REPLY_FILES if job == REPLY else FILES


def verify_vector_blocks(area):
    folder = area / "need-blocks"
    names = {f"from-{i:06d}.npz" for i in range(0, 49395, 100)}
    if folder.is_symlink() or {p.name for p in folder.iterdir()} != names:
        raise ValueError("Recovered vector inventory differs")
    manifest = hashlib.sha256()
    for name in sorted(names):
        p = folder / name
        if p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size <= 512_000:
            raise ValueError("Unexpected private vector block")
        manifest.update(name.encode() + bytes.fromhex(sha(p)))
    census = read(area / "census.json")
    pilot = read(area / "pilot.json")
    progress = read(area / "progress.json")
    gaps = pilot["probabilityGaps"]
    if not (
        census["privateManifest"] == manifest.hexdigest()
        and census["privateVectorFiles"] == len(names)
        and progress["total"] == progress["rows"] == census["sentences"] == 49395
        and pilot["rows"] == 100 and set(gaps) == {"curiosity", "SEEKING"}
        and gaps == census["probabilityGaps"] and all(0 <= x <= 1e-5 for x in gaps.values())
    ):
        raise ValueError("Unbound vectors, incomplete census or unmatched first 100")
    return {"privateVectorCount": len(names), "privateManifestPin": manifest.hexdigest()}


def verify(job=JOB):
    import fcntl

    area = DAY / (job + "-a")
    reply = job == REPLY
    plan, source, key, tables, files = (
        (REPLY_PLAN, REPLY_SOURCE, "Q33", REPLY_TABLES, REPLY_FILES)
        if reply
        else (STORY_PLANS[job], SOURCE, "Q30", TABLES, FILES)
    )
    expected = files | ({"private-designs"} if reply else set())
    if job == OPENNESS:
        files = returned_files(job)
        tables = TABLES | {"pilot.json", "progress.json"}
        expected = files | {"need-blocks"}
    if job == INDEPENDENT:
        files = returned_files(job)
        expected = files
        tables = {"timing.json", "openness.json"}
    if {f.name for f in area.iterdir()} != expected or sha(
        DAY / (job + ".json")
    ) != plan:
        raise ValueError("Unexpected source registration or result inventory")
    owner, release, rec = (
        read(area / f"{k}.json") for k in ("owner", "released", "receipt")
    )
    if (
        owner != rec["owner"]
        or owner != release["owner"]
        or owner["job"] != job
        or owner["registration"] != plan
        or release["exitCode"] != 0
        or not release["nativeExited"]
        or not release["cpuLeaseReacquired"]
        or rec["result"][key] != source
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
            for f in files
        ):
            raise ValueError("Unregistered link or size")
        pins = {f: sha(area / f) for f in sorted(files)}
        if read(area / "complete.json") != {
            "sourceReceiptPin": pins["receipt.json"]
        } or rec["result"]["files"] != {f: pins[f] for f in tables}:
            raise ValueError("Unbound output")
        opaque = verify_vector_blocks(area) if job == OPENNESS else {}
        if reply:
            folder = area / "private-designs"
            names = {"trained.npz"} | {
                f"{k}-{i:03d}.npz"
                for k in ("allSpeakers", "editFifths", "rotated")
                for i in range(200)
            }
            if folder.is_symlink() or {p.name for p in folder.iterdir()} != names:
                raise ValueError("Private design inventory differs")
            manifest = hashlib.sha256()
            for name in sorted(names):
                p = folder / name
                if p.is_symlink() or not 0 < p.stat().st_size < 200_000:
                    raise ValueError("Invalid private deck")
                manifest.update(name.encode() + bytes.fromhex(sha(p)))
            opaque = {
                "privateDesignCount": len(names),
                "privateManifestPin": manifest.hexdigest(),
            }
        return {
            **opaque,
            "files": pins,
            "sourceReceiptPin": pins["receipt.json"],
            "owner": owner,
            "nativeExited": True,
            "cpuLeaseReacquired": True,
        }


def receive(job=JOB):
    files = returned_files(job)
    script = Path(__file__).resolve()
    raw = subprocess.check_output(["git", "show", "HEAD:scripts/day_story_return.py"])
    if raw != script.read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Commit the reviewed verifier before use on Spark")
    audit = json.loads(
        subprocess.check_output(
            [
                "ssh",
                "-o",
                "BatchMode=yes",
                "spark",
                "python3",
                "-B",
                "-",
                "verify",
                "--job",
                job,
            ],
            input=raw,
        )
    )
    if set(audit["files"]) != files:
        raise ValueError("Unexpected returned names")
    root = Path(".local/day-20261128")
    dest = root / ("verified-" + job + "-" + audit["sourceReceiptPin"][:12])
    dest.mkdir(exist_ok=True)
    if {p.name for p in dest.iterdir()} - files:
        raise ValueError("Unexpected file in private result directory")
    for name, h in audit["files"].items():
        path = dest / name
        if not path.exists():
            tmp = path.with_suffix(path.suffix + ".partial")
            subprocess.run(
                ["scp", "-B", f"spark:{DAY.as_posix()}/{job}-a/{name}", str(tmp)],
                check=True,
            )
            if sha(tmp) != h:
                raise ValueError("Transfer differs")
            tmp.rename(path)
        if sha(path) != h:
            raise ValueError("Different existing file")
    audit.update(mirror=dest.as_posix(), collectorPin=hashlib.sha256(raw).hexdigest())
    marker = root / (job + "-transfer.json")
    if marker.exists():
        if read(marker) != audit:
            raise ValueError("Preserve prior audit")
    else:
        with marker.open("x", encoding="utf8") as stream:
            json.dump(audit, stream, indent=2)
    return {"files": len(files), "sourceReceiptPin": audit["sourceReceiptPin"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("verify", "receive"))
    parser.add_argument("--job", choices=(*STORY_PLANS, REPLY), default=JOB)
    args = parser.parse_args()
    print(json.dumps((verify if args.action == "verify" else receive)(args.job)))
