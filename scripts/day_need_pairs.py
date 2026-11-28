"""Bind the Q35 and Q36 need judgments to the exact registered samples. Private stage only."""

import hashlib
import json
import re
import tarfile
from pathlib import Path

import numpy as np
from day_need import CHANGE, NEEDS, validate
from rapid_cpu_dispatch import confirmed
from rapid_head_check import bound, read
from rapid_inputs import key
from rapid_marks import digest, protocol
from week_word_profiles import INPUT, RECEIPT
from word_table_lane import pin

DAY = Path(".local/day-20261128")
PINS = {
    "Q35": "661ca33cdecd3b52b5d2dc428a8c0f5f4915b5ed48a966d8aa6253c150b5774e",
    "Q36": "ed8beac51a05f5dfe26f4e64114ffb6173b2c1e1cfc2d858f0a537bc8c5e760b",
}


def arm_rows(job, arm, kind, check):
    from rapid_gpu import C
    from word_table_lane import MODELS

    tr = read(DAY / (job + "-transfer.json"))
    folder = Path(tr["mirror"])
    rec = read(bound(folder / "receipt.json", PINS[job]))
    if not (
        tr["nativeExited"]
        and tr["ownedFlockReleased"]
        and tr["sourceReceiptPin"] == PINS[job]
        and rec["owner"] == tr["release"]["owner"]
        and tr["release"]["exitCode"] == 0
    ):
        raise ValueError("Missing exact reader release")
    armfile = folder / arm / "protocol.json"
    cfg = read(bound(armfile, rec["artifacts"][arm + "/protocol.json"]))
    end = read(
        bound(folder / arm / "complete.json", rec["artifacts"][arm + "/complete.json"])
    )
    model, modelpin = C if arm == "C" else MODELS["B"]
    if any(cfg[k] != v for k, v in protocol(kind).items()) or (
        cfg["model"],
        cfg["modelPin"],
    ) != (model, modelpin):
        raise ValueError("Wrong prompt or model for this panel")
    if (
        cfg["think"]
        or cfg["options"]
        != {
            "temperature": 0,
            "seed": 23,
            "num_ctx": 4096,
            "num_predict": 256,
            "num_thread": 3,
        }
        or cfg["width"] != 1
        or end["protocolPin"] != pin(armfile)
    ):
        raise ValueError("Changed decoding or protocol")
    result = {}
    valid = 0
    pat = re.compile(re.escape(arm) + r"/from-[0-9]{6}\.json")
    archive = bound(DAY / tr["file"], tr["sha256"])
    with tarfile.open(archive, "r|gz") as tar:
        for m in tar:
            if not pat.fullmatch(m.name):
                continue
            pos = len(result)
            if pos % 200 == 0:
                check()
            raw = tar.extractfile(m).read()
            if (
                m.name != f"{arm}/from-{pos:06d}.json"
                or hashlib.sha256(raw).hexdigest() != rec["artifacts"][m.name]
            ):
                raise ValueError("Out-of-order or changed reader responses")
            for r in json.loads(raw):
                try:
                    value = validate(json.loads(r["response"]))
                except (ValueError, TypeError):
                    value = None
                if value != r["values"] or r["id"] in result:
                    raise ValueError("Duplicate report or invalid saved interpretation")
                result[r["id"]] = (
                    (-1, -1)
                    if value is None
                    else (
                        list(NEEDS).index(value["need"]),
                        list(CHANGE).index(value["change"]),
                    )
                )
                valid += int(value is not None)
    if (
        len(result) != end["rows"]
        or valid != end["valid"]
        or digest("\n".join(result)) != cfg["inputPin"]
        or cfg["inputPin"] != end["inputPin"]
    ):
        raise ValueError("Original count or ordered roster differs")
    return result, end


def prepare(out, check):
    base, base_end = arm_rows("Q35", "B", "need", check)
    ordered = list(base)
    if len(ordered) != 31450:
        raise ValueError("Unexpected Q35 frame")
    corp = {"ed": ordered[:24850], "envent": ordered[24850:]}
    chosen = [
        s
        for name, n in (("ed", 1000), ("envent", 500))
        for s in sorted(corp[name], key=lambda k: digest("Q36:23:" + k))[:n]
    ]
    probe = sorted(chosen, key=lambda k: digest("Q36:reword:23:" + k))[:1000]
    marks = {"B": base}
    receipts = {"B": base_end}
    for arm, kind, roster in (
        ("C", "need", chosen),
        ("need2", "need2", probe),
        ("need3", "need3", probe),
    ):
        marks[arm], receipts[arm] = arm_rows("Q36", arm, kind, check)
        if list(marks[arm]) != roster:
            raise ValueError("Saved subset differs from prior sampling rule")
    stage = DAY / "TP86-inputs-b-a"
    source = confirmed(stage)
    if source != "f4bb88955725e44843c0c1bccb49d4ed9f557ed49cd532424e9a9b6acafefeb8":
        raise ValueError("Writer and assigned word roster differs")
    prep = read(stage / "receipt.json")["source"]["panels"]
    forecast = read(bound(INPUT / "receipt.json", RECEIPT))
    payload = {}
    stop = 0
    for src, ids in corp.items():
        with (
            np.load(
                bound(INPUT / (src + ".npz"), forecast["sources"][src]["filePin"])
            ) as f,
            np.load(bound(stage / (src + "-raw.npz"), prep[src]["pin"])) as registered,
        ):
            keys = [key(src, x) for x in f["ids"].astype(str)]
            if len(set(keys)) != len(ids) or set(keys) != set(ids):
                raise ValueError("Saved writer and mark frames differ")
            position = {k: i for i, k in enumerate(keys)}
            ix = [position[k] for k in ids]
            persons = registered["writer"][ix]
            words = registered["word"][ix]
            if not np.array_equal(
                words, f["words"].astype(str)[f["truth"].argmax(1)][ix]
            ):
                raise ValueError("Saved word roster differs")
            payload[src + "Writer"] = persons + stop
            stop += int(persons.max()) + 1
            payload[src + "Word"] = words
        for arm, data in marks.items():
            payload[src + arm] = np.array(
                [data.get(k, (-1, -1)) for k in ids], dtype=np.int8
            )
            payload[src + arm + "Selected"] = np.array([k in data for k in ids])
    path = out / "need-marks.npz"
    with path.open("xb") as f:
        np.savez_compressed(f, **payload)
    return {
        "jobs": PINS,
        "arms": receipts,
        "writerSource": source,
        "forecastSource": RECEIPT,
        "panelPin": pin(path),
        "needLabels": list(NEEDS),
        "changeLabels": list(CHANGE),
    }
