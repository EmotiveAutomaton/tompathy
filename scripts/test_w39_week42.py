import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import w39_rosters
import word_table_lane as lane
from w39_event import FEATURES
from w39_leg40_gpu import hash_ids
from w39_source import WAVES
from w39_week42_battles import GATE_PIN, PILOT_PINS, protocol
from w39_week42_cards import old_panels
from w39_week42_delivery import appraisal_slice


def test_checkpoint_exports_only_durable_appraisal_codes(tmp_path):
    folder = tmp_path / "jobs/G49/W-features"
    folder.mkdir(parents=True)
    ids = [hashlib.sha256(key).hexdigest() for key in (b"first", b"second")]
    source_order = hash_ids(ids)
    fields = list(lane.core.FEATURES)
    lane.write(folder.parent / "input-binding.json", {"orderPin": source_order})
    lane.write(
        folder / "protocol.json",
        {"schema": {"required": fields}, "inputPin": source_order},
    )
    binding = lane.pin(folder / "protocol.json")
    lane.write(folder / "progress.json", {"rows": 2})
    for i, values in enumerate(([3] * 8, None)):
        lane.append(
            folder / "rows.jsonl",
            {
                "index": i,
                "binding": binding,
                "id": ids[i],
                "values": values,
                "text": "synthetic private field",
                "responseHash": "synthetic",
            },
        )
    with (folder / "rows.jsonl").open("ab") as stream:
        stream.write(b'{"unfinished"')
    appraisal_slice(tmp_path, "G49", 0, 2, lambda: None)
    output = tmp_path / "week42/inputs/appraisals/G49/0-2/codes.jsonl"
    rows = [json.loads(line) for line in output.read_bytes().splitlines()]
    assert rows == [
        {"id": ids[0], **dict.fromkeys(fields, 3)},
        {"id": ids[1], **dict.fromkeys(fields)},
    ]
    with pytest.raises(ValueError, match="checkpoint"):
        appraisal_slice(tmp_path, "G49", 0, 3, lambda: None)
    lane.write(folder.parent / "input-binding.json", {"orderPin": hash_ids(ids[::-1])})
    with pytest.raises(ValueError, match="roster"):
        appraisal_slice(tmp_path, "G49", 0, 2, lambda: None)


def test_missing_impact_keeps_a_rated_event_in_calibration(tmp_path, monkeypatch):
    sources = [
        {"id": "a", "writer": "one", "kind": "event", "impact": 3},
        {"id": "b", "writer": "two", "kind": "event", "impact": None},
        {"id": "c", "writer": "one", "kind": "long", "impact": 3},
    ]
    monkeypatch.setattr(w39_rosters, "copied", lambda week, source: sources)
    monkeypatch.setattr(w39_rosters, "staged", lambda week, source: sources)
    ids = ["a", "b"]
    for job, role in (("Q41", "B"), ("G22", "W")):
        path = tmp_path / "jobs" / job / WAVES
        path.mkdir(parents=True)
        for key in ids:
            lane.append(
                path / "rows.jsonl",
                {"id": key, "values": {role + "-features": [4] * 8}},
            )
        lane.write(path / "done.json", {"rowsPin": lane.pin(path / "rows.jsonl")})
    dest = tmp_path / "week42/inputs/rosters/people-waves"
    dest.mkdir(parents=True)
    for row in sources[:2]:
        lane.append(dest / "roster.jsonl", {"id": row["id"], "writer": row["writer"]})
    lane.write(
        dest / "manifest.json",
        {
            "scope": "T3",
            "sha256": lane.pin(dest / "roster.jsonl"),
            "orderPin": hash_ids(ids),
        },
    )
    dest = tmp_path / "week42/inputs/appraisals/Q41-waves"
    dest.mkdir(parents=True)
    for key in ids:
        lane.append(dest / "codes.jsonl", {"id": key, **dict.fromkeys(FEATURES, 4)})
    lane.write(
        dest / "manifest.json",
        {
            "job": "Q41-waves",
            "rows": 2,
            "fields": list(FEATURES),
            "orderPin": hash_ids(ids),
            "sourceReceiptPin": lane.pin(tmp_path / "jobs/Q41" / WAVES / "done.json"),
            "codesPin": lane.pin(dest / "codes.jsonl"),
        },
    )
    writers, keys, first, second, _ = old_panels(tmp_path, "waves-events")
    assert writers.tolist() == ["one", "two"] and keys.tolist() == ids
    assert first.shape == second.shape == (2, 8)
    np.testing.assert_array_equal(first, second)


def test_expansion_matches_landed_primary_gate_and_pilots():
    root = Path(__file__).resolve().parents[1]
    result = lane.read(root / "docs/exchange/r42/block-03/results/TP162-gate.json")
    assert result["sourceReceiptPin"] == GATE_PIN
    aggregate = result["aggregate"]
    assert aggregate["sourcePins"] == {"Q78": PILOT_PINS["B"], "G48": PILOT_PINS["W"]}
    primaries = [
        k
        for k, v in aggregate["fields"].items()
        if v["eligible"] and v["role"] == "primary"
    ]
    _, schema, parse = protocol("r42_finished")
    assert schema["required"] == primaries == ["finished"]
    assert parse({"finished": "yes"}) == {"finished": "yes"}
    assert parse({"finished": "yes", "warm": "no"}) is None
    assert protocol("r42_learn")[1]["required"] == ["wants_to_learn"]
