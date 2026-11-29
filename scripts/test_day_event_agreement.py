import hashlib
import json

import numpy as np
import pytest
from day_cpu import differences
from day_event_agreement import core, decode
from day_event_agreement_check import compare, statistics
from rapid_responsibility import comparison


def test_unequal_cluster_sizes_missing_values_and_ties():
    a = np.array([1.0, 1, 4, 3, 4, 2, 2, 5, 3, 4])
    b = np.array([2.0, 1, 3, np.nan, 5, 2, 2, 4, 3, 1])
    who = np.array([0, 0, 1, 1, 2, 0, 3, 4, 4, 4])
    left, right = [fn(a, b, who, lambda: None) for fn in (comparison, compare)]
    assert not differences(left, right)
    assert right["paired"] == 9 and sum(map(sum, right["counts"])) == 9
    k, r = statistics(np.arange(5), np.arange(4, -1, -1), np.ones(5))
    assert abs(k) < 1e-12 and r == pytest.approx(-1)
    assert statistics(np.arange(5), np.arange(5), np.ones(5)) == (1, 1)


def test_rating_requires_original_id_bytes_and_answer():
    values = [1] * 8
    row = {
        "id": "event",
        "values": values,
        "response": json.dumps(dict.fromkeys(core.FEATURES, 1)),
    }
    raw = json.dumps([row]).encode()
    assert decode(raw, hashlib.sha256(raw).hexdigest(), "event") == values
    for expected, ident in (
        (hashlib.sha256(raw).hexdigest(), "other"),
        ("bad", "event"),
    ):
        with pytest.raises(ValueError):
            decode(raw, expected, ident)
    row["values"] = [2] * 8
    raw = json.dumps([row]).encode()
    with pytest.raises(ValueError):
        decode(raw, hashlib.sha256(raw).hexdigest(), "event")
