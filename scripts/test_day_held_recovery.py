import hashlib

import numpy as np
import pytest
from day_held_recovery import reserve_pending_reload, restore_pair


def test_copied_pair_is_complete_and_byte_exact(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    old.mkdir()
    new.mkdir()
    names = ["a-trained-0000.npz", "b-trained-0000.npz"]
    for name in names:
        np.savez_compressed(old / name, stats=np.ones((101, 2, 23)), corr=np.eye(19))
    pins = {n: hashlib.sha256((old / n).read_bytes()).hexdigest() for n in names}
    restore_pair(old, new, names, pins, True)
    assert all((old / n).read_bytes() == (new / n).read_bytes() for n in names)
    pins[names[1]] = "changed"
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(ValueError, match="bytes changed"):
        restore_pair(old, empty, names, pins, True)
    assert not list(empty.iterdir())


def test_reload_reserved_only_during_floor_wait(tmp_path):
    journal = tmp_path / "memory.jsonl"
    journal.write_text('{"state":"pause","residentGiB":5.5}\n')
    cap = {"eligible": True, "headroom": {"commitGiB": 15}, "requiredGiB": 14}
    reserve_pending_reload(cap, journal)
    assert not cap["eligible"] and cap["requiredWithReloadGiB"] == 19.5
    journal.write_text('{"state":"resume","residentGiB":5.5}\n')
    cap["eligible"] = True
    reserve_pending_reload(cap, journal)
    assert cap["eligible"]
