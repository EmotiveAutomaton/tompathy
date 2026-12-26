"""Outcome-free WAV feature preparation. No participant attributes, ratings, folds or display admission."""

import hashlib
import math
import time
import zipfile
from pathlib import Path

import numpy as np
import r46_hilton as hilton
import word_table_lane as lane
from r45_tp251 import REV, WEIGHT, save
from r45_tp259_bind import INDEX, decode, read_file
from r46_bind import checked_file, data

PREFIX = "8e9384c0214c4a7954810bc31b92c22ec72c810396cb34f779f163d3d9e9654f"


def preserved(root):
    """Allow only the independently verified W05 prefix from before the ZIP error."""
    path = root / "w05-prefix.json"
    if not path.exists():
        return None
    assert lane.pin(path) == PREFIX
    a = lane.read(path)
    d = root / a["block"]
    for file, key in (
        ("failed.json", "failedPin"),
        ("released.json", "releasePin"),
        ("plan.json", "plan"),
    ):
        assert lane.pin(d / file) == a[key]
    assert lane.read(d / "failed.json") == {
        "unit": "TP270-extract",
        "error": "BadZipFile",
    }
    assert a["operator"] == lane.pin(d / "snapshot/r46_audio.py")
    assert a["model"] == WEIGHT and a["rows"] == 9856
    return {k: a[k] for k in ("rows", "chain", "operator", "plan", "block")}


def operator_at(op, prefix, i):
    return prefix["operator"] if prefix and i < prefix["rows"] else op


def reduce_states(states):
    assert len(states) == 13
    z = np.asarray(states, dtype=np.float32)
    assert (
        z.ndim == 3 and z.shape[-1] == 768 and z.shape[1] >= 2 and np.isfinite(z).all()
    )
    mid = z.shape[1] // 2
    return np.stack(
        [z.mean(1), z.std(1), z[:, mid:].mean(1) - z[:, :mid].mean(1)], axis=1
    )


def pcm(member, blob, *, ids=False):
    from scipy.signal import resample_poly

    if (
        Path(member).suffix.lower() != ".wav"
        or blob[:4] != b"RIFF"
        or blob[8:12] != b"WAVE"
    ):
        raise ValueError("Unsupported audio container")
    if ids:
        rate, x = hilton.stereo(blob)
    else:
        rate, x, _ = decode(blob)
    if rate != 16000:
        d = math.gcd(rate, 16000)
        x = resample_poly(x, 16000 // d, rate // d)
    assert x.ndim == 1 and np.isfinite(x).all()
    return x


def streams(w, check, *, verify_ids=False):
    for tag, slug, file in (
        ("crema", "crema-d-wav-multimodal", "AudioWAV.zip"),
        ("speech", "ravdess-audio-validation", "Audio_Speech_Actors_01-24.zip"),
        ("song", "ravdess-audio-validation", "Audio_Song_Actors_01-24.zip"),
        ("care", "hilton-moser-vocalizations", "IDS-corpus-raw.zip"),
    ):
        check()
        f = checked_file(slug, file) if tag != "care" else data() / slug / "raw" / file
        if tag == "care" and verify_ids:
            hilton.attest(f, check)
        with zipfile.ZipFile(f) as z:
            members = sorted(
                t
                for t in z.namelist()
                if t.lower().endswith(".wav") and not Path(t).name.startswith(".")
            )
            if tag == "care":
                stems = {Path(n).stem for n in members}
                members = [
                    n
                    for n in members
                    if Path(n).stem[-1] in "BD"
                    and all(Path(n).stem[:-1] + v in stems for v in "BD")
                ]
                assert len(members) == 808
                infos = hilton.member_table(z)
                for name in members:
                    yield (
                        tag,
                        name,
                        lambda entry=infos[name], z=z: hilton.payload(z, entry),
                    )
                continue
            for name in members:
                yield tag, name, lambda name=name, z=z: z.read(name)
    p = w.parent / "r44/dec22a/speech-index.json"
    assert lane.pin(p) == INDEX
    for row in lane.read(p):
        f = row["files"]["audio"]
        yield "seamless", f["path"], lambda f=f: read_file(data().parent, f)


def extract(w, root, check):
    import torch
    from r45_voice import NAMES, acoustics
    from transformers import Wav2Vec2FeatureExtractor, WavLMModel

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    folder = w.parent / "models/wavlm-base-plus"
    src = lane.read(folder / "SOURCE.json")
    assert src["revision"] == REV and src["files"]["pytorch_model.bin"] == WEIGHT
    for name, h in src["files"].items():
        assert lane.pin(folder / name) == h
    prep = Wav2Vec2FeatureExtractor.from_pretrained(folder, local_files_only=True)
    model, info = WavLMModel.from_pretrained(
        folder,
        local_files_only=True,
        trust_remote_code=False,
        weights_only=True,
        output_loading_info=True,
    )
    assert not any(
        info.get(k)
        for k in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")
    )
    model.cpu().eval()

    @torch.inference_mode()
    def score(x):
        blocks = []
        for j in range(0, len(x), 8 * 16000):
            check()
            a = x[j : j + 8 * 16000]
            if len(a) < 800:
                a = np.pad(a, (0, 800 - len(a)))
            raw = model(
                **prep(a, sampling_rate=16000, return_tensors="pt"),
                output_hidden_states=True,
            )
            blocks.append(torch.stack(raw.hidden_states)[:, 0].numpy())
        return reduce_states(np.concatenate(blocks, axis=1))

    tone = np.sin(np.arange(16000) * np.pi / 40).astype("f")
    assert np.array_equal(score(tone), score(tone))
    op = lane.pin(Path(__file__))
    prefix = preserved(root)
    path = root / "wave13"
    path.mkdir(exist_ok=True)
    pins = []
    count = {}
    started = time.monotonic()
    for i, (slug, name, get) in enumerate(streams(w, check, verify_ids=True)):
        check()
        dst = path / f"{i:05d}.npz"
        original = operator_at(op, prefix, i)
        sig = hashlib.sha256((original + WEIGHT + slug + name).encode()).hexdigest()
        if prefix and i < prefix["rows"] and not dst.is_file():
            raise ValueError("Missing preserved waveform artifact")
        if not dst.exists():
            payload = get()
            x = pcm(name, payload, ids=slug == "care")
            z = score(x)
            frames = []
            for j in range(0, len(x) - 3839, 4000):
                row = acoustics(x[j : j + 4000].astype(float), 16000, [], 0.0)
                frames.append([row[k] for k in NAMES])
            if not frames:
                row = acoustics(
                    np.pad(x, (0, max(0, 4000 - len(x)))).astype(float), 16000, [], 0.0
                )
                frames.append([row[k] for k in NAMES])
            save(
                dst,
                signal=z,
                acoustic=np.array(frames, dtype="f"),
                signature=sig,
                source=hashlib.sha256(payload).hexdigest(),
            )
        with np.load(dst, allow_pickle=False) as file:
            assert (
                file["signature"].item() == sig
                and file["signal"].shape == (13, 3, 768)
                and file["acoustic"].shape[1] == 26
            )
            assert (
                np.isfinite(file["signal"]).all()
                and np.isfinite(file["acoustic"]).all()
            )
        count[slug] = count.get(slug, 0) + 1
        pins.append(lane.pin(dst))
        if prefix and i + 1 <= prefix["rows"]:
            if i + 1 == prefix["rows"]:
                assert (
                    hashlib.sha256("".join(pins).encode()).hexdigest()
                    == prefix["chain"]
                )
            continue
        if i % 10 == 0 or i + 1 == 12316:
            lane.write(
                path / "progress.json",
                {"done": i + 1, "elapsed": time.monotonic() - started, "counts": count},
            )
    assert count == {
        "crema": 7404,
        "speech": 1440,
        "song": 1012,
        "care": 808,
        "seamless": 1652,
    }
    return {
        "eligible": True,
        "counts": count,
        "artifact": hashlib.sha256("".join(pins).encode()).hexdigest(),
        "model": WEIGHT,
        "features": [13, 3, 768],
        "labels": False,
        "operator": op,
        "prefix": prefix,
        "idsArchive": hilton.SHA,
        "idsReader": lane.pin(Path(hilton.__file__)),
    }
