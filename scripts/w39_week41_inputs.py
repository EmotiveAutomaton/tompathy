"""Prepare minimum Spark inputs. Writer identities, pause labels and priority outcomes stay local."""

import csv
import gzip
import hashlib
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

from w39_register import ROOT, WEEK
from word_table_lane import pin, read, write

INPUT = WEEK / "week41/inputs"
EX1 = "593354494096a2097f5b93cadfb221ab5a8fa27a7380a821b36818ea109a9d21"
SPLIT = re.compile(r"(?<=[.!?])\s+|[\r\n]+")


def digest(s):
    return hashlib.sha256(s.encode("utf8")).hexdigest()


def save_rows(path, rows):
    temp = path.with_suffix(".partial")
    with (
        temp.open("wb") as f,
        gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0) as z,
    ):
        for row in rows:
            z.write(
                (json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n").encode(
                    "utf8"
                )
            )
    if path.exists() and pin(path) != pin(temp):
        raise ValueError("Existing private roster differs")
    os.replace(temp, path)
    return pin(path)


def standing():
    from rapid_inputs import key
    from tompathy_engine.eval.readers.affect_data import ed_situations

    data = ROOT / ".local/readers/data"
    ed, _ = ed_situations(data / "empathetic-dialogues")
    labels = {"ed": {key("ed", r.id): r.label for r in ed.itertuples()}}
    with (data / "crowd-enVent2023/corpus/crowd-enVent_generation.tsv").open(
        encoding="utf8"
    ) as f:
        labels["envent"] = {
            key("envent", r["text_id"]): r["emotion"]
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        }
    chosen = []
    focus = {"ashamed", "embarrassed", "guilty", "shame", "guilt"}
    for source, table in labels.items():
        path = WEEK.parent / "rapid-20261127/inputs" / (source + ".jsonl.gz")
        with gzip.open(path, "rt", encoding="utf8") as f:
            if {json.loads(line)["id"] for line in f} != set(table):
                raise ValueError("Standing source does not cover frozen roster")
        for included in (True, False):
            pool = sorted(
                (
                    k
                    for k, v in table.items()
                    if (v.strip().lower() in focus) == included
                ),
                key=lambda k: digest("TP142:41:" + k),
            )
            if len(pool) < 75:
                raise ValueError("Too few rows for standing stratum")
            chosen.extend(pool[:75])
    write(INPUT / "standing-ids.json", chosen)


def reasons():
    p = ROOT / ".local/readers/data/casino/data/casino.json"
    data = read(p)
    rows = []
    for dialogue in data:
        for role, record in sorted(dialogue["participant_info"].items()):
            for rank in ("High", "Medium", "Low"):
                text = record["value2reason"][rank]
                if not isinstance(text, str) or not text.strip():
                    raise ValueError("Missing pre-negotiation reason")
                rows.append(
                    {
                        "id": digest(
                            f"TP140:41:{dialogue['dialogue_id']}:{role}:{rank}"
                        ),
                        "text": text,
                    }
                )
    if len(rows) != 6180 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("CaSiNo reason roster differs")
    h = save_rows(INPUT / "Q65.jsonl.gz", rows)
    write(
        INPUT / "Q65.json",
        {"pin": h, "source": pin(p), "rows": len(rows), "fields": ["id", "text"]},
    )


def spans(text):
    pos = 0
    for m in SPLIT.finditer(text):
        if text[pos : m.start()].strip():
            yield pos, m.start()
        pos = m.end()
    if text[pos:].strip():
        yield pos, len(text)


def writing():
    from tompathy_engine.adapters.replay import replay

    bench = ROOT / ".local/bench"
    saved = bench / "two-day-ex1-intake/sessions.json"
    if pin(saved) != EX1:
        raise ValueError("Previously aligned labels changed")
    cfg = read(bench / "two-day-input-config.json")
    raw = Path(cfg["rawRoster"])
    if pin(raw) != read(bench / "two-day-ex1-intake/intake.json")["rawRosterPin"]:
        raise ValueError("Original writing roster differs")
    originals = read(raw)
    labelled = {r["session"]: r for r in read(saved)}
    if (len(originals), len(labelled)) != (1445, 1399):
        raise ValueError("Unexpected EX1 coverage")
    rows, alignment = [], []
    raw_root = Path(cfg["rawRoot"]).resolve()
    excluded = 0
    for person in originals:
        sid = person["session"]
        found = labelled.get(sid)
        if found:
            text = found["text"]
        elif person["reconstructed"]:
            p = (raw_root / person["path"]).resolve()
            if not p.is_relative_to(raw_root) or pin(p) != person["source_sha256"]:
                raise ValueError("Unlabelled source changed")
            outcome = replay(
                [
                    json.loads(line)
                    for line in p.read_text(encoding="utf8").splitlines()
                    if line
                ]
            )
            if not outcome["reconstructed"]:
                raise ValueError("Replay differs from original census")
            text = unicodedata.normalize(
                "NFC",
                outcome["final_document"]
                .replace("\r\n", "\n")
                .replace("\r", "\n")
                .rstrip(),
            )
        else:
            excluded += 1
            continue
        ranges = []
        for j, (left, right) in enumerate(spans(text)):
            ident = digest(f"Q63:41:{sid}:{j}")
            ranges.append([ident, left, right])
            rows.append({"id": ident, "text": text[left:right].strip()})
        if found:
            alignment.append({"session": sid, "ranges": ranges})
    if (
        excluded != 1
        or len(alignment) != 1399
        or len({r["id"] for r in rows}) != len(rows)
    ):
        raise ValueError("Q63 census differs")
    h = save_rows(INPUT / "Q63.jsonl.gz", rows)
    private_pin = save_rows(INPUT / "TP135-alignment.jsonl.gz", alignment)
    write(
        INPUT / "Q63.json",
        {
            "pin": h,
            "rows": len(rows),
            "rawSessions": len(originals),
            "reconstructedSessions": len(originals) - excluded,
            "labelledSessions": len(alignment),
            "fields": ["id", "text"],
        },
    )
    write(
        INPUT / "TP135-source.json",
        {
            "labelRosterPin": EX1,
            "alignmentPin": private_pin,
            "rawRosterPin": pin(raw),
            "original": len(originals),
            "reconstructed": 1444,
            "labelled": len(labelled),
            "writers": len({r["writer"] for r in labelled.values()}),
            "sentenceRows": len(rows),
            "missingLabelsOnReconstructed": 45,
            "failedOriginalReplay": excluded,
        },
    )


if __name__ == "__main__":
    INPUT.mkdir(parents=True, exist_ok=True)
    for task in sys.argv[1:]:
        {"standing": standing, "Q65": reasons, "Q63": writing}[task]()
