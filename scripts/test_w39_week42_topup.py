"""Constructed checks for the December 12 protocols. No participant record is read."""

import json
from pathlib import Path

import numpy as np
import pytest
import word_table_lane as lane
from w39_event import RATINGS
from w39_rate import protocol
from w39_week42 import JOBS
from w39_week42_topup import PACKET, READER_JOBS
from w39_week42_topup_gpu import LABEL_PROMPT, deliver_revisions, inputs, sides
from w39_week42_topup_pairs import columns
from w39_week42_topup_shapes import coefficients


def test_topup_label_words_and_dispatch():
    assert READER_JOBS <= JOBS.keys()
    packet = (Path(__file__).resolve().parents[1] / PACKET).read_text("utf8")
    assert "> " + LABEL_PROMPT + "\n" in packet
    text, schema, parse = protocol("r43_outcome")
    assert text.count("[wording]") == 1 and schema is None
    for kind in ("NET", "SINGLE", "OTHERS"):
        for t in ("FORWARD", "NOT"):
            assert parse(kind + " " + t) == {"kind": kind, "time": t}
    for value in ("NET", "others not", "NET NOT because", "SINGLE / FORWARD"):
        assert parse(value) is None
    _, fmt, check = protocol("r43_asks_back")
    assert fmt["required"] == ["asks_back"] and check({"asks_back": "yes"}) == {"asks_back": "yes"}


def test_revision_return_keeps_both_sides_missing_and_private(tmp_path):
    items = [{"id": "opaque", "old": "", "new": "example text"}]
    path = tmp_path / "reader.jsonl"
    lane.append(path, items[0])
    assert inputs(path, lane.pin(path), 1, ("old", "new")) == items
    job = tmp_path / "rows.jsonl"
    for i, item in enumerate(sides(items, ("old", "new"))):
        lane.append(job, dict(item, index=i, binding="test-protocol", values=[4] * 8 if i else None))
    with pytest.raises(ValueError, match="counts"):
        deliver_revisions(tmp_path, items, job, lane.pin(job), "test-protocol", 2)
    assert not (tmp_path / "G62-manifest.json").exists()
    receipt = deliver_revisions(tmp_path, items, job, lane.pin(job), "test-protocol", 1)
    assert receipt["valid"] == 1 and receipt["rows"] == 2
    output = [json.loads(row) for row in (tmp_path / receipt["file"]).read_bytes().splitlines()]
    assert output == [
        {"id": "opaque", "side": s, **dict.fromkeys(lane.core.FEATURES, n)}
        for s, n in (("old", None), ("new", 4))
    ]
    assert deliver_revisions(tmp_path, items, job, lane.pin(job), "test-protocol", 1) == receipt
    with pytest.raises(ValueError):
        inputs(path, lane.pin(path), 1, ("old", "new", "target"))


def test_revision_receiver_checks_native_worker_separately_from_venv_launcher(tmp_path, monkeypatch):
    import w39_week42_topup_gpu as reader
    import word_table_g3_follow

    week = tmp_path / "week"
    job = week / "jobs/G62"
    arm = job / "W-features"
    arm.mkdir(parents=True)
    exchange = tmp_path / "bench/T92-G62"
    exchange.mkdir(parents=True)
    rows = [{"id": f"{i:064x}", "old": "", "new": ""} for i in range(616)]
    source = exchange / "reader.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf8")
    monkeypatch.setattr(reader, "REVISION_PIN", lane.pin(source))
    items = sides(rows, ("old", "new"))
    lane.write(arm / "protocol.json", {"schema": {"required": list(lane.core.FEATURES)},
                                       "inputPin": reader.hash_ids(r["id"] for r in items)})
    protocol_pin = lane.pin(arm / "protocol.json")
    scores = arm / "rows.jsonl"
    scores.write_text("".join(json.dumps({"index": i, "id": r["id"], "binding": protocol_pin, "values": None})
                              + "\n" for i, r in enumerate(items)), encoding="utf8")
    panel = {"rows": len(items), "valid": 0, "rowsPin": lane.pin(scores), "protocolPin": protocol_pin}
    owner = {"job": "G62", "pid": 102, "createdTicks": 2000}
    lane.write(job / "owner.json", owner)
    lane.write(arm / "done.json", panel)
    lane.write(job / "done.json", {"arm": panel, "sourcePin": reader.REVISION_PIN, "owner": owner})
    dispatch = week / "week42/blocks/01/workstation_gpu"
    dispatch.mkdir(parents=True)
    lane.write(dispatch / "status.json", {"units": {"G62": {"state": "done", "exit": 0,
                                                              "nativeExited": True, "pid": 101}}})
    monkeypatch.setattr(word_table_g3_follow, "native_alive", lambda actual: actual == owner)
    with pytest.raises(ValueError, match="owner"):
        reader.return_revisions(week, 1)
    assert not (exchange / "G62-manifest.json").exists()
    monkeypatch.setattr(word_table_g3_follow, "native_alive", lambda actual: False)
    assert reader.return_revisions(week, 1)["rows"] == 1232


def test_event_composites_standardize_before_taking_the_maximum():
    rng = np.random.default_rng(33)
    y = rng.normal(size=(30, len(RATINGS))) * np.arange(1, len(RATINGS) + 1)
    y[0, RATINGS.index("self_control")] = np.nan
    z = columns(y)
    assert z.shape == (30, 24)
    assert np.isnan(z[0, -2])
    std = (y - np.nanmean(y, axis=0)) / np.nanstd(y, axis=0)
    known = dict(zip(RATINGS, std.T, strict=True))
    assert np.allclose(z[:, -1], known["other_responsblt"] - known["self_responsblt"])
    assert np.allclose(z[1:, -2], (np.maximum(known["self_control"], known["other_control"])
                       - known["chance_control"] - known["accept_conseq"] + known["effort"])[1:])


def test_source_calibration_preserves_the_sign_of_the_measured_coefficient():
    rng = np.random.default_rng(34)
    x = rng.normal(size=(100, 2))
    y = (-0.25 * x[:, 0] + 0.4 * x[:, 1] + rng.normal(size=100))[:, None]
    measured, settings = coefficients(y, x, ["score"], 0.8)
    assert measured["score"]["length"] < 0 and settings["PF_BL"] < 0
    assert settings["PF_N"] == 100
