import hashlib

import numpy as np
import pytest
from day_story_order import lane, read_scores


def test_sentence_order_survives_shard_boundary(tmp_path):
    stories = [{"id": "x", "n": 99}, {"id": "y", "n": 3}]
    owners = np.repeat(["x", "y"], [99, 3])
    pos = np.r_[np.arange(99), np.arange(3)]
    ids = [
        hashlib.sha256(f"{s}:{j}".encode()).hexdigest()
        for s, j in zip(owners, pos, strict=True)
    ]
    (tmp_path / "frozen").mkdir()
    pins = {}
    values = np.arange(1020).reshape(102, 10) / 1020
    for i in (0, 100):
        name = f"frozen/from-{i:06d}.npz"
        rows = slice(i, i + 100)
        np.savez(
            tmp_path / name,
            id=ids[rows],
            story=owners[rows],
            position=pos[rows],
            ten=values[rows],
        )
        pins[name] = lane.pin(tmp_path / name)
    result, digest = read_scores(tmp_path, stories, pins, lambda: None)
    np.testing.assert_array_equal(result, values[:, [0, 5, 6, 4]])
    assert digest == hashlib.sha256(b"".join(bytes.fromhex(x) for x in ids)).hexdigest()
    with pytest.raises(ValueError, match="order"):
        read_scores(
            tmp_path, [{"id": "x", "n": 100}, {"id": "y", "n": 2}], pins, lambda: None
        )
