import hashlib
import json

import numpy as np
import pytest
from day_cpu import differences
from day_g16_coverage import answers
from day_need_agreement import calculate_bw
from day_need_agreement_check import verify_bw
from day_need_bw import paired


def test_reader_order_and_invalid_answers(tmp_path):
    folder = tmp_path / "W"
    folder.mkdir()
    value = {"need": "competence", "change": "loss"}
    rows = [
        {"id": "a", "response": json.dumps(value), "values": value},
        {"id": "b", "response": "bad", "values": None},
    ]
    hashes = {}
    for i, row in enumerate(rows):
        path = folder / f"from-{i:06d}.json"
        path.write_text(json.dumps([row]))
        hashes["W/" + path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    h = hashlib.sha256(b"a\nb").hexdigest()
    np.testing.assert_array_equal(answers(tmp_path, hashes, h, 2), [[0, 0], [-1, -1]])
    with pytest.raises(ValueError, match="report order"):
        answers(tmp_path, hashes, hashlib.sha256(b"b\na").hexdigest(), 2)
    rows[0]["values"] = None
    path = folder / "from-000000.json"
    path.write_text(json.dumps(rows[:1]))
    hashes["W/" + path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="interpretation"):
        answers(tmp_path, hashes, h, 2)


def test_bw_pair_keeps_joint_denominator_and_missingness():
    left = np.array([[0, 0], [1, 1], [-1, -1], [2, 2], [1, 1]])
    right = np.array([[0, 0], [1, 1], [1, 0], [-1, -1], [1, 0]])
    people = np.array([0, 1, 1, 2, 2])
    a, b = [
        paired(left, right, people, fn, lambda: None)
        for fn in (calculate_bw, verify_bw)
    ]
    assert not differences(a, b)
    assert (a["reports"], a["BValid"], a["WValid"], a["paired"]) == (5, 4, 4, 3)
    assert a["need"]["kappa"]["value"] == 1
    assert a["change"]["tier"] == "descriptive"
    none = paired(left, np.full_like(right, -1), people, calculate_bw, lambda: None)
    assert none["need"]["kappa"]["value"] is None
