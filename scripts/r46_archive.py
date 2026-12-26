"""Validate the scoped Round 46 archive on its assigned hosts, without model or outcome access."""

import hashlib
import json
from pathlib import Path, PurePosixPath

SLOTS = {
    "A2": "emogator-wav-projection",
    "B1": "anthropic-sycophancy-evals",
    "B2": "sycon-bench-multiturn",
    "B3": "lost-in-conversation-laban",
    "B4": "questbench-active-inquiry",
    "B5": "werewolf-among-us-multiparty",
    "B6": "nvidia-helpsteer2-3",
    "C3": "vivae-intensity-vocal-bursts-wav",
    "C3b": "subesco-emotional-speech-wav",
    "C4": "stac-catan-multiparty",
}
SPARK = {"B1", "B3", "B4", "B6"}
STAGE = Path("/home/agent/.local/share/sounding-line-archive/20261226-r48")
REQUEST = "DC-20261226-R48"


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checked(base, row, *, scope=None):
    key = row["path"]
    rel = PurePosixPath(key)
    if (
        rel.is_absolute()
        or not rel.parts
        or ".." in rel.parts
        or ":" in key
        or "\\" in key
        or str(rel) != key
    ):
        raise ValueError("Unsafe release path")
    p = (base / rel).resolve(strict=True)
    if not p.is_relative_to(scope or base) or not p.is_file():
        raise ValueError("File escaped the release")
    if p.stat().st_size != row["bytes"] or sha(p) != row["sha256"]:
        raise ValueError("Byte count or checksum changed")
    return p


def indexed(path):
    b = path.read_bytes()
    return json.loads(b), hashlib.sha256(b).hexdigest()


def control(base):
    src = base / "_handoffs" / "repo-requests" / REQUEST
    a, ap = indexed(src / "READY.json")
    inp, ip = indexed(src / "SPARK_ENGINE_INPUTS.json")
    back, bp = indexed(src / "ENGINE_READBACK.json")
    assert a["commission"] == REQUEST and a["scientific_admission"] is False
    assert ip == back["source_manifest_sha256"] and back["verified"] is True
    records = {v["slug"]: v for v in a["entries"] if v["slot"] in SLOTS}
    assert len(records) == sum(r["slot"] in SLOTS for r in a["entries"])
    stage = {v["slug"]: v for v in inp["inputs"]}
    assert len(stage) == len(inp["inputs"])
    return (
        records,
        a["ready"],
        stage,
        back["pins"],
        {"ready": ap, "inputs": ip, "readback": bp, "asOf": a["updated_utc"]},
    )


def check_stage(x, stage, back, files):
    slug = x["slug"]
    assert (
        x["slot"] in SPARK
        and stage["verified"]
        and stage["path"] == (STAGE / slug).as_posix()
    )
    assert (
        stage["reader_uid"] == 1001
        and stage["file_mode"] == "0400"
        and stage["root_mode"] == "0500"
    )
    evidence = [r for r in back["locations"] if r["slug"] == slug]
    assert len(evidence) == 1
    for k in (
        "file_mode",
        "root_mode",
        "path",
        "reader_uid",
        "marker_sha256",
        "verified",
    ):
        assert evidence[0][k] == stage[k], k
    m = stage["manifest"]
    assert m["nas_ready_sha256"] == x["receipt"]["sha256"] and m["slug"] == slug
    assert m["files"] == evidence[0]["files"]
    expected = {p["path"]: (p["bytes"], p["sha256"]) for p in m["files"]}
    assert len(expected) == len(m["files"])
    for row in files:
        part = PurePosixPath(row["path"]).relative_to(x["path"]).as_posix()
        assert expected[part] == (row["bytes"], row["sha256"])
    return stage["marker_sha256"]


def check_one(data, x, ready, stage, back):
    slug = x["slug"]
    slot = x["slot"]
    assert SLOTS[slot] == slug and x["path"] == "open/" + slug and x["ready"] is True
    expected = "promoted, workstation only" if slot == "B5" else "promoted"
    assert x["state"] == expected and x["scientific_admission"] is False
    assert x == ready[slug] and x["transfer_class"] != "S" and x["r48_class"] != "S"
    base = data.resolve(strict=True)
    package = base / x["path"]
    if package.resolve(strict=True) != package:
        raise ValueError("Redirected archive directory")
    docs = {}

    def resolve(row):
        assert PurePosixPath(row["path"]).is_relative_to(x["path"])
        return checked(base, row, scope=package)

    for role in ("receipt", "source", "schema", "clocks", "manifest"):
        docs[role] = json.loads(resolve(x[role]).read_bytes())
    r = docs["receipt"]
    assert r["slug"] == slug and r["scientific_admission"] is False
    for role in ("source", "schema", "clocks", "manifest"):
        assert x[role] == r["documents"][Path(x[role]["path"]).name]
    for name, row in r["documents"].items():
        if name not in (
            "SOURCE.json",
            "SCHEMA.json",
            "CLOCK_CHECKS.json",
            "MANIFEST.json",
        ):
            resolve(row)
    m = docs["manifest"]
    files = m["files"]
    assert (
        len(files) == m["file_count"] == x["files"] == len({f["path"] for f in files})
    )
    assert sum(f["bytes"] for f in files) == x["bytes"] == m["bytes"]
    paths = []
    for row in files:
        resolve(row)
        paths.append((row["path"], row["bytes"], row["sha256"]))
    marker = None
    if slot in SPARK and slug in stage:
        marker = check_stage(x, stage[slug], back[slug], files)
    elif slot not in SPARK:
        assert slug not in stage
    return {
        "slot": slot,
        "slug": slug,
        "sourcePin": x["receipt"]["sha256"],
        "manifestPin": x["manifest"]["sha256"],
        "files": len(paths),
        "bytes": m["bytes"],
        "stagedPin": marker,
        "terms": x["licence"],
        "scientificAdmission": False,
    }


def staged(slot, receipt):
    assert slot in SPARK and slot == receipt["slot"] and receipt["slug"] == SLOTS[slot]
    root = STAGE / SLOTS[slot]
    assert root.resolve(strict=True) == root
    marker = root / "STAGED.json"
    assert marker.resolve(strict=True) == marker
    m, h = indexed(marker)
    assert h == receipt["stagedPin"] and m["nas_ready_sha256"] == receipt["sourcePin"]
    assert m["slug"] == SLOTS[slot]
    files = {r["path"]: checked(root, r) for r in m["files"]}
    assert len(files) == len(m["files"]) >= receipt["files"]
    return files


def projection(data, receipt):
    """Check representation and key identity only. Never fit or score a voice."""
    import csv

    import numpy as np

    assert receipt["slot"] == "A2" and receipt["slug"] == SLOTS["A2"]
    base = data.resolve(strict=True)
    folder = base / "open" / SLOTS["A2"]
    sub = folder / "v2"
    assert sub.resolve(strict=True) == sub
    ready, pin = indexed(sub / "READY.json")
    assert pin == receipt["sourcePin"] and ready["scientific_admission"] is False
    docs = ready["documents"]
    manifest = checked(base, docs["MANIFEST.json"], scope=sub)
    m, h = indexed(manifest)
    assert h == receipt["manifestPin"]
    fields = indexed(checked(base, docs["SCHEMA.json"], scope=sub))[0]["schema"][
        "fields"
    ]
    keys = ["speaker_token", "category_code", "repetition"]
    assert fields[:3] == keys and len(set(fields)) == len(fields) == 19

    def verified(name):
        (row,) = [
            r for r in m["files"] if r["path"] == f"open/{SLOTS['A2']}/raw/{name}"
        ]
        return checked(base, row, scope=folder / "raw")

    with verified("features.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        assert next(reader)[:3] == keys
        original = [tuple(row[:3]) for row in reader]
    assert len(original) == len(set(original)) == 32090
    with np.load(verified("features_v2_spectral16.npz"), allow_pickle=False) as z:
        assert set(z.files) == {"features", "feature_names", *keys}
        assert z["feature_names"].tolist() == fields[3:]
        matrix = z["features"]
        assert matrix.shape == (len(original), 16) and not np.isinf(matrix).any()
        new = list(zip(*(z[k].tolist() for k in keys), strict=True))
    assert len(new) == len(original) and set(original) == set(new)
    assert all(len(c) == 2 and c.isdigit() and s and r for s, c, r in new)
    with verified("features_v2_spectral16.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        reader = csv.reader(f)
        assert next(reader) == fields
        values = np.empty_like(matrix)
        for i, (key, row) in enumerate(zip(new, reader, strict=True)):
            assert tuple(row[:3]) == key and len(row) == len(fields)
            values[i] = [float(x) if x else np.nan for x in row[3:]]
    assert np.allclose(values, matrix, rtol=1e-8, atol=1e-9, equal_nan=True)
    missing = {
        name: int(n)
        for name, n in zip(fields[3:], np.isnan(matrix).sum(0), strict=True)
        if n
    }
    assert all(name.startswith("f0_") for name in missing)
    return {
        "sourcePin": pin,
        "rows": len(new),
        "speakers": len({s for s, _, _ in new}),
        "categories": len({c for _, c, _ in new}),
        "sameOrder": original == new,
        "fields": matrix.shape[1],
        "missing": missing,
    }
