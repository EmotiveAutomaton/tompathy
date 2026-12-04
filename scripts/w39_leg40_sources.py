"""Round 40 source admission. Release schema, counts and file hashes only."""

import csv
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

import word_table_lane as lane
from day_archive_jobs import AREA, FILES, STORIES, WIKI
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_standing_inputs import Q33_RECEIPT

STAGE = Path("/home/agent/.local/share/sounding-line-archive/20261203-r40")
RELEASES = {
    "TP123-retold-intake": "hippocorpus-v3-retold",
    "TP127-intake": "winning-args-corpus",
}


def manifest(folder, check):
    marker = folder / "STAGED.json"
    record = lane.read(marker)
    if record["slug"] != folder.name:
        raise ValueError("Staged source name differs")
    paths = {}
    for entry in record["files"]:
        check()
        path = (folder / entry["path"]).resolve()
        if not path.is_relative_to(folder.resolve()) or entry["path"] in paths:
            raise ValueError("Invalid staged member")
        if path.stat().st_size != entry["bytes"]:
            raise ValueError("Staged member size differs")
        require_pin(path, entry["sha256"])
        paths[entry["path"]] = path
    return record, paths


def pair_keys(path, expected, key, check):
    counts = Counter()
    rows = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if rows % 400 == 0:
                check()
            if row["memType"] != expected:
                raise ValueError(
                    "Archive selection differs from its designated memory type"
                )
            if row[key].strip() and row["story"].strip():
                counts[row[key].strip()] += 1
            rows += 1
    return rows, counts


def inspect_release(week, unit, check):
    folder = STAGE / RELEASES[unit]
    doc, paths = manifest(folder, check)
    result = {
        "card": unit,
        "markerPin": lane.pin(folder / "STAGED.json"),
        "files": {entry["path"]: entry["sha256"] for entry in doc["files"]},
    }
    if unit == "TP123-retold-intake":
        key = doc["pair_field"]
        if key != "recAgnPairId" or doc["selection"] != "memType=retold":
            raise ValueError("Unexpected retelling selection or pair field")
        require_pin(AREA / STORIES, FILES[STORIES])
        n1, earlier = pair_keys(AREA / STORIES, "recalled", key, check)
        n2, later = pair_keys(paths["hcV3-stories-retold.csv"], "retold", key, check)
        shared = earlier.keys() & later.keys()
        result.update(
            recalled=n1,
            retold=n2,
            sharedKeys=len(shared),
            oneToOneKeys=sum(earlier[k] == later[k] == 1 for k in shared),
            ambiguousSharedKeys=len(shared)
            - sum(earlier[k] == later[k] == 1 for k in shared),
            sourceRecalledPin=FILES[STORIES],
            markerPairCount=doc["matched_pair_keys"],
            checked=n1 == 2779
            and n2 == doc["retold_rows"]
            and len(shared) == doc["matched_pair_keys"],
        )
    else:
        counts = Counter()
        flags = Counter()
        prior = set()
        threads = set()
        with paths["utterances.jsonl"].open(encoding="utf8") as stream:
            for line in stream:
                row = json.loads(line)
                if counts["utterances"] % 2048 == 0:
                    check()
                counts["utterances"] += 1
                threads.add(row["root"])
                meta = row["meta"]
                flag = meta.get("success")
                flags[
                    str(flag)
                    if flag is None or isinstance(flag, bool) or type(flag) is int
                    else "other"
                ] += 1
                if row.get("user") not in (None, "", "[deleted]") and isinstance(
                    row.get("timestamp"), (int, float)
                ):
                    counts["attributableDatedUtterances"] += 1
                    prior.add(row["user"])
                if row.get("reply-to") == row["root"]:
                    counts["directReplies"] += 1
        result.update(
            counts=dict(counts),
            threads=len(threads),
            datedAuthors=len(prior),
            successFieldCounts=dict(flags),
            checked=True,
            awardHistoryQualified=False,
            limit="The release contains conversation success labels. The history check still needs to establish who received each award and when before the matched reader roster can open.",
        )
    write(week / "cards" / unit / "result.json", result)
    return 0


def talk(week, check):
    import numpy as np

    source = week.parent / "day-20261128/archive-b/jobs/Q33"
    require_pin(source / "receipt.json", Q33_RECEIPT)
    rec = lane.read(source / "receipt.json")
    inputs = week / "copies/TP108/inputs.json"
    binding = lane.read(inputs)
    if (
        binding["sourceReceiptPin"] != Q33_RECEIPT
        or binding["sourceArchivePin"] != FILES[WIKI]
    ):
        raise ValueError("TP108 observed roster differs from Q33")
    require_pin(AREA / WIKI, FILES[WIKI])
    with (
        zipfile.ZipFile(AREA / WIKI) as archive,
        archive.open("wiki-corpus/utterances.jsonl") as handle,
    ):
        readable = isinstance(json.loads(next(handle))["text"], str)
    if not readable:
        raise ValueError("Original talk messages unreadable")
    files = sorted(
        k
        for k in rec["artifacts"]
        if k.startswith("frozen/from-") and k.endswith(".npz")
    )
    first = source / files[0]
    require_pin(first, rec["artifacts"][files[0]])
    with np.load(first, allow_pickle=False) as d:
        base, tags = d["x"].shape[1], d["tags"].shape[1]
    check()
    write(
        week / "cards/TP126-source/result.json",
        {
            "card": "TP126-source",
            "sourcePin": FILES[WIKI],
            "q33ReceiptPin": Q33_RECEIPT,
            "tp108InputPin": hashlib.sha256(inputs.read_bytes()).hexdigest(),
            "counts": binding["counts"],
            "batches": len(files),
            "baseWidth": base,
            "tagCount": tags,
            "completeTagEncoderVectors": binding["completeNeedVectorsSaved"],
            "textReadable": readable,
            "checked": base == 384
            and tags == 19
            and binding["counts"]["messages"] == 391294,
        },
    )
    return 0
