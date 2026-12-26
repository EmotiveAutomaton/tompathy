"""Local-only, per-part frozen TP271 encodings. Strictly pin every head and cache block."""

import hashlib
import os
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_bind import old
from scipy.special import expit

REG = "22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9"
Q21 = "574e724abfdeafbe0ce067a495f21142cc0a557f9a560a1cf796ae816f1e8695"
APP = "c5167c61acbbb774dd6c2eb046d462b4c2187c7c5076c569140491eb6faf8874"
ANCHORS = (
    "We need each other's help to succeed.",
    "We can each succeed independently.",
    "One person makes the decisions and the other must comply.",
    "We have equal standing and power.",
    "Our goals clash and only one of us can win.",
    "We share a goal and want the same result.",
    "We can check immediately whether the result is right.",
    "We have no way to tell whether the result is right.",
    "Either person can leave without any penalty.",
    "Neither person is allowed to leave.",
)


def pins(w, root, host, check):
    if host == "B":
        import week_spark as fit

        home, folder, q = fit.ROOT, fit.MODELS, fit.ROOT / "jobs/Q21"
        encoders = {key: folder / key for key in ("base", "need", "worry")}
        f = old(root) / "258-appraisal.npz"
        assert lane.pin(f) == APP
        with np.load(f, allow_pickle=False) as z:
            ctr, coef, bias = (z[k] for k in ("center", "coef", "offset"))
    else:
        assert host == "W"
        home = w.parent / "week-20261122"
        folder = home / "TP58-candidate-b/payload/models"
        # TP58 ships the heads and a compact runtime. The full encoder
        # inventories in week_register.py are still available on this host.
        encoders = {
            "base": w.parent / "readers/models/minilm",
            "need": w.parent / "nine-channel/c0-b/rp-need-1/encoder",
            "worry": w.parent / "trigger/export-worry-a/rp-worry-1/encoder",
        }
        q = home / "verified-Q21-574e724abfde"
        a = lane.read(old(root) / "tp266-param-return.json")
        assert a["noRows"] and a["source"] == APP and a["bytes"] == 28096
        parts = []
        for name in ["center.npy", "coef.npy", "offset.npy"]:
            f = old(root) / "tp266-appraisal" / name
            assert lane.pin(f) == a["files"][name][1]
            parts.append(np.load(f, allow_pickle=False))
        ctr, coef, bias = parts
    assert coef.shape == (384, 8)
    assert (
        lane.pin(home / "registration.json") == REG
        and lane.pin(q / "receipt.json") == Q21
    )
    assert (
        lane.pin(q / "pride.npz")
        == lane.read(q / "receipt.json")["outputs"]["pride.npz"]
    )
    files = lane.read(home / "registration.json")["models"]
    for name in ("base", "need", "worry"):
        assert name + "/model.safetensors" in files
    for k, h in files.items():
        if k.startswith(("base/", "need/", "worry/")) or k in (
            "worry.npz",
            "tags.npz",
            "channels.npz",
        ):
            check()
            key, _, rel = k.partition("/")
            path = encoders[key] / rel if key in encoders else folder / k
            assert lane.pin(path) == h
    assert all(k in files for k in ("worry.npz", "tags.npz", "channels.npz"))
    with np.load(q / "pride.npz", allow_pickle=False) as z:
        pride = z["theta"].ravel()
    with np.load(folder / "channels.npz", allow_pickle=False) as z:
        active, p, constants = (z[k] for k in ("active", "parameters", "constants"))

    def channels(x):
        c = np.tile(constants, (len(x), 1))
        c[:, active] = expit(x @ p[:-1] + p[-1])
        return np.column_stack(
            (c, expit(x @ pride[:-1] + pride[-1]), (x - ctr) @ coef + bias)
        )

    return folder, encoders, files, channels


def batchwrite(dest, **kwargs):
    tmp = dest.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez(f, **kwargs)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(dest)


def encode(w, root, host, name, rows, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    t = time.monotonic()
    folder, encoders, files, channels = pins(w, root, host, check)
    vocab = dict.fromkeys([*ANCHORS, *[s for row in rows for s in row]])
    texts = sorted(vocab, key=len)
    lookup = {text: i for i, text in enumerate(texts)}
    indices = np.asarray([[lookup[s] for s in row] for row in rows])
    dest = root / "glass" / name
    dest.mkdir(exist_ok=True, parents=True)
    stamp = hashlib.sha256((lane.pin(Path(__file__)) + REG + Q21 + APP).encode())
    for s in texts:
        stamp.update(hashlib.sha256(s.encode()).digest())
    model_pins = {}
    heads = {}
    base = None
    for tag in ("base", "need", "worry"):
        if tag == "need" and all(
            files[k] == files.get(k.replace("base/", "need/", 1))
            for k in files
            if k.startswith("base/")
        ):
            assert base is not None
            with np.load(folder / "tags.npz", allow_pickle=False) as z:
                heads["need"] = expit(base @ z["weights"].T + z["bias"])
            model_pins["need"] = model_pins["base"]
            continue
        checkpoint = encoders[tag]
        check()
        tok = AutoTokenizer.from_pretrained(
            checkpoint, local_files_only=True, trust_remote_code=False
        )
        model = (
            AutoModel.from_pretrained(
                checkpoint,
                local_files_only=True,
                trust_remote_code=False,
                use_safetensors=True,
                attn_implementation="eager",
            )
            .cpu()
            .eval()
        )
        outputs = []
        chunks = []
        for i in range(0, len(texts), 32):
            check()
            batch = texts[i : i + 32]
            path = dest / f"{tag}-{i:06}.npz"
            if not path.is_file():
                with torch.inference_mode():
                    a = tok(
                        batch,
                        max_length=384,
                        truncation=True,
                        padding=True,
                        return_tensors="pt",
                    )
                    x = (
                        lane.core.pooled(
                            model(**a).last_hidden_state, a.attention_mask, torch
                        )
                        .cpu()
                        .numpy()
                    )
                    batchwrite(path, x=x, signature=stamp.hexdigest())
            with np.load(path, allow_pickle=False) as z:
                assert z["signature"].item() == stamp.hexdigest()
                x = z["x"]
                assert x.shape == (len(batch), 384) and np.isfinite(x).all()
                assert np.allclose(np.linalg.norm(x, axis=1), 1, atol=2e-5)
            outputs.append(x)
            chunks.append(lane.pin(path))
            if i % 320 == 0 or i + 32 >= len(texts):
                lane.write(
                    root / "glass/progress.json",
                    {
                        "panel": name,
                        "encoder": tag,
                        "done": i + len(batch),
                        "total": len(texts),
                        "seconds": time.monotonic() - t,
                    },
                )
        del model, tok
        model_pins[tag] = hashlib.sha256("".join(chunks).encode()).hexdigest()
        matrix = np.vstack(outputs)
        if tag == "base":
            base = matrix
            primary = channels(base.astype(float))
        else:
            with np.load(
                folder / ("tags.npz" if tag == "need" else "worry.npz"),
                allow_pickle=False,
            ) as z:
                v = (matrix @ z["weights"].T + z["bias"]).reshape(len(matrix), -1)
                heads[tag] = expit(v) if tag == "need" else v
    glass = np.column_stack(
        (primary[:, :10], heads["need"], heads["worry"], primary[:, 10:])
    )
    assert glass.shape == (len(texts), 38) and np.isfinite(glass).all()
    a = base[[lookup[s] for s in ANCHORS]].astype(float)
    d = a[::2] - a[1::2]
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    assert np.all(np.diag((a[::2] - a[1::2]) @ d.T) > 0)
    # Store the feature bank separately from any endpoint and retain exact row order.
    f = dest / "inputs.npz"
    if not f.exists():
        batchwrite(
            f,
            base=base,
            glass=glass,
            indices=indices,
            directions=d,
            signature=stamp.hexdigest(),
        )
    with np.load(f, allow_pickle=False) as z:
        assert z["signature"].item() == stamp.hexdigest() and np.array_equal(
            z["indices"], indices
        )
        assert np.array_equal(z["glass"], glass) and np.array_equal(z["base"], base)
    meta = {
        "pins": model_pins,
        "signature": stamp.hexdigest(),
        "features": lane.pin(f),
        "strings": len(texts),
    }
    lane.write(dest / "features.json", meta)
    return base[indices].astype(float), glass[indices], d, meta
