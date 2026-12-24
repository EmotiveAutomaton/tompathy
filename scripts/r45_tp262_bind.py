"""Separate coverage for compression, laughter and helping. No channel trajectories."""

import json
import os
import zipfile
from collections import Counter
from pathlib import Path

import word_table_lane as lane
from r45_tp257_bind import DELI

HOST = "W"
NEEDS = ()


def run(w, root, check):
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]) / "open"
    es = base / "esconv/raw/ESConv.json"
    assert (
        lane.pin(es)
        == "aa0556c5b330562ba009c1cd5137486bfa2a7255f33225a6524cd58f7efdd9af"
    )
    dialogs = lane.read(es)
    lengths = [len(x["dialog"]) for x in dialogs]
    z = base / "deli-corpus/raw/deli-corpus.zip"
    assert lane.pin(z) == DELI
    with zipfile.ZipFile(z) as zs, zs.open("deli-corpus/utterances.jsonl") as lines:
        rooms = Counter(json.loads(r)["conversation_id"] for r in lines)
    p = w.parent / "readers/models/smol135"
    check()
    return dict(
        eligible=True,
        supportSessions=len(dialogs),
        minSeven=sum(n >= 7 for n in lengths),
        supportPin=lane.pin(es),
        deli=len(rooms),
        deliMinSeven=sum(n >= 7 for n in rooms.values()),
        deliPin=DELI,
        smol135=(p / "model.safetensors").is_file(),
        headsets={
            tag: sum(1 for d in (base / tag / "raw").iterdir() if d.is_dir())
            for tag in ("ami-close-talk", "ami-close-talk-slr16", "icsi-close-talk")
        },
        evidence="inventory only",
    )
