"""Workstation-only structural checks for the approved TP273 projections. No outcome columns."""

import os
import re
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

from r46_archive import SLOTS, checked, indexed

AUDIO_FIELDS = (
    "member",
    "speaker_token",
    "format",
    "channels",
    "rate_hz",
    "bits",
    "frames",
    "bytes",
    "sha256",
)


def projected(path):
    # Project before conversion, including neither rating fields nor condition codes.
    import pyarrow as pa
    from pyarrow import csv

    types = {
        k: (
            pa.int64()
            if k in {"channels", "rate_hz", "bits", "frames", "bytes"}
            else pa.string()
        )
        for k in AUDIO_FIELDS
    }
    return csv.read_csv(
        path,
        read_options=csv.ReadOptions(use_threads=False),
        convert_options=csv.ConvertOptions(
            include_columns=list(AUDIO_FIELDS), column_types=types
        ),
    ).to_pylist()


def audit_directory(rows, z, *, channels=(1,)):
    members = {i.filename: i for i in z.infolist() if not i.is_dir()}
    if len(members) != sum(not i.is_dir() for i in z.infolist()) or len(rows) != len(
        members
    ):
        raise ValueError("Duplicate or missing waveform entries")
    keys = set()
    rates = Counter()
    speakers = set()
    for row in rows:
        name = row["member"]
        path = PurePosixPath(name)
        if (
            path.is_absolute()
            or ".." in path.parts
            or "\\" in name
            or ":" in name
            or path.suffix.lower() != ".wav"
            or name != path.as_posix()
            or name in keys
            or name not in members
        ):
            raise ValueError("Unexpected member path or duplicate")
        entry = members[name]
        if (
            row["format"] != "PCM"
            or row["bits"] != 16
            or row["channels"] not in channels
            or row["rate_hz"] not in (44100, 48000)
            or row["frames"] <= 0
            or entry.flag_bits & 1
            or entry.file_size != row["bytes"]
            or entry.file_size < 44 + row["frames"] * row["channels"] * 2
            or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
            or not row["speaker_token"]
        ):
            raise ValueError("Unregistered audio layout")
        keys.add(name)
        rates[str(row["rate_hz"])] += 1
        speakers.add(row["speaker_token"])
    return {"records": len(keys), "speakers": len(speakers), "rates_hz": dict(rates)}


def inventory(data, proof):
    """Call after the receipt and byte checks. Leave ZIP payloads closed until counted admission."""
    if (
        os.name != "nt"
        or proof["slot"] not in {"C3", "C3b"}
        or proof["stagedPin"] is not None
    ):
        raise ValueError("Local workstation release required")
    base = Path(data).resolve(strict=True)
    folder = base / "open" / SLOTS[proof["slot"]]
    assert folder.resolve(strict=True) == folder and folder.name == proof["slug"]
    rc, h = indexed(folder / "READY.json")
    assert h == proof["sourcePin"] and rc["scientific_admission"] is False
    docs = rc["documents"]
    sc = indexed(checked(base, docs["SCHEMA.json"], scope=folder))[0]["schema"]
    manifest, h = indexed(checked(base, docs["MANIFEST.json"], scope=folder))
    assert h == proof["manifestPin"]
    items = {Path(r["path"]).name: r for r in manifest["files"]}
    assert len(manifest["files"]) == 2 and set(items) == {
        "waveforms.zip",
        "wav_manifest.csv",
    }
    rows = projected(checked(base, items["wav_manifest.csv"], scope=folder / "raw"))
    file = folder / "raw" / "waveforms.zip"
    assert file.resolve(strict=True) == file
    assert items[file.name]["path"] == file.relative_to(base).as_posix()
    assert file.stat().st_size == items[file.name]["bytes"]
    with zipfile.ZipFile(file) as z:
        got = audit_directory(
            rows, z, channels=(1, 2) if proof["slot"] == "C3b" else (1,)
        )
    assert all(sc[k] == v for k, v in got.items())
    return dict(
        got,
        sourcePin=proof["sourcePin"],
        archivePin=items[file.name]["sha256"],
        schemaRepeatCount=sc["repeated_pcm_copies"],
        channelLayout=dict(Counter(row["channels"] for row in rows)),
        payloadsDecoded=False,
    )
