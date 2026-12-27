"""Artificial inputs and local configuration only. No model load."""

import json

import pytest
import r46_gpu as g
import r46_small as small


def test_match_assignment_without_disclosing_any_reference():
    row = {"text": "A line\nand another.", "ref": ["hidden one", "hidden two"]}
    views = small.requests(71, 268, row, False)
    assert list(views) == g.shuffled(g.TURN, "Q105:71")
    assert views["branch"][0] == views["single"][0]
    assert views["branch"][1] != views["single"][1]
    assert all("hidden" not in text and g.COMMON in text for text, _ in views.values())
    alt = small.requests(71, 268, row, True)
    assert alt["branch"][0] != views["branch"][0]
    assert alt["branch"][1] == views["branch"][1]
    assert alt["wall"] == views["wall"]
    assert set(small.requests(71, 269, row, False)) == set(g.SAFE)


def test_context_is_an_all_candidate_check():
    lengths = dict.fromkeys(g.SAFE, 8192 - 340)
    assert small.fits(lengths, 269, "smol")
    lengths["ac"] += 1
    assert not small.fits(lengths, 269, "smol")
    assert small.fits(lengths, 269, "qwen")
    del lengths["nanny"]
    with pytest.raises(ValueError):
        small.fits(lengths, 269, "qwen")


def test_pins_reject_added_or_replaced_files(tmp_path, monkeypatch):
    p = tmp_path / "qwen"
    p.mkdir()
    spec = small.MODELS["qwen"]
    cfg = {"architectures": [spec[3]], "max_position_embeddings": spec[4]}
    for name in small.FILES:
        (p / name).write_bytes(json.dumps(cfg).encode())
    files = {
        name: small.hashlib.sha256((p / name).read_bytes()).hexdigest()
        for name in small.FILES
    }
    info = {"model": spec[0], "revision": spec[1], "files": files}
    (p / "manifest.json").write_text(json.dumps(info))
    pin = g.h(info)
    monkeypatch.setitem(small.MODELS, "qwen", (*spec[:2], pin, *spec[3:]))
    assert small.verified(tmp_path.resolve(), "qwen", lambda: None) == pin
    (p / "model.safetensors").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed"):
        small.verified(tmp_path.resolve(), "qwen", lambda: None)
    (p / "remote.py").write_text("unused")
    with pytest.raises(ValueError, match="inventory"):
        small.verified(tmp_path.resolve(), "qwen", lambda: None)
