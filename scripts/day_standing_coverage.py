"""Verify G12r's completed append-only standing panel before releasing aggregate coverage."""

import hashlib
import json
import sys
from pathlib import Path

import day_resume
import rapid_gpu
from day_gpu import verified
from rapid_land import PUBLIC, put
from word_table_lane import pin, read

DAY = Path(".local/day-20261128")
OLD = Path(".local/rapid-20261127")
REG = "bd9828d492e11ec716006001f234d936784b06d26b80f44a264d359bcb27ca2c"
PREFIX = "3d8aaa461d3ac1c333d2aa099d4aecad16c0a15b5843300087ef0ed3108427be"


def coverage():
    sys.path.insert(0, str(Path.cwd().parent / "SoundingLine/sounding-line"))
    from runners.stage9.process_identity import native_identity

    area = DAY / "jobs/G12r"
    verified(area, REG)
    owner = read(area / "owner.json")
    rec = read(area / "receipt.json")
    release = read(area / "released.json")
    if (
        owner != rec["owner"]
        or (owner["job"], owner["pid"], owner["createdTicks"])
        != ("G12r", 405036, 134403534749550276)
        or rec["status"] != "complete"
        or pin(DAY / "workstation.json") != REG
    ):
        raise ValueError("Wrong G12r owner, registration or terminal record")
    proc = native_identity(owner["pid"])
    if proc and proc["created_ticks"] == owner["createdTicks"]:
        raise ValueError("Original worker is still alive")
    cfg = read(DAY / "workstation.json")
    day_resume.original(OLD, "G12", cfg)
    prefix = area / "W-prefix.json"
    if pin(prefix) != PREFIX or cfg["inputs"] != pin(OLD / "inputs/inputs.json"):
        raise ValueError("Input roster or verified prefix differs")
    origin = read(prefix)
    protocol = area / "W/protocol.json"
    p = read(protocol)
    if pin(protocol) != cfg["originals"]["G12"]["protocol"] or origin[
        "protocolPin"
    ] != pin(protocol):
        raise ValueError("Original protocol and continuation differ")
    items = rapid_gpu.roster(OLD, read(OLD / "inputs/inputs.json"), "G12")
    if (
        hashlib.sha256("\n".join(row["id"] for row in items).encode()).hexdigest()
        != p["inputPin"]
    ):
        raise ValueError("Ordered full roster differs")
    first = origin["nextOrdinal"]
    if (
        origin["firstOrdinal"] != 0
        or first != len(origin["files"])
        or first != 27214
        or len(items) != 43021
    ):
        raise ValueError("Unexpected original and resumed row boundaries")
    suffix = day_resume.scan(area / "W", items, "standing", first)
    joined = read(area / "W-joined.json")
    if (
        suffix["nextOrdinal"] != len(items)
        or joined != rec["result"]["W"]
        or joined
        != {
            "job": "G12r",
            "prefixRows": first,
            "suffixRows": len(suffix["files"]),
            "rows": len(items),
            "valid": origin["valid"] + suffix["valid"],
            "prefixValid": origin["valid"],
        }
    ):
        raise ValueError("Joined ordinals or response counts disagree")
    names = {
        path.relative_to(area).as_posix() for path in area.rglob("*") if path.is_file()
    }
    hashes = rec["artifacts"]
    if names != set(hashes) | {"complete.json", "receipt.json", "released.json"}:
        raise ValueError("Different G12r artifact inventory")
    for name, expected in hashes.items():
        path = area / name
        if path.is_symlink() or not path.resolve().is_relative_to(area.resolve()):
            raise ValueError("Unexpected artifact path")
        actual = suffix["files"][path.name] if name.startswith("W/from-") else pin(path)
        if actual != expected:
            raise ValueError("G12r artifact changed")
    panels = {}
    for group, total in (("ed", 24850), ("envent", 6600), ("go", 11571)):
        counts = {
            k: sum(
                part["sources"].get(group, {}).get(k, 0) for part in (origin, suffix)
            )
            for k in ("rows", "valid")
        }
        if counts["rows"] != total:
            raise ValueError("Unexpected corpus totals")
        panels[group] = {**counts, "invalid": total - counts["valid"]}
    return {
        "job": "G12r",
        "sourceReceiptPin": pin(area / "receipt.json"),
        "originalPrefixPin": PREFIX,
        "protocolPin": pin(protocol),
        "modelPin": p["modelPin"],
        "inputPin": p["inputPin"],
        "prefixRows": first,
        "suffixRows": joined["suffixRows"],
        "rows": joined["rows"],
        "valid": joined["valid"],
        "invalid": joined["rows"] - joined["valid"],
        "panels": panels,
        "verifiedArtifacts": len(hashes),
        "originalWorkerExited": True,
        "sharedLeaseReleased": release["sharedLeaseReacquired"],
        "limit": "Coverage counts valid standing answers. The registered DU prefix and its agreement and prediction studies retain their own denominators.",
    }


if __name__ == "__main__":
    value = coverage()
    path = PUBLIC / "readers-g12r-standing-coverage-2026-11.json"
    put(path, value)
    print(json.dumps(value))
