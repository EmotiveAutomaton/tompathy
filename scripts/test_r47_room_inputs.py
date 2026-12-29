import numpy as np
import pytest
import r47_room_inputs as src


def check():
    pass


def test_order_and_roles():
    rows = [
        ("A", "10", "client", "yes"),
        ("A", "2", "therapist", "ask"),
        ("B", "1", "client", "text"),
        ("A", "10", "client", "yes"),
    ]
    x, c = src.assemble(src.sessions(rows, check), [("user", "assistant")])
    assert x == [
        ("ask", "ask"),
        ("yes", "yes"),
        ("text", "text"),
        ("user", "assistant"),
    ]
    assert c["transcripts"] == 2 and c["rolePairs"] == 1 and c["allTurns"] == 3
    with pytest.raises(AssertionError):
        src.sessions([*rows, ("A", "10", "client", "no")], check)


def test_restored_keys_never_silently_reordered(tmp_path):
    path = tmp_path / "natural" / "test"
    path.mkdir(parents=True)
    cache = path / "inputs.npz"
    pairs = [("a", "z"), ("z", "qq")]
    np.savez(cache, indices=np.array([[0, 1], [1, 2]]), base=np.zeros((3, 384)))
    meta = {
        "inputs": src.lane.pin(cache),
        "ordered": src.natural.signature(["a", "z", "qq"], src.natural.CURRENT),
    }
    columns = []
    src.restore(tmp_path, "test", meta, pairs, lambda keys, v, _: columns.extend(keys))
    assert columns == ["a", "z", "qq"]
    with pytest.raises(AssertionError):
        src.restore(tmp_path, "test", meta, pairs[::-1], lambda *a: None)
