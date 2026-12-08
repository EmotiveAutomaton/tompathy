"""Compare the two original need readers on the same input order, including missingness."""

import hashlib
import json

import numpy as np
import word_table_lane as lane
from day_need import CHANGE, NEEDS, validate
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week41_agreement import agreement

PAIRS = {"forum": ("Q74", "G45", 53628), "turns": ("Q75", "G46", 11919)}
NEED = tuple(NEEDS)
DIRECTION = tuple(CHANGE)
SOURCE_RECEIPTS = {
    "G45": "ed313cba30de3f629322e46e37b3e881a89c335594417ec71c9b6bd709d7bfeb",
    "Q75": "f86cadfb5b595a9ee2663d30587d9d7758ef2b3dbd0411e46c87313f1269abdf",
}


def delivered(week, job):
    folder = week / "week41/inputs/paired-need-codes" / job
    verified = lane.read(folder / "delivery.json")
    manifest = folder / "manifest.json"
    require_pin(manifest, verified["verifiedManifestPin"])
    meta = lane.read(manifest)
    if meta["job"] != job or meta["sourceReceiptPin"] != SOURCE_RECEIPTS[job]:
        raise ValueError("Delivered codes refer to a different reader job")
    blob = (folder / "codes.bin").read_bytes()
    decode(blob, meta)
    return blob, meta


def measure(week, panel, check):
    q, g, _ = PAIRS[panel]
    if panel == "forum":
        return compare(panel, ordered_codes(week, q, check), delivered(week, g))
    return compare(panel, delivered(week, q), ordered_codes(week, g, check))


def ordered_codes(week, job, check):
    """Return one byte per original row. Zero means missing, including invalid answers."""
    size = next(n for q, g, n in PAIRS.values() if job in (q, g))
    folder = week / "jobs" / job
    done = lane.read(folder / "done.json")
    arm = ("B" if job.startswith("Q") else "W") + "-need"
    meta = done["arms"][arm]
    require_pin(folder / "input-binding.json", done["sourceBinding"])
    require_pin(folder / arm / "protocol.json", meta["protocolPin"])
    path = folder / arm / "rows.jsonl"
    require_pin(path, meta["rowsPin"])
    input_binding = lane.read(folder / "input-binding.json")
    keys = []
    buf = bytearray()
    with path.open(encoding="utf8") as stream:
        for i, line in enumerate(stream):
            if i % 1024 == 0:
                check()
            row = json.loads(line)
            if row["index"] != i or row["binding"] != meta["protocolPin"]:
                raise ValueError("Need panel order or protocol differs")
            keys.append(row["id"])
            a = row["values"]
            if a is None:
                buf.append(0)
            elif validate(a) is None:
                raise ValueError("Unexpected saved need/change answer")
            else:
                buf.append(
                    1
                    + len(DIRECTION) * NEED.index(a["need"])
                    + DIRECTION.index(a["change"])
                )
    if not (
        len(set(keys))
        == len(buf)
        == done["rows"]
        == meta["rows"]
        == input_binding["rows"]
        == size
        and size - buf.count(0) == meta["valid"]
        and hash_ids(keys) == input_binding["orderPin"]
    ):
        raise ValueError("Original need panel count, ordering or coverage differs")
    return bytes(buf), {
        "job": job,
        "rows": size,
        "valid": meta["valid"],
        "sourceReceiptPin": lane.pin(folder / "done.json"),
        "input": input_binding,
        "codesPin": hashlib.sha256(buf).hexdigest(),
        "needLabels": list(NEED),
        "changeLabels": list(DIRECTION),
    }


def decode(blob, receipt):
    if (
        hashlib.sha256(blob).hexdigest() != receipt["codesPin"]
        or len(blob) != receipt["rows"]
        or receipt["needLabels"] != list(NEED)
        or receipt["changeLabels"] != list(DIRECTION)
    ):
        raise ValueError("Compact need code binding differs")
    values = np.frombuffer(blob, dtype=np.uint8).astype(int) - 1
    missing = values < 0
    if (
        np.any(values >= len(NEED) * len(DIRECTION))
        or (~missing).sum() != receipt["valid"]
    ):
        raise ValueError("Unexpected compact code or coverage")
    need = values // len(DIRECTION)
    direction = values % len(DIRECTION)
    direction[missing] = -1
    if np.any((need == NEED.index("none")) & (direction != DIRECTION.index("neither"))):
        raise ValueError("Invalid direction for an unmarked need")
    return need, direction


def compare(panel, first, second):
    q, g, n = PAIRS[panel]
    b, br = first
    w, wr = second
    if (br["job"], wr["job"], br["rows"], wr["rows"]) != (q, g, n, n) or br[
        "input"
    ] != wr["input"]:
        raise ValueError(
            "Pair requires the registered input roster and both original readers"
        )
    bn, bc = decode(b, br)
    wn, wc = decode(w, wr)
    labels = ["acceptance" if k == "belonging" else k for k in NEED]
    fields = ("labels", "BbyW", "paired", "kappa")
    comparisons = {
        name: {k: result[k] for k in fields}
        for name, result in (
            ("need", agreement(bn, wn, labels)),
            ("change", agreement(bc, wc, list(DIRECTION))),
        )
    }
    return {
        "readerB": br["sourceReceiptPin"],
        "readerW": wr["sourceReceiptPin"],
        "rows": n,
        "bothMissing": int(((bn < 0) & (wn < 0)).sum()),
        "onlyBValid": int(((bn >= 0) & (wn < 0)).sum()),
        "onlyWValid": int(((bn < 0) & (wn >= 0)).sum()),
        "bothValid": int(((bn >= 0) & (wn >= 0)).sum()),
        **comparisons,
        "limit": "Agreement on common valid rows describes the two readers. Human accuracy requires an external answer key.",
    }
