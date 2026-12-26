"""Read only the pinned IDS release whose legacy ZIP stores wrapped 32-bit offsets."""

import hashlib
import io
import zipfile
from copy import copy

SHA = "fdce7c629b87130970fee22da286cbcaa3c10b66140e39af966675c3169bb06b"
LENGTH = 5_563_184_426
DIRECTORY = 5_562_907_069
SPAN = 1 << 32


def attest(path, check):
    if path.stat().st_size != LENGTH:
        raise ValueError("IDS size changed")
    h = hashlib.sha256()
    with path.open("rb") as f:
        for i, block in enumerate(iter(lambda: f.read(4 << 20), b"")):
            if i % 16 == 0:
                check()
            h.update(block)
    if h.hexdigest() != SHA:
        raise ValueError("IDS source changed")


def offsets(entries, directory, span=SPAN):
    """Unwrap in physical sequence. Maintain strict bounds for ZipFile's overlap check."""
    last = -1
    result = {}
    for original in entries:
        name = original.filename
        pos = original.header_offset % span
        if pos <= last:
            pos += span
        if (
            pos <= last
            or pos >= directory
            or name in result
            or original.flag_bits & 1
            or (last == -1 and pos != 0)
        ):
            raise zipfile.BadZipFile("IDS directory order or flags changed")
        result[name] = copy(original)
        result[name].header_offset = pos
        last = pos
    end = directory
    for info in reversed(result.values()):
        if info.header_offset + 30 + info.compress_size > end:
            raise zipfile.BadZipFile("Overlapping IDS payload")
        info._end_offset = end
        end = info.header_offset
    return result


def member_table(z):
    if z.start_dir != DIRECTORY or len(z.filelist) != 3140:
        raise zipfile.BadZipFile("Unexpected IDS inventory")
    return offsets(z.infolist(), z.start_dir)


def payload(z, info):
    # The standard library verifies the local name, bounds and decoded CRC.
    b = z.read(info)
    if len(b) != info.file_size or b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise ValueError("Unexpected IDS waveform")
    return b


def stereo(blob):
    """Only the two-channel 44.1 kHz WAVs in the verified IDS archive."""
    import numpy as np
    from scipy.io import wavfile

    if blob[:4] != b"RIFF" or blob[8:12] != b"WAVE":
        raise ValueError("Not a waveform")
    rate, raw = wavfile.read(io.BytesIO(blob))
    if rate != 44100 or raw.ndim != 2 or raw.shape[1] != 2 or len(raw) == 0:
        raise ValueError("Unexpected IDS layout")
    if raw.dtype == np.int16:
        raw = raw.astype(np.float32) / 32768.0
    elif raw.dtype != np.float32:
        raise ValueError("Unexpected IDS encoding")
    if not np.isfinite(raw).all():
        raise ValueError("Invalid stereo input")
    # Equal weights set before feature extraction. No selection by side or label.
    mono = raw[:, 0] * 0.5 + raw[:, 1] * 0.5
    if not np.any(mono):
        raise ValueError("Silent stereo mix")
    return rate, mono
