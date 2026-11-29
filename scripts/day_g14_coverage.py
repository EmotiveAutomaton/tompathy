"""File G14r after exact release and verification of the original prefix and new suffix."""

import hashlib
import sys
from pathlib import Path

import day_resume
import rapid_gpu
from day_gpu import verified
from day_standing_coverage import DAY, OLD, REG
from rapid_head_check import bound
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import W, pin, read

PREFIX = "d5535116369279e1994f4ec1b052b6bd64377488f6dc41f69784440700725587"
INPUT = "a61e1a161a62204fff17596fe28caf7e53a3c03abf4040079737ea32b3a6f88d"
OWNER = (111408, 134403945947741104)


def joined_counts(prefix, suffix, saved, terminal):
    first = prefix["nextOrdinal"]
    if (
        prefix["firstOrdinal"] != 0
        or first != 928
        or len(prefix["files"]) != first
        or prefix["valid"] != 928
        or suffix["firstOrdinal"] != first
        or suffix["nextOrdinal"] != 6600
        or len(suffix["files"]) != 6600 - first
    ):
        raise ValueError("Different registered G14 prefix or suffix boundaries")
    expected = {
        "job": "G14r",
        "rows": 6600,
        "prefixRows": first,
        "suffixRows": 6600 - first,
        "prefixValid": prefix["valid"],
        "valid": prefix["valid"] + suffix["valid"],
    }
    if (
        expected != saved
        or expected != terminal
        or not 0 <= suffix["valid"] <= 6600 - first
    ):
        raise ValueError("Joined G14r counts differ from saved responses")
    return expected


def coverage():
    sys.path.insert(0, str(Path.cwd().parent / "SoundingLine/sounding-line"))
    from runners.stage9.process_identity import native_identity

    area = DAY / "jobs/G14r"
    cfg = read(bound(DAY / "workstation.json", REG))
    verified(area, REG)
    record = read(area / "receipt.json")
    owner = read(area / "owner.json")
    if (
        (owner["pid"], owner["createdTicks"]) != OWNER
        or owner["job"] != "G14r"
        or record["owner"] != owner
        or record["status"] != "complete"
        or owner["commit"] != cfg["commit"]
    ):
        raise ValueError("Different G14r worker or terminal status")
    native = native_identity(owner["pid"])
    if native and native["created_ticks"] == owner["createdTicks"]:
        raise ValueError("Original G14r worker is live")
    prior = day_resume.original(OLD, "G14", cfg)
    if prior["inputManifest"] != cfg["inputs"]:
        raise ValueError("Different original source manifest")
    manifest = read(bound(OLD / "inputs/inputs.json", cfg["inputs"]))
    roster = rapid_gpu.roster(OLD, manifest, "G14")
    if (
        len(roster) != 6600
        or hashlib.sha256("\n".join(r["id"] for r in roster).encode()).hexdigest()
        != INPUT
    ):
        raise ValueError("G14 event roster differs")
    origin = cfg["originals"]["G14"]
    prefix_record = read(bound(area / "W-prefix.json", PREFIX))
    protocol = read(bound(area / "W/protocol.json", origin["protocol"]))
    bound(OLD / "jobs/G14/W/protocol.json", origin["protocol"])
    if (
        [protocol["model"], protocol["modelPin"]] != list(W)
        or protocol["inputPin"] != INPUT
        or protocol["width"] != 1
        or protocol["think"] is not False
        or protocol["options"]
        != {
            "num_ctx": 4096,
            "num_predict": 256,
            "num_thread": 2,
            "seed": 23,
            "temperature": 0,
        }
        or any(
            protocol[k] != v for k, v in rapid_gpu.marks.protocol("features").items()
        )
        or prefix_record["original"] != origin
        or prefix_record["job"] != "G14"
        or prefix_record["protocolPin"] != origin["protocol"]
    ):
        raise ValueError("G14 model, prompt, decoding or verified prefix changed")
    prefix = day_resume.scan(OLD / "jobs/G14/W", roster, "features")
    if any(prefix_record[k] != v for k, v in prefix.items()):
        raise ValueError("Original saved replies or their interpretation changed")
    suffix = day_resume.scan(area / "W", roster, "features", prefix["nextOrdinal"])
    census = joined_counts(
        prefix, suffix, read(area / "W-joined.json"), record["result"]["W"]
    )
    hashes = record["artifacts"]
    names = {f.relative_to(area).as_posix() for f in area.rglob("*") if f.is_file()}
    if names != set(hashes) | {"released.json", "complete.json", "receipt.json"}:
        raise ValueError("Different continuation inventory")
    for name, expected in hashes.items():
        path = area / name
        if path.is_symlink() or not path.resolve().is_relative_to(area.resolve()):
            raise ValueError("Unexpected continuation artifact path")
        actual = suffix["files"][path.name] if name.startswith("W/from-") else pin(path)
        if actual != expected:
            raise ValueError("G14r artifact differs")
    return {
        **census,
        "suffixValid": suffix["valid"],
        "invalid": 6600 - census["valid"],
        "inputPin": INPUT,
        "registrationPin": REG,
        "sourceReceiptPin": pin(area / "receipt.json"),
        "originalPrefixPin": PREFIX,
        "verifiedArtifacts": len(hashes),
        "protocolPin": origin["protocol"],
        "modelPin": protocol["modelPin"],
        "limit": "Valid means the answer supplied all eight appraisal ratings in the required format. Reader agreement and agreement with writers require separate comparisons.",
    }


if __name__ == "__main__":
    from datetime import datetime
    from zoneinfo import ZoneInfo

    r = coverage()
    day = (
        datetime.fromisoformat(read(DAY / "jobs/G14r/released.json")["at"])
        .astimezone(ZoneInfo("America/Los_Angeles"))
        .date()
        .isoformat()
    )
    path = PUBLIC / "readers-g14r-event-coverage-2026-11.json"
    put(path, {**r, "date": day})
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": "E-G14R-COVERAGE-" + day.replace("-", ""),
            "date": day,
            "claims": ["P2"],
            "family": "Round 38 source coverage",
            "question": "How many recalled events received all eight appraisal readings from W?",
            "data": path.as_posix(),
            "estimate": {
                k: r[k]
                for k in (
                    "sourceReceiptPin",
                    "prefixRows",
                    "prefixValid",
                    "suffixRows",
                    "suffixValid",
                    "rows",
                    "valid",
                    "invalid",
                )
            },
            "interval": "Census of the registered event roster.",
            "bar": "Verify the original prefix, missing suffix, complete ordered roster and exact native release.",
            "verdict": "Coverage complete.",
            "limit": r["limit"],
        },
    )
    print(path, r["sourceReceiptPin"])
