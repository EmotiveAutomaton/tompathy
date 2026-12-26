"""The local archive validator checks layouts without ever opening an outcome column."""

import io
import zipfile

import pytest
from r46_vocal_source import audit_directory


def test_directory_bounds_stereo_by_actual_frame_size():
    data = io.BytesIO()
    row = {
        "member": "synthetic.wav",
        "speaker_token": "opaque",
        "format": "PCM",
        "bits": 16,
        "channels": 2,
        "frames": 9,
        "rate_hz": 48000,
        "bytes": 80,
        "sha256": "0" * 64,
    }
    with zipfile.ZipFile(data, "w") as z:
        z.writestr(row["member"], bytes(row["bytes"]))
    with zipfile.ZipFile(data) as z:
        with pytest.raises(ValueError):
            audit_directory([row], z)
        assert audit_directory([row], z, channels=(1, 2))["records"] == 1
        for change in (
            {"frames": 10},
            {"bits": 32},
            {"channels": 3},
            {"speaker_token": ""},
            {"member": "../synthetic.wav"},
        ):
            with pytest.raises(ValueError):
                audit_directory([{**row, **change}], z, channels=(1, 2))
