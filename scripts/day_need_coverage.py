"""Verify Q35 source-panel coverage against the finished reader's raw ordered responses."""

import hashlib
import json
import re
import tarfile
from pathlib import Path

from day_need import validate
from rapid_land import PUBLIC, put
from word_table_lane import pin, read

DAY = Path(".local/day-20261128")


def coverage():
    proof = read(DAY / "Q35-transfer.json")
    src = Path(proof["mirror"])
    source = pin(src / "receipt.json")
    if (
        source != proof["sourceReceiptPin"]
        or not proof["nativeExited"]
        or not proof["ownedFlockReleased"]
        or read(src / "complete.json") != {"sourceReceiptPin": source}
        or read(src / "released.json") != proof["release"]
    ):
        raise ValueError("Q35 verification or release differs")
    rec = read(src / "receipt.json")
    result = rec["result"]
    cfg = read(src / "B/protocol.json")
    if result != read(src / "B/complete.json") or result["protocolPin"] != pin(
        src / "B/protocol.json"
    ):
        raise ValueError("Q35 protocol or terminal summary differs")
    input_hash = hashlib.sha256()
    rows = 0
    valid = [0, 0]
    archive = DAY / proof["file"]
    if pin(archive) != proof["sha256"]:
        raise ValueError("Local response archive differs")
    with tarfile.open(archive, "r|gz") as stream:
        for m in stream:
            if not re.fullmatch(r"B/from-[0-9]{6}\.json", m.name):
                continue
            if m.name != f"B/from-{rows:06d}.json":
                raise ValueError("Missing or out-of-order batch")
            raw = stream.extractfile(m).read()
            if hashlib.sha256(raw).hexdigest() != rec["artifacts"][m.name]:
                raise ValueError("Wrong saved response bytes")
            for r in json.loads(raw):
                try:
                    parsed = validate(json.loads(r["response"]))
                except (TypeError, ValueError):
                    parsed = None
                if parsed != r["values"]:
                    raise ValueError("Raw answer differs from its recorded validity")
                input_hash.update((("\n" if rows else "") + r["id"]).encode())
                valid[int(rows >= 24850)] += int(parsed is not None)
                rows += 1
    if (
        rows != result["rows"]
        or rows != 31450
        or sum(valid) != result["valid"]
        or input_hash.hexdigest() != cfg["inputPin"]
        or cfg["inputPin"] != result["inputPin"]
    ):
        raise ValueError("Counts or ordered roster differ")
    return {
        "job": "Q35",
        "purpose": "Need-mark coverage before paired reader agreement",
        "sourceReceiptPin": source,
        "protocolPin": result["protocolPin"],
        "inputPin": result["inputPin"],
        "modelPin": cfg["modelPin"],
        "promptPin": cfg["promptPin"],
        "rows": rows,
        "valid": sum(valid),
        "invalid": rows - sum(valid),
        "panels": {
            n: {"rows": k, "valid": v, "invalid": k - v}
            for n, k, v in zip(("ed", "envent"), (24850, 6600), valid, strict=True)
        },
        "activeSeconds": result["seconds"],
        "first100Seconds": read(src / "B/first100.json")["elapsedSeconds"],
        "verifiedFiles": proof["files"],
        "limit": "Coverage measures response format. TP88 requires paired agreement.",
    }


if __name__ == "__main__":
    values = coverage()
    p = PUBLIC / "readers-q35-need-coverage-2026-11.json"
    put(p, values)
    print(json.dumps(values))
