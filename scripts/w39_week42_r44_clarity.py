"""TP195-cal. Count usable requests on Spark, without conditioning votes on the new labels."""

import json
import math

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids

Q92_PIN = "a88802c64c0ede6c414af7b80af044b79b58fe3745d2a4de97fa9691d9c1e2e5"
LIST_PIN = "ecb92bb6f95c3e5327e67c2b3535b2a9c485adfd63fdd4ca4c010a1dc1992b5b"


def upper_cutoff(n):
    """Largest k with upper two-sided 95% Clopper-Pearson endpoint strictly below .5."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("A count of eligible battles is required")
    # The endpoint is below .5 iff P[Binomial(n, .5) <= k] < .025.
    total = 0
    for k in range(n + 1):
        total += math.comb(n, k)
        if total * 40 >= 2**n:
            return None if k == 0 else k - 1
    raise AssertionError("Invalid binomial tail")


def count_labels(offsets, marks):
    if len(set(offsets)) != len(offsets) or any(
        type(i) is not int or not 0 <= i < len(marks) for i in offsets
    ):
        raise ValueError("Invalid second-draw offsets")
    selected = [marks[i] for i in offsets]
    if any(x not in ("CLEAR", "UNCLEAR", None) for x in selected):
        raise ValueError("Unknown clarity label")
    unclear = selected.count("UNCLEAR")
    k = upper_cutoff(unclear)
    return {
        "listed": len(offsets),
        "unclear": unclear,
        "clear": selected.count("CLEAR"),
        "missing": selected.count(None),
        "maxWins": k,
        "maxShare": k / unclear if k is not None else None,
    }


def second_draw(rows, protocol_pin, order_pin, second_pin, n=20000, gate=300):
    # Q92 starts with the second gate, inserts the first gate, then resumes draw two.
    if len(rows) != n + gate:
        raise ValueError("Incomplete Q92 panel")
    ids, marks = [], []
    for i, row in enumerate(rows):
        if row["index"] != i or row["binding"] != protocol_pin:
            raise ValueError("Q92 position or protocol differs")
        ids.append(row["id"])
        values = row["values"]
        if values is not None and values not in (
            {"clarity": "CLEAR"},
            {"clarity": "UNCLEAR"},
        ):
            raise ValueError("Unexpected Q92 fields")
        marks.append(None if values is None else values["clarity"])
    if len(set(ids)) != len(ids) or hash_ids(ids) != order_pin:
        raise ValueError("Q92 roster differs")
    if hash_ids(ids[:gate] + ids[2 * gate :]) != second_pin:
        raise ValueError("Reconstructed draw order differs")
    return marks[:gate] + marks[2 * gate :]


def calibrate(week, check):
    check()
    job = week / "jobs/Q92"
    folder = job / "B-r44_clarity"
    selection = week / "cards/TP195-list"
    require_pin(job / "done.json", Q92_PIN)
    require_pin(selection / "result.json", LIST_PIN)
    done = lane.read(job / "done.json")
    listing = lane.read(selection / "result.json")
    require_pin(selection / "contrasts.json", listing["privatePin"])
    require_pin(week / "cards/TP179-draw/result.json", listing["sourcePins"]["draw"])
    root = week / "week42/inputs/arena-second"
    require_pin(
        root / "source.json",
        lane.read(week / "cards/TP179-draw/result.json")["drawPin"],
    )
    require_pin(job / "input-binding.json", done["sourcePin"])
    require_pin(folder / "rows.jsonl", done["arm"]["rowsPin"])
    require_pin(folder / "protocol.json", done["arm"]["protocolPin"])
    if (
        lane.read(job / "input-binding.json")["source"]["second"]
        != lane.read(root / "source.json")["payloadPin"]
    ):
        raise ValueError("Q92 did not use the registered second draw")
    offsets = [row[0] for row in lane.read(selection / "contrasts.json")]
    if len(offsets) != listing["contrasts"] or len(offsets) != 294:
        raise ValueError("Contrast count changed")
    rows = [
        json.loads(line) for line in (folder / "rows.jsonl").read_bytes().splitlines()
    ]
    marks = second_draw(
        rows,
        done["arm"]["protocolPin"],
        done["orderPin"],
        lane.read(root / "source.json")["orderPin"],
    )
    check()
    return dict(
        **count_labels(offsets, marks),
        sourcePins={"Q92": Q92_PIN, "list": LIST_PIN},
        interval="Two-sided exact binomial 95%, strict upper endpoint below one half.",
        limit="Count calibration only. No votes grouped by clarity. Fit and finish await TP195-gate.",
    )
