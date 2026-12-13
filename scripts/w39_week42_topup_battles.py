"""Produce and verify only the blind second-draw gate for transfer T6."""

import hashlib
import json

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week41_battles import prepare

FIRST = "a494e628d1634ebd95d0f5a5a98c19e3390ffab9dd454ad84b30bd06e56d5188"


def second_draw(week, check):
    require_pin(week / "week41/inputs/arena-expanded/source.json", FIRST)
    check()
    info = prepare(week, count=20000, second_draw=True)
    root = week / "week42/inputs/arena-second"
    gate = root / "gate300.jsonl"
    ids = set()
    sample = []
    with (root / "blind.jsonl").open("rb") as f:
        for i, line in enumerate(f):
            if i % 100 == 0:
                check()
            row = json.loads(line)
            if set(row) != {"id", "prompt", "a", "b"} or row["id"] in ids:
                raise ValueError("Second-draw schema or order differs")
            ids.add(row["id"])
            if i < 300:
                sample.append(line)
    if len(ids) != 20000 or len(sample) != 300:
        raise ValueError("Second draw did not fill the gate")
    raw = b"".join(sample)
    if gate.exists():
        require_pin(gate, hashlib.sha256(raw).hexdigest())
    else:
        with gate.open("xb") as out:
            gate.chmod(0o600)
            out.write(raw)
    return {"source": info, "drawPin": lane.pin(root / "source.json"),
            "gatePin": lane.pin(gate), "gateBattles": 300, "gateSides": 600,
            "gateRule": "First 300 keys of the second draw in original hash order."}
