"""W CPU. Project only file identifiers, task labels, transcript clocks and speech."""

import csv
import hashlib
import json
import os
import re
import wave
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r44_lock import seed

AUDIO = "4de08c351b7a2d7a9d9a0448816f6fc8ca0ce80633f820b0b1dcbe15ae36a813"
META = "bafdae6f760894ca85cbe7fdbee90f65e1b1dcad5b2df9fd3dea930572bab95a"


def components(sessions):
    # Link all recurring speakers, including partners with no self report.
    where = {}
    parents = {}

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for t in sorted(sessions):
        parents[t] = t
        for person in sorted(sessions[t]):
            parents[root(t)] = root(where.setdefault(person, t))
    return {i: root(i) for i in parents}


def speech():
    return Path(os.environ["SOUNDING_LINE_DATA_ROOT"])


def read_checked(folder, row):
    b = (folder / row["path"]).read_bytes()
    assert len(b) == row["bytes"] and hashlib.sha256(b).hexdigest() == row["sha256"]
    return b


def intervals(data):
    ret = []
    for line in data.splitlines():
        if not line.strip():
            continue
        x = json.loads(line)
        a, b = float(x["start"]), float(x["end"])
        if np.isfinite(a + b) and 0 <= a < b:
            ret.append((a, b))
    return sorted(ret)


def overlap(a, b):
    # Sum intersections of two lists of disjoint intervals.
    j = 0
    total = 0
    for l, r in a:
        while j < len(b) and b[j][1] <= l:
            j += 1
        k = j
        while k < len(b) and b[k][0] < r:
            total += max(0, min(r, b[k][1]) - max(l, b[k][0]))
            k += 1
    return total


def merge(seq):
    out = []
    for a, b in seq:
        if out and out[-1][1] >= a:
            out[-1] = (out[-1][0], max(b, out[-1][1]))
        else:
            out.append((a, b))
    return out


def header(path):
    import struct

    try:
        with wave.open(str(path), "rb") as wav:
            return wav.getframerate(), wav.getnframes(), "pcm"
    except wave.Error as e:
        if "unknown format: 3" not in str(e):
            raise
    with path.open("rb") as f:
        sig, length, typ = struct.unpack("<4sI4s", f.read(12))
        assert (sig, typ) == (b"RIFF", b"WAVE") and length + 8 <= path.stat().st_size
        while f.tell() + 8 <= length + 8:
            kind, n = struct.unpack("<4sI", f.read(8))
            offset = f.tell()
            assert offset + n <= length + 8
            if kind == b"fmt ":
                tag, nc, hz, rate, block, bits = struct.unpack("<HHIIHH", f.read(16))
                assert (
                    tag == 3
                    and bits in (32, 64)
                    and nc > 0
                    and nc * bits == 8 * block
                    and rate == hz * block
                )
            elif kind == b"data":
                assert n % block == 0
                return hz, n // block, "float"
            f.seek(offset + n + (n % 2))
    raise ValueError("missing WAV data chunk")


def speech_bind(root, check):
    check()
    if "SOUNDING_LINE_DATA_ROOT" not in os.environ or not speech().is_dir():
        return {"available": False, "eligible": False, "reason": "archive not mounted"}
    folder = speech()
    loc = folder / "open/seamless-interaction-tables/raw/assets"
    files = loc / "filelist.csv"
    tasks = loc / "interactions.csv"
    assert (
        lane.pin(files)
        == "e8ecdfd690286502193489b638208b70d1834dc3e25e2145050618e14dd568dc"
    )
    assert (
        lane.pin(tasks)
        == "af692f173b346fb3c0985ecce64eb0f6602d7958d3fdd9139bc0a65971485318"
    )
    with tasks.open(encoding="utf-8-sig") as f:
        targets = {
            x["prompt_hash"]: (x["ipc_a"], x["ipc_b"]) for x in csv.DictReader(f)
        }
    roster = {}
    people = defaultdict(set)
    partners = defaultdict(list)
    sample = []
    with files.open(encoding="utf-8-sig") as f:
        for x in csv.DictReader(f):
            key = x["file_id"]
            v, s, i, p = re.fullmatch(r"V(\d+)_S(\d+)_I(\d+)_P(\w+)", key).groups()
            session = (v, s)
            who = (v, p)
            roster[key] = (session, who, i)
            people[session].add(who)
            partners[session, i].append(key)
            if x["has_annotation_1p"] == "1" or x["has_annotation_3p"] == "1":
                sample.append(
                    (key, x["has_annotation_1p"] == "1", x["has_annotation_3p"] == "1")
                )
    assert (
        len(roster) == 129370
        and sum(x[1] for x in sample) == 491
        and sum(x[2] for x in sample) == 1663
    )
    groups = components(people)
    weights = Counter(groups[roster[k][0]] for k, fp, _ in sample if fp)
    load = [0] * 5
    fold = {}
    for group in sorted(
        weights, key=lambda g: (-weights[g], seed("TP245-fold" + str(g)))
    ):
        q = min(range(5), key=load.__getitem__)
        load[q] += weights[group]
        fold[group] = q
    wanted = {k for k, _, _ in sample}
    for k in list(wanted):
        s, _, i = roster[k]
        wanted.update(partners[s, i])
    meta = {}
    for name, f, pin in [
        ("audio", "MANIFEST_20261204_T35.json", AUDIO),
        ("transcript-vad-annotations", "MANIFEST.json", META),
    ]:
        check()
        path = folder / "open" / ("seamless-interaction-" + name) / f
        assert lane.pin(path) == pin
        for item in lane.read(path)["files"]:
            q = Path(item["path"])
            if q.stem in wanted and q.parent.name in (
                "1P-IS",
                "3P-IS",
                "audio",
                "vad",
                "transcript",
            ):
                assert not q.is_absolute() and ".." not in q.parts
                meta[q.stem, q.parent.name] = item
    counts = Counter()
    records = []
    vs = {}
    speakers = set()
    allpeople = set()
    for n, (key, fp, tp) in enumerate(sample):
        if n % 20 == 0:
            check()
            lane.write(
                root / "speech-progress.json", {"examined": n, "total": len(sample)}
            )
        s, u, i = roster[key]
        group = groups[s]
        if group not in fold:
            fold[group] = seed("TP245-add" + str(group)) % 5
        dyad = partners[s, i]
        if len(dyad) != 2:
            counts["non_dyad"] += 1
            continue
        other = next(k for k in dyad if k != key)
        if (
            any(
                (key, k) not in meta
                for k in ["audio", "transcript", "vad"]
                + (["1P-IS"] if fp else [])
                + (["3P-IS"] if tp else [])
            )
            or (other, "vad") not in meta
        ):
            counts["missing"] += 1
            continue
        file = folder / meta[key, "audio"]["path"]
        if file.stat().st_size != meta[key, "audio"]["bytes"]:
            raise ValueError("WAV length changed")
        try:
            hz, frames, kind = header(file)
        except (wave.Error, ValueError, EOFError):
            counts["format"] += 1
            continue
        if hz != 48000 or frames <= 0:
            counts["format"] += 1
            continue
        seconds = frames / hz
        counts[kind] += 1
        counts["headers"] += 1
        for k in (key, other):
            if k not in vs:
                vs[k] = merge(intervals(read_checked(folder, meta[k, "vad"])))
        v, b = vs[key], vs[other]
        t = intervals(read_checked(folder, meta[key, "transcript"]))
        if not v or not b or not t:
            counts["empty"] += 1
            continue
        lag = []
        prev = -1
        for on, _ in v:
            while prev + 1 < len(b) and b[prev + 1][0] < on:
                prev += 1
            if prev >= 0:
                lag.append(on - b[prev][1])
        voiced = sum(end - start for start, end in v)
        cadence = [
            len(v) / seconds,
            voiced / seconds,
            overlap(v, b) / voiced,
            float(np.median(lag)) if lag else None,
        ]
        ipc = targets.get(i, ("", ""))
        # Only a common nonempty code cannot be swapped between the two roles.
        concordant = bool(ipc[0] and ipc[0] == ipc[1])
        counts["paired"] += 1
        counts["segments"] += len(t)
        counts["latencies"] += len(lag)
        counts["third"] += int(tp)
        allpeople.add(u)
        if fp:
            counts["first"] += 1
            speakers.add(u)
            counts["twoRoleCodes"] += int(all(ipc))
            counts["identifiable"] += int(concordant)
        records.append(
            {
                "key": key,
                "first": fp,
                "third": tp,
                "fold": fold[group],
                "cadence": cadence,
                "files": {
                    k: meta[key, k]
                    for k in ("audio", "transcript", "vad", "1P-IS", "3P-IS")
                    if (key, k) in meta
                },
                "other": meta[other, "vad"],
            }
        )
    out = root / "speech-index.json"
    assert not out.exists()
    lane.write(out, records)
    public = {
        k: v
        for k, v in counts.items()
        if k in ["headers", "paired", "segments", "latencies", "third", "first"]
    }
    return dict(
        available=True,
        encoding=[k for k in ("pcm", "float") if counts[k]],
        **public,
        firstSpeakers=len(speakers),
        speakers=len(allpeople),
        folds=len(set(fold.values())),
        firstComponents=len(weights),
        minimumFold=min(load) if min(load) >= 11 else None,
        hasAudio=counts["first"] >= 200 and min(load) >= 11,
        ipcEnough=counts["identifiable"] >= 200,
        eligible=False,
        reason="IPC codes describe prompts. The held file list gives no speaker-to-A/B role crosswalk or independently rated speaker IPC outcomes.",
        sources=[META, AUDIO, lane.pin(files), lane.pin(tasks)],
        cache=lane.pin(out),
    )


def compute(w, root, name, check):
    if name == "TP245-bind":
        assert overlap([(0, 3), (6, 9)], [(2, 4), (5, 7)]) == 2
        assert len(set(components({1: {1, 2}, 2: {3, 4}, 3: {1, 4}}).values())) == 1
        return speech_bind(root, check)
    if name == "TP249-anxiety-bind":
        from r43_w import recalled

        first, second = recalled(w)
        assert len(second) == 7666
        return {
            "reports": len(second),
            "writers": len({x[0] for x in second}),
            "labels": len({x[1] for x in second}),
            "crowd": len(first),
            "crowdWriters": len({x[0] for x in first}),
            "directAnxiety": False,
            "reason": "ISEAR has seven assigned feelings. It cannot supply a separate anxiety or worry rating.",
        }
    from r44_local_units import run

    return run(w, root, name, check)
