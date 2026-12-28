"""TP273. Local, offline spectral and WavLM geometry only. No outcome access."""

import hashlib
import io
import math
import os
import time
import wave
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_tp251 import REV, WEIGHT, save
from r46_archive import SLOTS, checked, indexed
from r46_audio import reduce_states
from r46_vocal_source import audit_directory, projected

UNIT = "TP273-emogator-wavlm"
SHAPE = (13, 3, 768)
DESIGN = Path("docs/exchange/r46/dec26a/VOCAL_EXTENSION.md")


def dim(x, speaker, *, standardize=False):
    """Participation ratio of the equally weighted within-speaker covariances."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 2 or len(x) != len(speaker) or not np.isfinite(x).all():
        raise ValueError("Invalid measurement matrix")
    _, ix, count = np.unique(speaker, return_inverse=True, return_counts=True)
    valid = count[ix] >= 2
    n = int((count >= 2).sum())
    if n == 0:
        raise ValueError("No repeated groups")
    x = x[valid]
    ix = ix[valid]
    means = np.zeros((len(count), x.shape[1]))
    np.add.at(means, ix, x)
    means /= count[:, None]
    x -= means[ix]
    x /= np.sqrt(count[ix, None] * n)
    cov = x.T @ x
    diag = cov.diagonal()
    keep = diag > 0
    if not keep.any():
        raise ValueError("No within-group variation")
    if standardize:
        scale = np.sqrt(diag[keep])
        cov = cov[np.ix_(keep, keep)] / np.outer(scale, scale)
    value = np.trace(cov) ** 2 / np.square(cov).sum()
    if not 1 - 1e-8 <= value <= int(keep.sum()) + 1e-8:
        raise ValueError("Invalid covariance spectrum")
    return {
        "dimension": float(value),
        "zero": int((~keep).sum()),
        "groups": n,
        "used": len(x),
    }


def manifest(base, proof):
    slot = proof["slot"]
    assert slot in ("A2", "C3", "C3b") and proof["stagedPin"] is None
    folder = base / "open" / SLOTS[slot]
    src = folder / "v2" if slot == "A2" else folder
    assert src.resolve(strict=True) == src and folder.name == proof["slug"]
    ready, h = indexed(src / "READY.json")
    assert h == proof["sourcePin"] and ready["scientific_admission"] is False
    release, h = indexed(checked(base, ready["documents"]["MANIFEST.json"], scope=src))
    assert h == proof["manifestPin"]

    def member(filename):
        expected = (folder / "raw" / filename).relative_to(base).as_posix()
        (row,) = [i for i in release["files"] if i["path"] == expected]
        return checked(base, row, scope=folder / "raw")

    return member


def projection(member, intake):
    with np.load(member("features_v2_spectral16.npz"), allow_pickle=False) as a:
        x, g, names = a["features"], a["speaker_token"], a["feature_names"].tolist()
    assert x.shape == (intake["rows"], intake["fields"]) and len(x) == len(g)
    assert len(np.unique(g)) == intake["speakers"] and not np.isinf(x).any()
    missing = {f: int(v) for f, v in zip(names, np.isnan(x).sum(0), strict=True) if v}
    assert missing == intake["missing"]
    valid = np.isfinite(x).all(1)
    return {
        "rows": len(x),
        "missing": missing,
        "incomplete": int((~valid).sum()),
        "geometry": dim(x[valid], g[valid], standardize=True),
    }


def decode(blob, row):
    """Validate raw PCM without using any speaker or condition in the feature key."""
    if (
        len(blob) != row["bytes"]
        or hashlib.sha256(blob).hexdigest() != row["sha256"]
        or blob[:4] != b"RIFF"
        or blob[8:12] != b"WAVE"
    ):
        raise ValueError("Bad WAV hash or container")
    with wave.open(io.BytesIO(blob), "rb") as f:
        ch, width, hz, frames, codec, _ = f.getparams()
        if (
            (ch, width * 8, hz, frames, codec)
            != (row["channels"], row["bits"], row["rate_hz"], row["frames"], "NONE")
            or width != 2
            or ch not in (1, 2)
            or hz not in (44100, 48000)
            or frames < 1
        ):
            raise ValueError("Unsupported WAV header")
        raw = f.readframes(frames)
    if len(raw) != frames * width * ch:
        raise ValueError("Short PCM")
    digest = hashlib.sha256(f"pcm16:{hz}:{ch}:".encode() + raw).hexdigest()
    x = np.frombuffer(raw, dtype="<i2").reshape(-1, ch).astype("f").mean(1) / 32768
    if np.ptp(x) == 0:
        raise ValueError("Silent or cancelled channels")
    from scipy.signal import resample_poly

    d = math.gcd(16000, hz)
    return digest, resample_poly(x, 16000 // d, hz // d)


def signature(key, op):
    return hashlib.sha256((key + op + WEIGHT).encode()).hexdigest()


def load_state(dst, key, op):
    with np.load(dst, allow_pickle=False) as f:
        if set(f.files) != {"signal", "signature"} or f[
            "signature"
        ].item() != signature(key, op):
            raise ValueError("Wrong waveform or frozen model")
        z = f["signal"]
    if z.shape != SHAPE or not np.isfinite(z).all():
        raise ValueError("Invalid hidden states")
    return z[:, 0]


def cached(dst, key, op, x, score):
    if not dst.exists():
        z = score(x)
        if z.shape != SHAPE or not np.isfinite(z).all():
            raise ValueError("Invalid extraction")
        save(dst, signal=z, signature=signature(key, op))
    return load_state(dst, key, op)


def separate(keys, expected):
    counts = Counter(keys)
    if len(keys) - len(counts) != expected:
        raise ValueError("PCM repeat count differs from intake")
    return np.array([counts[k] == 1 for k in keys])


def model_cpu(w, check):
    import torch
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
    return score


def analyze(slot, member, intake, directory, op, score, check, progress):
    rows = projected(member("wav_manifest.csv"))
    path = member("waveforms.zip")
    speakers = np.array([r["speaker_token"] for r in rows])
    keys = []
    note = []
    means = np.empty((len(rows), 13, 768), dtype="f")
    with zipfile.ZipFile(path) as z:
        summary = audit_directory(rows, z, channels=(1,) if slot == "C3" else (1, 2))
        assert all(intake[k] == v for k, v in summary.items())
        for i, row in enumerate(rows):
            check()
            key, x = decode(z.read(row["member"]), row)
            dst = directory / (key + ".npz")
            means[i] = cached(dst, key, op, x, score)
            keys.append(key)
            note.append([row["sha256"], key, lane.pin(dst)])
            if (i + 1) % 20 == 0 or i + 1 == len(rows):
                progress(i + 1)
    keep = separate(keys, intake["schemaRepeatCount"])
    layers = []
    for j in range(13):
        check()
        layers.append(dim(means[keep, j], speakers[keep]))
    log = directory / (slot + ".json")
    if log.exists():
        assert lane.read(log) == note
    else:
        lane.write(log, note)
    return {
        "rows": len(rows),
        "excludedRepeats": int((~keep).sum()),
        "layers": layers,
        "index": lane.pin(log),
        "archive": intake["archivePin"],
    }


def run(w, root, check, prior):
    if os.name != "nt" or os.environ.get("CUDA_VISIBLE_DEVICES") != "-1":
        raise RuntimeError("Workstation CPU required")
    frozen = Path(__file__).resolve().parent
    plan = lane.read(frozen.parent / "plan.json")
    binding = plan["vocal"]
    assert plan["units"] == [UNIT] and binding["rules"] == lane.pin(DESIGN)
    assert binding["source"] == lane.pin(root / "tp273-plan.json")
    request = lane.read(root / "tp273-plan.json")
    assert request["rules"] == binding["rules"] and request["unit"] == UNIT
    for study, digest in request["dependencies"].items():
        assert digest == lane.pin(root / "results" / (study + ".json"))
    parent = prior("TP270-extract")
    assert parent["eligible"] and parent["model"] == WEIGHT and not parent["labels"]
    assert parent["operator"] == lane.pin(frozen / "r46_audio.py")
    op = hashlib.sha256(
        "".join(
            lane.pin(frozen / name)
            for name in (
                "r46_vocal.py",
                "r46_vocal_source.py",
                "r46_audio.py",
                "r45_tp251.py",
            )
        ).encode()
    ).hexdigest()
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]).resolve(strict=True)
    directory = root / "tp273-wave13"
    directory.mkdir(exist_ok=True)
    tick = time.monotonic()
    done = 0

    def progress(n):
        lane.write(
            frozen.parent / "vocal-progress.json",
            {"done": done + n, "elapsed": time.monotonic() - tick},
        )

    def inputs(k):
        info = request["inputs"][k]
        assert (
            info["proof"]["slot"] == k
            and info["intake"]["sourcePin"] == info["proof"]["sourcePin"]
        )
        return manifest(base, info["proof"]), info["intake"]

    check()
    progress(0)
    tab = projection(*inputs("A2"))
    check()
    infer = model_cpu(w, check)
    out = {}
    for slot in ("C3", "C3b"):
        check()
        out[slot] = analyze(slot, *inputs(slot), directory, op, infer, check, progress)
        done += out[slot]["rows"]
    progress(0)
    return {
        "localOnly": True,
        "primary": False,
        "labels": False,
        "eligible": False,
        "descriptive": True,
        "rules": binding["rules"],
        "source": binding["source"],
        "operator": op,
        "model": WEIGHT,
        "projection": tab,
        "wave": out,
    }
