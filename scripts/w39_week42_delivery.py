"""Prepare the specific Round 42 answer-code returns on their producing hosts."""

import hashlib
import json
import os
import re
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError("An existing private delivery differs: " + path.name)
        return
    with path.open("xb") as f:
        f.write(data)


def document(data):
    return (json.dumps(data, sort_keys=True) + "\n").encode()


def appraisal_slice(week, job, start, stop, check):
    """Freeze just the answer codes of durable, sequential source rows."""
    from w39_leg40_gpu import hash_ids

    allowed = {"Q79", "Q80", "Q81", "Q82", "Q83", "Q85", "G60"}
    allowed.update("G" + str(i) for i in range(49, 59))
    if job not in allowed or not 0 <= start < stop:
        raise ValueError("Outside the registered T1 range")
    native = week / "jobs" / job
    carry = job == "Q85" and (native / "hs").is_dir()
    if carry:
        native = native / "hs"
    arm = "B-features" if job.startswith("Q") else "W-features"
    folder = native / arm
    fields = list(lane.core.FEATURES)
    protocol = lane.read(folder / "protocol.json")
    if protocol["schema"]["required"] != fields or len(fields) != 8:
        raise ValueError("Appraisal field order differs")
    protocol_pin = lane.pin(folder / "protocol.json")
    if carry:
        from w39_week42_rosters import q85_prefix

        archived = q85_prefix(week, folder, protocol)
    complete = folder / "done.json"
    checkpoint = lane.read(complete if complete.exists() else folder / "progress.json")
    if checkpoint["rows"] < stop:
        raise ValueError("Requested prefix exceeds the recorded checkpoint")
    if complete.exists():
        require_pin(folder / "rows.jsonl", checkpoint["rowsPin"])
    roster = lane.read(native / "input-binding.json")
    if protocol["inputPin"] != roster["orderPin"]:
        raise ValueError("Appraisal protocol and source roster differ")
    prefix = hashlib.sha256()
    ids, encoded = [], bytearray()
    with (folder / "rows.jsonl").open("rb") as stream:
        for i in range(stop):
            if i % 4096 == 0:
                check()
            line = stream.readline()
            if not line.endswith(b"\n"):
                raise ValueError("Incomplete durable answer")
            prefix.update(line)
            row = json.loads(line)
            expected = archived["protocolPin"] if carry and i < archived["rows"] else protocol_pin
            if row["index"] != i or row["binding"] != expected:
                raise ValueError("Appraisal prefix is out of order or mixed")
            if i < start:
                continue
            key, values = row["id"], row["values"]
            if not re.fullmatch("[a-f0-9]{64}", key):
                raise ValueError("Unexpected opaque text key")
            if values is not None and (
                not isinstance(values, list)
                or len(values) != 8
                or any(type(x) is not int or not 1 <= x <= 5 for x in values)
            ):
                raise ValueError("Invalid appraisal response")
            ids.append(key)
            encoded.extend(
                document(
                    {"id": key, **dict(zip(fields, values or [None] * 8, strict=True))}
                )
            )
    if len(set(ids)) != len(ids):
        raise ValueError("Repeated appraisal key")
    dest = week / "week42/inputs/appraisals" / job / f"{start}-{stop}"
    codes = dest / "codes.jsonl"
    manifest = dest / "manifest.json"
    put(codes, bytes(encoded))
    meta = {
        "job": job,
        "start": start,
        "stop": stop,
        "fields": fields,
        "orderPin": hash_ids(ids),
        "sourceOrderPin": roster["orderPin"],
        "sourcePrefixPin": prefix.hexdigest(),
        "protocolPin": protocol_pin,
        "codesPin": lane.pin(codes),
    }
    if carry:
        meta["carry"] = archived
    put(manifest, document(meta))
    return {p.relative_to(week).as_posix(): lane.pin(p) for p in (codes, manifest)}


def codes(week, job, check):
    if job == "people-agree-coso":
        import gzip

        from w39_leg40_gpu import hash_ids
        from w39_rosters import staged
        from w39_source import COSO
        from w39_week42_rosters import sample

        root = week / "week42/rosters"
        marker = lane.read(root / "agree-coso.json")
        path = root / "agree-coso.jsonl.gz"
        require_pin(path, marker["sha256"])
        with gzip.open(path, "rt", encoding="utf8") as stream:
            ids = [r["id"] for r in map(json.loads, stream)]
        candidates = [r for r in staged(week, COSO) if r["kind"] != "cookie"]
        members = sample(candidates, "coso")
        rows = [{"id": r["id"], "writer": r["writer"]} for r in members]
        if (
            [r["id"] for r in rows] != ids
            or len(set(ids)) != len(ids)
            or hash_ids(ids) != marker["orderPin"]
            or len({r["writer"] for r in rows}) != 300
            or any(
                not re.fullmatch("[0-9a-f]{64}", v) for r in rows for v in r.values()
            )
        ):
            raise ValueError("CoSoWELL writer roster differs from Q79")
        encoded = b"".join(document(row) for row in rows)
        dest = week / "week42/inputs/rosters" / job
        meta = {
            "scope": "T3",
            "rows": len(ids),
            "orderPin": marker["orderPin"],
            "sha256": hashlib.sha256(encoded).hexdigest(),
        }
        files = {dest / "roster.jsonl": encoded, dest / "manifest.json": document(meta)}
    elif job in ("people-support", "people-waves"):
        from w39_leg40_gpu import hash_ids
        from w39_rosters import staged
        from w39_source import SUPPORT, WAVES

        kind = SUPPORT if job == "people-support" else WAVES
        sources = staged(week, kind)
        rows = [
            {"id": r["id"], "writer": r["writer"]}
            for r in sources
            if kind == SUPPORT or r["kind"] == "event"
        ]
        if any(not re.fullmatch("[a-f0-9]{64}", v) for r in rows for v in r.values()):
            raise ValueError("T3 historical roster contains a non-opaque key")
        if (len(rows), len({r["writer"] for r in rows})) != (
            (1104, 1104) if kind == SUPPORT else (606, 511)
        ):
            raise ValueError("T3 historical roster has changed")
        data = b"".join(document(r) for r in rows)
        base = week / "week42/inputs/rosters" / job
        meta = {
            "scope": "T3",
            "rows": len(rows),
            "orderPin": hash_ids(r["id"] for r in rows),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        files = {base / "roster.jsonl": data, base / "manifest.json": document(meta)}
    elif job in ("Q41-support", "Q41-waves"):
        from w39_leg40_gpu import hash_ids
        from w39_source import SUPPORT, WAVES

        fields = list(lane.core.FEATURES)
        slug = SUPPORT if job == "Q41-support" else WAVES
        count = 1104 if job == "Q41-support" else 606
        folder = week / "jobs/Q41" / slug
        done = lane.read(folder / "done.json")
        require_pin(folder / "rows.jsonl", done["rowsPin"])
        ids, encoded = [], bytearray()
        with (folder / "rows.jsonl").open(encoding="utf8") as f:
            for r in map(json.loads, f):
                if len(ids) % 512 == 0:
                    check()
                key = r["id"]
                values = r["values"]["B-features"]
                if not re.fullmatch("[a-f0-9]{64}", key) or (
                    values is not None
                    and (
                        len(values) != 8
                        or any(type(x) is not int or not 1 <= x <= 5 for x in values)
                    )
                ):
                    raise ValueError("Unexpected historical appraisal codes")
                ids.append(key)
                encoded.extend(
                    document(
                        {
                            "id": key,
                            **dict(zip(fields, values or [None] * 8, strict=True)),
                        }
                    )
                )
        if len(set(ids)) != len(ids) or len(ids) != count or done["rows"] != count:
            raise ValueError("Historical rating roster differs")
        base = week / "week42/inputs/appraisals" / job
        meta = {
            "job": job,
            "fields": fields,
            "rows": count,
            "orderPin": hash_ids(ids),
            "sourceReceiptPin": lane.pin(folder / "done.json"),
            "codesPin": hashlib.sha256(encoded).hexdigest(),
        }
        files = {
            base / "codes.jsonl": bytes(encoded),
            base / "manifest.json": document(meta),
        }
    elif job in ("G45", "Q75"):
        from w39_week41_paired_needs import SOURCE_RECEIPTS, decode, ordered_codes

        dest = week / "week41/inputs/paired-need-codes" / job
        blob, meta = ordered_codes(week, job, check)
        if meta["sourceReceiptPin"] != SOURCE_RECEIPTS[job]:
            raise ValueError("Original need receipt differs")
        decode(blob, meta)
        files = {dest / "codes.bin": blob, dest / "manifest.json": document(meta)}
    elif job == "Q45":
        from day_need import validate
        from w39_leg40_gpu import Q45_PIN
        from w39_week41_atlas import NEEDS
        from w39_week41_calendar import CAP, lines

        labels = [*NEEDS, "none"]
        original = week / "jobs/Q45"
        require_pin(original / "done.json", Q45_PIN)
        require_pin(
            original / "rows.jsonl", lane.read(original / "done.json")["rowsPin"]
        )
        roster = week / "copies/blog-order.jsonl.gz"
        require_pin(roster, CAP)
        ids = [k for group in lines(roster) for k in group]
        indices = {k: i for i, k in enumerate(ids)}
        if len(indices) != len(ids):
            raise ValueError("Duplicate original opening")
        buf = bytearray([255]) * len(ids)
        seen = set()
        with (original / "rows.jsonl").open(encoding="utf8") as f:
            for i, row in enumerate(map(json.loads, f)):
                if i % 4096 == 0:
                    check()
                key = row["id"]
                if key in indices:
                    if key in seen:
                        raise ValueError("Repeated Q45 response")
                    seen.add(key)
                    value = row["values"]["B-need"]
                    if value is not None:
                        if validate(value) is None:
                            raise ValueError("Invalid Q45 response")
                        buf[indices[key]] = labels.index(value["need"])
        if len(seen) != len(ids):
            raise ValueError("Incomplete Q45 coverage")
        file = week / "week41/inputs/q45-need-only.u8"
        meta = {
            "levels": labels,
            "order": CAP,
            "receipt": Q45_PIN,
            "missing": 255,
            "rows": len(buf),
            "codePin": hashlib.sha256(buf).hexdigest(),
        }
        files = {file: buf, file.with_suffix(".json"): document(meta)}
    elif job in ("Q78", "G48"):
        from w39_leg40_gpu import hash_ids
        from w39_week42_gpu import BATTLE

        native = week / "jobs" / job
        done = lane.read(native / "done.json")
        key = ("B" if job == "Q78" else "W") + "-r42_battle"
        arm = done["arms"][key]
        p = native / key
        require_pin(p / "rows.jsonl", arm["rowsPin"])
        require_pin(p / "protocol.json", arm["protocolPin"])
        require_pin(native / "input-binding.json", done["sourceBinding"])
        binding = lane.read(native / "input-binding.json")
        rows = []
        with (p / "rows.jsonl").open(encoding="utf8") as f:
            for i, r in enumerate(map(json.loads, f)):
                if (r["index"], r["binding"]) != (i, arm["protocolPin"]):
                    raise ValueError("Pilot response order or protocol changed")
                v = r["values"]
                if v is not None and (
                    set(v) != set(BATTLE)
                    or not all(x in ("yes", "no") for x in v.values())
                ):
                    raise ValueError("Invalid pilot response fields")
                rows.append(
                    {"id": r["id"], **(v if v is not None else dict.fromkeys(BATTLE))}
                )
        ids = [r["id"] for r in rows]
        if (
            len(set(ids)) != 600
            or len(ids) != 600
            or hash_ids(ids) != binding["orderPin"]
        ):
            raise ValueError("Pilot roster differs")
        if sum(r["warm"] is not None for r in rows) != arm["valid"]:
            raise ValueError("Pilot coverage differs")
        base = week / "week42/inputs/pilot" / job
        data = b"".join(document(r) for r in rows)
        meta = {
            "job": job,
            "rows": 600,
            "valid": arm["valid"],
            "sourceReceiptPin": lane.pin(native / "done.json"),
            "protocolPin": arm["protocolPin"],
            "input": binding,
            "fields": list(BATTLE),
            "codesPin": hashlib.sha256(data).hexdigest(),
        }
        files = {base / "codes.jsonl": data, base / "manifest.json": document(meta)}
    else:
        raise ValueError("Unknown approved answer panel")
    for path, data in files.items():
        put(path, data)
    return {path.relative_to(week).as_posix(): lane.pin(path) for path in files}


if __name__ == "__main__":
    import sys

    from w39_lock import check

    os.umask(0o077)
    w = Path(sys.argv[1])
    args = sys.argv[2].split(":")
    if len(args) == 3:
        result = appraisal_slice(
            w, args[0], int(args[1]), int(args[2]), lambda: check(w)
        )
    else:
        result = codes(w, sys.argv[2], lambda: check(w))
    print(json.dumps(result))
