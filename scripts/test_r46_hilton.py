"""Synthetic recovery cases. No corpus, weights or GPU access."""

import io
import zipfile
from copy import copy

import numpy as np
import pytest
import r46_hilton as ids
from scipy.io import wavfile


def wave(array, rate=44100):
    buf = io.BytesIO()
    wavfile.write(buf, rate, array)
    return buf.getvalue()


@pytest.mark.parametrize("dtype", (np.int16, np.float32))
def test_stereo_has_equal_weights_without_overflow(dtype):
    samples = np.array([[32000, 31000], [-32768, -32768], [1, 2]], dtype=dtype)
    scale = 32768 if dtype == np.int16 else 1
    rate, mono = ids.stereo(wave(samples))
    assert rate == 44100
    np.testing.assert_array_equal(mono, samples.astype(float).mean(1) / scale)
    np.testing.assert_array_equal(mono, ids.stereo(wave(samples[:, ::-1]))[1])


def test_stereo_rejects_other_layouts_and_silence():
    for raw in (
        b"other",
        wave(np.ones(20, np.int16)),
        wave(np.ones((5, 2), np.int32)),
        wave(np.ones((5, 2), np.int16), 16000),
        wave(np.array([[np.inf, 1]], np.float32)),
        wave(np.array([[700, -700]], np.int16)),
    ):
        with pytest.raises(ValueError):
            ids.stereo(raw)


def test_offset_wrap_changes_only_copies_and_keeps_crc_checks():
    buf = io.BytesIO()
    blob = wave(np.ones((15, 2), np.int16))
    with zipfile.ZipFile(buf, "w") as z:
        for name in ("a.wav", "b.wav", "c.wav"):
            z.writestr(name, blob)
    with zipfile.ZipFile(buf) as z:
        entries = [copy(e) for e in z.infolist()]
        span = entries[2].header_offset - 7
        for e in entries:
            e.header_offset = span + e.header_offset % span
        new = ids.offsets(entries, z.start_dir, span)
        assert entries[0].header_offset == span
        assert [e.header_offset for e in new.values()] == [
            e.header_offset for e in z.infolist()
        ]
        assert all(ids.payload(z, e) == blob for e in new.values())
        new["b.wav"].CRC ^= 1
        with pytest.raises(zipfile.BadZipFile, match="CRC"):
            ids.payload(z, new["b.wav"])
        with pytest.raises(zipfile.BadZipFile):
            ids.offsets(entries, z.start_dir - 100, span)
        with pytest.raises(zipfile.BadZipFile):
            ids.offsets(entries[:1] * 2, z.start_dir, span)
