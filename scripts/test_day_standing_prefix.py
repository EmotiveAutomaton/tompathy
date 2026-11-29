import hashlib
import json

import numpy as np
import pytest
from day_cpu import differences
from day_standing_extension import tail
from day_standing_prefix_check import agreement, direct
from rapid_pride_agency import compare
from rapid_standing_agreement import table


def test_new_source_starts_inside_an_original_batch(tmp_path):
    ids = list("abcde")
    value = {"whose": "own", "standing": "rose", "earned": "yes", "known": "yes"}
    hashes = {}
    for start in (0, 4):
        rows = [
            {"id": i, "values": value, "response": json.dumps(value)}
            for i in ids[start : start + 4]
        ]
        p = tmp_path / f"from-{start:06d}.json"
        p.write_text(json.dumps(rows))
        hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    a = tail(tmp_path, hashes, str, 4, 2, 5, ids, lambda: None)
    np.testing.assert_array_equal(a, np.zeros((3, 4)))
    with pytest.raises(ValueError, match="ordinal"):
        tail(tmp_path, hashes, str, 4, 2, 5, ids[::-1], lambda: None)


def test_missing_and_disagreement_counts():
    a = np.array([0, 0, 1, 1, -1, -1, 1])
    b = np.array([0, 1, 0, 1, -1, 1, -1])
    people = np.array(["A", "A", "B", "C", "D", "B", "C"])
    levels = ["fell", "rose"]
    result = agreement(a, b, people, levels, lambda: None)
    assert result["value"] == 0 and result["contingency"] == [[1, 1], [1, 1]]
    assert (result["BOnly"], result["WOnly"], result["bothMissing"]) == (1, 1, 1)
    assert not differences(result, table(a, b, people, levels, lambda: None))
    empty = agreement(a[:1], b[:1], people[:1], levels, lambda: None)
    assert (
        empty["value"] is None
        and empty["interval"] is None
        and empty["CW"] == "not used"
    )


def test_shared_writer_graded_agency_and_cw():
    rng = np.random.default_rng(42)
    groups = np.repeat(np.arange(3), 60)
    writers = np.tile(np.arange(30), 6)
    words = np.full(180, "proud")
    values = rng.normal(0, 0.1, 180) + (2 - groups) * 0.5
    ref = compare(values, words, writers, groups, "weak", lambda: None)
    alt = direct(values, words, writers, groups, "weak", lambda: None)
    assert not differences(ref, alt)
    assert alt["proud"]["pairs"]["own-other"]["difference"]["value"] == pytest.approx(
        1, abs=0.06
    )
    counts = direct(values, words, writers, groups, "not used", lambda: None)["proud"]
    assert counts["counts"]["own"] == 60 and set(counts["pairs"]["own-other"]) == {
        "reason"
    }
