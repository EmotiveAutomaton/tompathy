"""TP251. Frozen speech benchmark of instructed intensity, independent of the internal-state gate."""

import hashlib
import os
import time
import zipfile
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_lock import seed
from r45_tp258_ext_dices import fit
from r45_tp259_bind import SPEECH, decode

HOST = "W"
NEEDS = ("TP259-bind",)
UNIT = "TP251"
REV = "4c66d4806a428f2e922ccfa1a962776e232d487b"
WEIGHT = "3bb273a6ace99408b50cfc81afdbb7ef2de02da2eab0234e18db608ce692fe51"
PARENT = "f38c22a612ef4a39480dfc029fd82f4d86545681d0661e8241e281fdbbc9e6cc"


def sample(members):
    pairs = {}
    for member in members:
        if not member.lower().endswith(".wav") or Path(member).name.startswith("._"):
            continue
        mode, kind, emotion, level, sentence, rep, actor = Path(member).stem.split("-")
        assert (mode, kind) == ("03", "01")
        if emotion == "01":
            assert level == "01"
            continue
        pair = pairs.setdefault((actor, emotion, sentence, rep), {})
        assert level in ("01", "02") and level not in pair
        pair[level] = member
    assert all(len(p) == 2 for p in pairs.values())
    groups = {key[0] for key in pairs}
    ix = {
        s: i
        for i, s in enumerate(sorted(groups, key=lambda s: seed(UNIT + ":opaque:" + s)))
    }
    return [
        (pair[lev], ix[key[0]], int(lev) - 1)
        for key, pair in sorted(
            pairs.items(), key=lambda x: seed(UNIT + ":pair:" + repr(x[0]))
        )
        for lev in ("01", "02")
    ]


def check_fit():
    y = np.arange(96) % 2
    g = np.arange(96) // 8
    z = np.zeros((len(y), 1))
    for k in np.unique(g):
        assert np.allclose(fit(z, g != k, y), 0, atol=1e-6)
        assert np.array_equal(fit(y[:, None], g != k, y) > 0, y[g == k])
    return {"planted": 96, "flat": 0.5}


def sound(x):
    from r45_voice import NAMES, acoustics

    # A single speaker and fixed sentences. No measured lexical or partner input.
    frames = [x[i : i + 4000] for i in range(0, len(x) - 3839, 4000)]
    if not frames or (len(x) - 3840) % 4000:
        frames.append(x[-3840:])
    cols = [acoustics(v.astype(float), 16000, [], 0.0) for v in frames]
    a = np.mean([[c[k] for k in NAMES] for c in cols], axis=0)
    assert a.shape == (26,) and np.all(a[22:] == 0)
    return a


def evaluate(x, g, y, check):
    assert x.shape == (1344, 794) and np.isfinite(x).all()
    assert (
        np.array_equal(g[::2], g[1::2]) and np.all(y[::2] == 0) and np.all(y[1::2] == 1)
    )
    assert np.all(np.bincount(g) == 56) and len(set(g)) == 24
    fields = ("sound26", "wavlm", "sound16", "combined")
    z = np.full((len(y), 4), np.nan)
    for k in range(24):
        check()
        for j, feat in enumerate((x[:, :26], x[:, 26:], x[:, :16], x)):
            z[g == k, j] = fit(feat, g != k, y)
    assert np.isfinite(z).all()
    loss = np.logaddexp(0, z) - y[:, None] * z
    indiv = np.array([loss[g == k].mean(0) for k in range(24)])
    draws = np.random.default_rng(seed(UNIT + ":actor")).integers(24, size=(2000, 24))
    sims = (indiv[:, [0]] - indiv)[draws].mean(1)
    table = {}
    for j, name in enumerate(fields):
        table[name] = {
            "loss": float(loss[:, j].mean()),
            "accuracy": float(((z[:, j] > 0) == y).mean()),
            "gain": float((loss[:, 0] - loss[:, j]).mean()),
            "bounds": np.quantile(sims[:, j], [0.025, 0.975]).tolist(),
        }
    return table, {"folds": g, "labels": y, "logits": z, "gains": sims}


def save(path, **v):
    if not path.exists():
        tmp = path.with_suffix(".partial")
        with tmp.open("wb") as f:
            np.savez(f, **v)
        tmp.replace(path)
    with np.load(path, allow_pickle=False) as a:
        assert all(np.array_equal(a[k], x) for k, x in v.items())


def run(w, root, check):
    import torch
    from scipy.signal import resample_poly
    from transformers import Wav2Vec2FeatureExtractor, WavLMModel

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    check()
    control = check_fit()
    parent = root / "results/TP259-bind.json"
    assert lane.pin(parent) == PARENT
    assert lane.read(parent)["result"]["ravdess"]["pin"] == SPEECH
    folder = Path(".local/models/wavlm-base-plus")
    info = lane.read(folder / "SOURCE.json")
    assert info["revision"] == REV and info["files"]["pytorch_model.bin"] == WEIGHT
    assert sorted(info["files"]) == [
        "README.md",
        "config.json",
        "preprocessor_config.json",
        "pytorch_model.bin",
    ]
    for f, h in info["files"].items():
        assert lane.pin(folder / f) == h
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    signature = hashlib.sha256(
        "".join(
            [
                lane.pin(Path(__file__)),
                PARENT,
                lane.pin(folder / "SOURCE.json"),
                *[
                    lane.pin(Path(__file__).with_name(f))
                    for f in (
                        "r45_voice.py",
                        "r45_tp259_bind.py",
                        "r45_tp258_ext_dices.py",
                    )
                ],
            ]
        ).encode()
    ).hexdigest()
    check()
    prep = Wav2Vec2FeatureExtractor.from_pretrained(folder, local_files_only=True)
    model, details = WavLMModel.from_pretrained(
        folder,
        local_files_only=True,
        trust_remote_code=False,
        weights_only=True,
        output_loading_info=True,
    )
    for k in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs"):
        if details.get(k):
            raise ValueError((k, details[k][:6]))
    model.cpu().eval()
    assert prep.sampling_rate == 16000

    @torch.inference_mode()
    def encode(x):
        signal = prep(x, sampling_rate=16000, return_tensors="pt")
        a = model(**signal).last_hidden_state[0].mean(0).cpu().numpy()
        assert np.isfinite(a).all() and a.shape == (768,)
        return a

    t = np.arange(16000) / 16000
    probe = np.sin(2 * np.pi * t * 185).astype(np.float32)
    rep = encode(probe)
    assert (
        np.array_equal(rep, encode(probe))
        and np.linalg.norm(rep - encode(probe**2)) > 1e-5
    )
    assert np.isfinite(sound(probe)).all()
    check()
    f = (
        Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
        / "open/ravdess-audio-validation/raw/Audio_Speech_Actors_01-24.zip"
    )
    assert lane.pin(f) == SPEECH
    batches = []
    mats = []
    start = time.perf_counter()
    seconds = 0.0
    with zipfile.ZipFile(f) as archive:
        rows = sample(archive.namelist())
        assert len(rows) == 1344
        for i in range(0, len(rows), 16):
            check()
            path = dest / f"audio-{i:04}.npz"
            if not path.exists():
                begin = time.perf_counter()
                values = []
                for key, _, _ in rows[i : i + 16]:
                    check()
                    rate, wave, _ = decode(archive.read(key))
                    x = resample_poly(wave, 16000, rate).astype(np.float32)
                    assert 3840 <= len(x) <= 160000
                    values.append(np.r_[sound(x), encode(x)])
                save(
                    path,
                    values=np.stack(values),
                    signature=signature,
                    index=i,
                    seconds=time.perf_counter() - begin,
                )
            with np.load(path, allow_pickle=False) as a:
                assert a["signature"].item() == signature and int(a["index"]) == i
                values = a["values"]
                assert values.shape == (16, 794) and np.isfinite(values).all()
                seconds += float(a["seconds"])
                if not i:
                    pilot = seconds
                mats.append(values)
            batches.append(lane.pin(path))
            lane.write(
                dest / "progress.json",
                {
                    "finished": i + 16,
                    "total": len(rows),
                    "pilot": pilot,
                    "seconds": seconds,
                    "elapsed": time.perf_counter() - start,
                },
            )
    x = np.vstack(mats)
    g = np.array([g for _, g, _ in rows])
    y = np.array([y for _, _, y in rows])
    perf, held = evaluate(x, g, y, check)
    save(dest / "held.npz", **held)
    return {
        "eligible": True,
        "engineering": True,
        "actors": 24,
        "n": len(rows),
        "pairs": len(rows) // 2,
        "draws": 2000,
        "fields": int((x[:, :26].std(0) > 1e-8).sum()),
        "controls": control,
        "repeatExact": True,
        "performance": perf,
        "weight": WEIGHT,
        "revision": REV,
        "source": SPEECH,
        "signature": signature,
        "seconds": seconds,
        "pilot": pilot,
        "heldPin": lane.pin(dest / "held.npz"),
        "batches": hashlib.sha256("".join(batches).encode()).hexdigest(),
    }
