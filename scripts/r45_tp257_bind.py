"""Room disjointness and target observability, using join keys only."""

import json
import os
import zipfile
from collections import defaultdict
from pathlib import Path

import r45_lock as lock
import word_table_lane as lane

HOST = "W"
NEEDS = ()
HAB = "9a99479b4e702e03e27635abba6732bae1f8b107cc2ac8b5a631b81e9a61c886"
DELI = "ad24289c4d75593e22fb640fec55186dbb6a10b2cba61d7f854aba04df8c208d"
WID = "worker_hash"
PID = "metadata.participant_id"
CID = "candidates.metadata.id"


def tables(base):
    p = base / "open/habermas-machine-2024/MANIFEST.json"
    assert lane.pin(p) == HAB
    files = {}
    for x in lane.read(p)["files"]:
        if not x["path"].endswith(".parquet"):
            continue
        f = base / x["path"]
        assert f.parent == p.parent / "raw" and lane.pin(f) == x["sha256"]
        files[f.stem[7:]] = f
    assert len(files) == 4
    return files


def read(f, fields):
    import pyarrow.parquet as pq

    return pq.read_table(f, columns=fields, use_threads=False).to_pylist()


def select(rooms):
    seen = set()
    answer = []
    for k, members in sorted(
        rooms.items(), key=lambda x: lock.seed("TP257-room:" + repr(x[0]))
    ):
        if (
            not 3 <= len(members) <= 5
            or not all(members)
            or not seen.isdisjoint(members)
        ):
            continue
        answer.append(k)
        seen.update(members)
    return answer, seen


def layout(files):
    rooms = defaultdict(dict)
    by_set = defaultdict(set)
    vote = defaultdict(set)
    worker = {}
    for x in read(
        files["candidate_comparisons"],
        [PID, WID, CID, "round_id", "iteration_id", "question.id"],
    ):
        ids = tuple(sorted(x[CID] or ()))
        k = x["question.id"], x["round_id"], x["iteration_id"], ids
        if not ids or not x[WID] or not x[PID]:
            continue
        worker[x[PID]] = x[WID]
        rooms[k][x[WID]] = x[PID]
        by_set[x[WID], ids].add(k)
    finals = read(files["final_preference_rankings"], [PID, WID, CID])
    final_groups = defaultdict(dict)
    for x in finals:
        ids = tuple(sorted(x[CID] or ()))
        if ids and x[WID] and x[PID]:
            final_groups[ids][x[WID]] = x[PID]
            for k in by_set[x[WID], ids]:
                vote[k].add(x[WID])
    return rooms, final_groups, vote


def run(w, root, check):
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
    files = tables(base)
    rooms, finals, vote = layout(files)
    valid = {k: v for k, v in rooms.items() if 3 <= len(v) <= 5}
    complete = {k: v for k, v in valid.items() if vote[k] == set(v)}
    disjoint, people = select(complete)
    final_set, users = select(finals)
    known = defaultdict(set)
    for key, r in rooms.items():
        for c in key[3]:
            known[c].update(r)
    shared = {
        ids: m
        for ids, m in finals.items()
        if len(ids) >= 2 and all(set(m) <= known[c] for c in ids)
    }
    matched, raters = select(shared)
    check()
    p = base / "open/deli-corpus/raw/deli-corpus.zip"
    assert lane.pin(p) == DELI
    with zipfile.ZipFile(p) as z, z.open("deli-corpus/utterances.jsonl") as lines:
        peers = defaultdict(set)
        for row in map(json.loads, lines):
            if row["speaker"]:
                peers[row["conversation_id"]].add(row["speaker"])
    return dict(
        eligible=len(matched) >= 300,
        manifest=HAB,
        parquet=[k for k in sorted(files)],
        initialRooms=len(valid),
        sameCandidateRooms=len(complete),
        sameCandidateDisjoint=len(disjoint),
        finalRooms=len(finals),
        finalDisjoint=len(final_set),
        finalWorkers=len(users),
        linkedRooms=len(matched),
        linkedWorkers=len(raters),
        deliRooms=len(peers),
        deliInRange=sum(3 <= len(m) <= 5 for m in peers.values()),
        deliPin=DELI,
        pressureImputed=False,
    )
