"""Verify the complete W need roster once and retain a private ordinal-aligned table."""

import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from day_gpu import verified
from day_need import CHANGE, NEEDS, validate
from day_standing_coverage import DAY, REG
from rapid_head_check import bound
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import W, pin, read

Q35 = "661ca33cdecd3b52b5d2dc428a8c0f5f4915b5ed48a966d8aa6253c150b5774e"
INPUT = "f9e2393a2b11e2a673bb4e1edec0ccfb867bc4334beca6e054be99a44b53543c"
OWNER = (495496, 134403752831302874)


def answers(folder, hashes, expected, total):
    roster = hashlib.sha256()
    values = np.full((total, 2), -1, np.int8)
    for i in range(total):
        name = f"W/from-{i:06d}.json"
        path = folder / name
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != hashes[name]:
            raise ValueError("A saved W response differs")
        [row] = json.loads(raw)
        roster.update((("\n" if i else "") + row["id"]).encode())
        try:
            parsed = validate(json.loads(row["response"]))
        except (TypeError, ValueError):
            parsed = None
        if parsed != row["values"]:
            raise ValueError("Saved W interpretation differs from its response")
        if parsed is not None:
            values[i] = (
                list(NEEDS).index(parsed["need"]),
                list(CHANGE).index(parsed["change"]),
            )
    if roster.hexdigest() != expected:
        raise ValueError("W responses differ from the registered report order")
    return values


def coverage():
    sys.path.insert(0, str(Path.cwd().parent / "SoundingLine/sounding-line"))
    from runners.stage9.process_identity import native_identity

    area = DAY / "jobs/G16"
    cfg = read(bound(DAY / "workstation.json", REG))
    verified(area, REG)
    owner = read(area / "owner.json")
    rec = read(area / "receipt.json")
    if (
        (owner["pid"], owner["createdTicks"]) != OWNER
        or owner["job"] != "G16"
        or owner != rec["owner"]
        or rec["status"] != "complete"
        or owner["commit"] != cfg["commit"]
    ):
        raise ValueError("Different G16 terminal owner")
    native = native_identity(owner["pid"])
    if native and native["created_ticks"] == owner["createdTicks"]:
        raise ValueError("The original G16 process is still live")
    hashes = rec["artifacts"]
    names = {f.relative_to(area).as_posix() for f in area.rglob("*") if f.is_file()}
    rows = {f"W/from-{i:06d}.json" for i in range(31450)}
    if (
        names != set(hashes) | {"complete.json", "receipt.json", "released.json"}
        or {k for k in hashes if k.startswith("W/from-")} != rows
    ):
        raise ValueError("The G16 artifact inventory or row census differs")
    for name in hashes:
        file = area / name
        if file.is_symlink() or not file.resolve().is_relative_to(area.resolve()):
            raise ValueError("Unexpected G16 artifact path")
        if name not in rows:
            bound(file, hashes[name])
    p = read(area / "W/protocol.json")
    q35 = read(PUBLIC / "readers-q35-need-coverage-2026-11.json")
    if (
        q35["sourceReceiptPin"] != Q35
        or q35["inputPin"] != INPUT
        or p["inputPin"] != INPUT
        or [p["model"], p["modelPin"]] != list(W)
        or p["width"] != 1
        or p["think"] is not False
        or p["options"]
        != {
            "temperature": 0,
            "seed": 23,
            "num_ctx": 4096,
            "num_predict": 256,
            "num_thread": 2,
        }
        or any(p[k] != v for k, v in cfg["prompts"]["need"].items())
        or p["promptPin"] != q35["promptPin"]
    ):
        raise ValueError("Registered W protocol, prompt, or shared Q35 roster differs")
    values = answers(area, hashes, INPUT, len(rows))
    ok = values[:, 0] >= 0
    joined = read(area / "W-joined.json")
    if joined != rec["result"]["W"] or joined != {
        "job": "G16",
        "rows": 31450,
        "valid": int(ok.sum()),
        "prefixRows": 0,
        "prefixValid": 0,
        "suffixRows": 31450,
    }:
        raise ValueError("Joined W counts or terminal result differ")
    location = DAY / "G16-verification"
    location.mkdir(exist_ok=True)
    path = location / "marks.npy"
    contents = io.BytesIO()
    np.save(contents, values, allow_pickle=False)
    data = contents.getvalue()
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError("Earlier retained W marks differ")
    else:
        with path.open("xb") as f:
            f.write(data)
    source = pin(area / "receipt.json")
    put(
        location / "binding.json",
        {
            "sourceReceiptPin": source,
            "orderedInputPin": INPUT,
            "arrayPin": pin(path),
            "needOrder": list(NEEDS),
            "changeOrder": list(CHANGE),
        },
    )
    panels = {}
    for group, valid in (("ed", ok[:24850]), ("envent", ok[24850:])):
        panels[group] = {
            "rows": len(valid),
            "valid": int(valid.sum()),
            "invalid": int((~valid).sum()),
        }
    return {
        "job": "G16",
        "sourceReceiptPin": source,
        "registrationPin": REG,
        "modelPin": p["modelPin"],
        "inputPin": INPUT,
        "protocolPin": hashes["W/protocol.json"],
        "sharedPromptPin": p["promptPin"],
        "verifiedArtifacts": len(hashes),
        "rows": len(values),
        "valid": int(ok.sum()),
        "invalid": int((~ok).sum()),
        "panels": panels,
        "limit": "Valid denotes answer format. Agreement with other readers requires the paired analysis.",
    }


def record_coverage():
    path = PUBLIC / "readers-g16-need-coverage-2026-11.json"
    r = read(path)
    binding = read(DAY / "G16-verification/binding.json")
    if (
        r["sourceReceiptPin"] != binding["sourceReceiptPin"]
        or r["sourceReceiptPin"] != pin(DAY / "jobs/G16/receipt.json")
        or r["inputPin"] != binding["orderedInputPin"]
        or r["inputPin"] != INPUT
        or r["registrationPin"] != REG
    ):
        raise ValueError("G16 coverage and its verified source differ")
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": "E-G16-COVERAGE-20261128",
            "date": "2026-11-28",
            "family": "Round 38 source coverage",
            "claims": ["P2"],
            "question": "How many registered reports received a valid need and change answer from W?",
            "data": path.as_posix(),
            "estimate": {
                k: r[k]
                for k in (
                    "sourceReceiptPin",
                    "rows",
                    "valid",
                    "invalid",
                    "panels",
                    "verifiedArtifacts",
                )
            },
            "interval": "Census of the registered chat and recalled-event roster.",
            "bar": "Verify the terminal release, saved responses and their exact order against Q35.",
            "verdict": "Coverage complete.",
            "limit": r["limit"],
        },
    )


if __name__ == "__main__":
    report = coverage()
    put(PUBLIC / "readers-g16-need-coverage-2026-11.json", report)
    record_coverage()
    print(json.dumps(report))
