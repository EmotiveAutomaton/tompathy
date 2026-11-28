"""Frozen Q33 and Q30 Spark jobs. Read the two authorised archives in place."""

import csv
import hashlib
import hmac
import itertools
import json
import math
import secrets
import time
import zipfile
from pathlib import Path

import rapid_gpu as gpu
import word_table_lane as lane

AREA = Path("/home/agent/.local/share/sounding-line-archive/20261128-q30-q33")
STORIES = "hcV3-stories-recalled.csv"
WIKI = "wiki-corpus.zip"
FILES = {
    STORIES: "ab60830c449332713f981ea3a33f61573d7e59c43232a8ba84afd3fcfd510493",
    WIKI: "9995d3b885338e9332496193a0b7b01453174c2d6008ec88634ad7cb884f8f41",
}


def verify_first_attempt(root, cfg):
    prior = root.parent / "archive"
    original = prior / "jobs/Q33"
    names = {
        "owner.json",
        "released.json",
        "failed.json",
        "heartbeat.json",
        "thermal.jsonl",
    }
    if {p.name for p in original.iterdir()} != names:
        raise ValueError("Original Q33 has additional saved work")
    proof = cfg["firstAttempt"]
    gpu.require_pin(prior / "spark.json", proof["registration"])
    for key in ("owner", "released", "failed"):
        gpu.require_pin(original / (key + ".json"), proof[key])
    owner = lane.read(original / "owner.json")
    release = lane.read(original / "released.json")
    failure = lane.read(original / "failed.json")
    if (
        release["owner"] != owner
        or failure["owner"] != owner
        or owner["registration"] != proof["registration"]
        or owner["job"] != "Q33"
        or release["exitCode"] != 1
        or not (
            release["nativeExited"]
            and release["childWaited"]
            and release["sharedLeaseReacquired"]
        )
        or failure["error"] != "No module named 'scipy'"
    ):
        raise ValueError("Unexpected initial Q33 failure or release")
    secret = prior / "Q33-private-salt"
    if secret.stat().st_size != 32:
        raise ValueError("Original Q33 opaque-key salt differs")


def opaque(secret, field, value):
    if value is None or str(value) == "":
        raise ValueError("Missing source identifier")
    return hmac.new(
        secret, (field + "\0" + str(value)).encode(), hashlib.sha256
    ).hexdigest()


def stories(path, secret, split):
    full, parts, writers, seen = [], [], set(), set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["memType"] != "recalled":
                raise ValueError("Archive contains an ineligible memory category")
            ident = opaque(secret, "story", row["AssignmentId"])
            author = opaque(secret, "writer", row["WorkerId"])
            text = row["story"]
            rating = float(row["openness"])
            sentences = split(text)
            if (
                ident in seen
                or not sentences
                or not math.isfinite(rating)
                or not -1 <= rating <= 1
            ):
                raise ValueError("Unexpected story membership or rating")
            seen.add(ident)
            writers.add(author)
            full.append(
                {
                    "id": ident,
                    "text": text,
                    "writer": author,
                    "openness": rating,
                    "n": len(sentences),
                }
            )
            parts.extend(
                {
                    "id": gpu.marks.digest(ident + ":" + str(j)),
                    "text": s,
                    "story": ident,
                    "position": j,
                }
                for j, s in enumerate(sentences)
            )
    return full, parts, len(writers)


def wiki_rows(path, secret):
    with zipfile.ZipFile(path) as archive:
        with archive.open("wiki-corpus/speakers.json") as stream:
            speakers = json.load(stream)
        profiles = {}
        for k, v in speakers.items():
            # The provider uses a negative value for unavailable counts. Preserve it.
            try:
                edits = int(v["edit-count"])
            except (ValueError, TypeError):
                edits = -1
            profiles[k] = (opaque(secret, "speaker", k), edits)
        del speakers
        with archive.open("wiki-corpus/utterances.jsonl") as stream:
            for line in stream:
                row = json.loads(line)
                speaker, edits = profiles[row["user"]]
                flag = row["meta"]["is-admin"]
                if type(flag) is not bool or not isinstance(row["text"], str):
                    raise ValueError("Unexpected message-level flag or text type")
                parent = row["reply-to"]
                yield {
                    "id": opaque(secret, "message", row["id"]),
                    "text": row["text"],
                    "reply": ""
                    if parent is None
                    else opaque(secret, "message", parent),
                    "conversation": opaque(secret, "conversation", row["root"]),
                    "speaker": speaker,
                    "admin": flag,
                    "edits": edits,
                    "blank": not row["text"].strip(),
                }


def frozen(out, rows, total, cfg, guard, job):
    import numpy as np
    import week_spark as week
    from scipy.special import expit

    reg = gpu.WEEK / "registration.json"
    gpu.require_pin(reg, cfg["weekRegistration"])
    files = lane.read(reg)["models"]
    needed = {
        k: h
        for k, h in files.items()
        if k.startswith(("base/", "need/")) or k in ("channels.npz", "tags.npz")
    }
    for name, h in needed.items():
        guard.check()
        gpu.require_pin(week.MODELS / name, h)
    q21 = gpu.WEEK / "jobs/Q21"
    gpu.require_pin(q21 / "receipt.json", cfg["q21ReceiptPin"])
    if lane.read(q21 / "receipt.json")["outputs"]["pride.npz"] != cfg["pridePin"]:
        raise ValueError("Q21 PRIDE binding differs")
    gpu.require_pin(q21 / "pride.npz", cfg["pridePin"])
    with np.load(q21 / "pride.npz", allow_pickle=False) as h:
        theta = h["theta"].reshape(-1)
    with np.load(week.MODELS / "tags.npz", allow_pickle=False) as h:
        w, bias = h["weights"], h["bias"]
    base = week.encoder("base", 128)
    first = {
        k.removeprefix("base/"): v for k, v in needed.items() if k.startswith("base/")
    }
    second = {
        k.removeprefix("need/"): v for k, v in needed.items() if k.startswith("need/")
    }
    if not first or not second:
        raise ValueError("An encoder lacks its pin manifest")
    need = base if first == second else week.encoder("need", 128)
    folder = out / "frozen"
    folder.mkdir()
    count = blanks = 0
    start = time.monotonic()
    ordered = hashlib.sha256()
    seen, speakers, convos, parents = set(), set(), set(), set()
    iterator = iter(rows)
    while batch := list(itertools.islice(iterator, 100)):
        guard.check()
        texts = [r["text"] for r in batch]
        x = base(texts)
        tx = x if need is base else need(texts)
        tags = expit(tx.astype(float) @ w.T + bias)
        ten = np.column_stack(
            (week.channels(x), expit(x.astype(float) @ theta[:-1] + theta[-1]))
        )
        if (
            x.shape != (len(batch), 384)
            or tags.shape != (len(batch), 19)
            or ten.shape != (len(batch), 10)
        ):
            raise ValueError("Incomplete frozen outputs")
        metadata = {k: np.array([r[k] for r in batch]) for k in batch[0] if k != "text"}
        for row in batch:
            if row["id"] in seen:
                raise ValueError("Duplicate inference identifier")
            seen.add(row["id"])
            ordered.update(bytes.fromhex(row["id"]))
            if job == "Q33":
                speakers.add(row["speaker"])
                convos.add(row["conversation"])
                if row["reply"]:
                    parents.add(row["reply"])
                blanks += int(row["blank"])
        week.persist(
            folder / f"from-{count:06d}.npz", **metadata, x=x, tags=tags, ten=ten
        )
        count += len(batch)
        elapsed = time.monotonic() - start
        progress = {
            "at": lane.now(),
            "job": job,
            "arm": "frozen",
            "rows": count,
            "total": total,
            "seconds": elapsed,
            "projectedHours": elapsed * total / count / 3600,
        }
        lane.write(out / "progress.json", progress)
        if count == 100 or (job == "Q33" and count == 1000):
            lane.write(folder / f"first{count}.json", progress)
    if count != total or (
        job == "Q33"
        and (
            len(speakers) != 38462
            or len(convos) != 125292
            or blanks != 6578
            or parents - seen
        )
    ):
        raise ValueError("Frozen roster or directed join differs from verified intake")
    result = {
        "rows": count,
        "orderedPin": ordered.hexdigest(),
        "seconds": time.monotonic() - start,
        "speakerCount": len(speakers),
        "conversationCount": len(convos),
        "blankMessages": blanks,
        "encoderManifestsIdentical": first == second,
        "first100": lane.read(folder / "first100.json"),
    }
    if job == "Q33":
        result["first1000"] = lane.read(folder / "first1000.json")
    return result


def run(root, old, job, out, guard, cfg):
    import tp31_teacher as teacher

    if cfg["archives"] != FILES:
        raise ValueError("Unexpected archive registration")
    filename = WIKI if job == "Q33" else STORIES
    path = AREA / filename
    gpu.require_pin(path, FILES[filename])
    secret_file = root / (job + "-private-salt")
    if job == "Q33" and "firstAttempt" in cfg:
        secret = (root.parent / "archive/Q33-private-salt").read_bytes()
        if len(secret) != 32:
            raise ValueError("Wrong original salt length")
    else:
        with secret_file.open("xb") as stream:
            secret = secrets.token_bytes(32)
            stream.write(secret)
    if job == "Q33":
        return {
            "sourcePin": FILES[WIKI],
            "frozen": frozen(out, wiki_rows(path, secret), 391294, cfg, guard, job),
        }
    full, parts, writers = stories(path, secret, teacher.sentences)
    if (len(full), len(parts), writers) != (2779, 49395, 2662):
        raise ValueError("Recalled-only roster differs from verified source census")
    if cfg["storyPrompts"] != {k: gpu.marks.protocol(k) for k in ("loss", "sentence")}:
        raise ValueError("Story prompts differ")
    lane.write(
        out / "stories.json",
        [{k: v for k, v in r.items() if k != "text"} for r in full],
    )
    result = {
        "sourcePin": FILES[STORIES],
        "stories": len(full),
        "sentences": len(parts),
        "writers": writers,
    }
    for name, items in (("loss", full), ("sentence", parts)):
        guard.check()
        gpu.reader_arm(out, items, "B", name, gpu.job_width(old), guard, job, name)
        result[name] = lane.read(out / name / "complete.json")
    result["frozen"] = frozen(out, iter(parts), len(parts), cfg, guard, job)
    hours = sum(
        lane.read(out / f / "first100.json")["projectedHours"]
        for f in ("loss", "sentence", "frozen")
    )
    result["combinedFirst100"] = {
        "projectedHours": hours,
        "packetHours": 9.9,
        "overThreeTimes": hours > 29.7,
    }
    return result
