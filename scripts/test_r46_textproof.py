"""Small generated evidence fixtures for the ledger checks. No real data or fits."""

import hashlib
import json

import numpy as np
import pytest
from r46_textproof import ARMS, bank, digest, forecast


def test_fixed_forecast_and_group_ownership():
    f = np.arange(20) % 5
    data = {
        "y": np.tile([0.0, 1.0], 10),
        "folds": f,
        "groups": f.astype(str),
        "logits": np.zeros((20, 7)),
    }
    row = {
        "n": 20,
        "groups": 5,
        "folds": [4] * 5,
        "arms": ARMS,
        "nats": [np.log(2)] * 7,
        "gain": np.zeros((7, 3)),
        "ece": np.zeros(7),
    }
    forecast(data, row)
    data["logits"][2, 1] = 2
    with pytest.raises(AssertionError):
        forecast(data, row)
    data["logits"][2, 1] = 0
    data["groups"][1] = "0"
    with pytest.raises(AssertionError):
        forecast(data, row)


def test_chunk_chain_and_need_reuse(tmp_path):
    a = np.eye(384, dtype="f")
    np.savez(
        tmp_path / "inputs.npz",
        base=a[:42],
        glass=np.ones((42, 38)),
        directions=a[:5],
        indices=np.array([[0, 1], [2, 3]]),
        signature="fixture",
    )
    pins = {}
    for part in ("base", "worry"):
        h = hashlib.sha256()
        for i in [0, 32]:
            file = tmp_path / f"{part}-{i:06}.npz"
            np.savez(file, x=a[i : min(i + 32, 42)], signature="fixture")
            h.update(digest(file).encode())
        pins[part] = h.hexdigest()
    pins["need"] = pins["base"]
    meta = {
        "pins": pins,
        "features": digest(tmp_path / "inputs.npz"),
        "signature": "fixture",
        "strings": 42,
    }
    (tmp_path / "features.json").write_text(json.dumps(meta))
    assert bank(tmp_path, meta) == 4
    np.savez(tmp_path / "worry-000032.npz", x=a[:10], signature="fixture")
    with pytest.raises(AssertionError):
        bank(tmp_path, meta)
