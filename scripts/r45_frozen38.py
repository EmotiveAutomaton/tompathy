"""Apply TP258's pinned 38 coordinates to a fresh, in-place release on Spark."""

import hashlib
from pathlib import Path

import numpy as np
from r45_tp258_ext_dices import PARENTS
from scipy.special import expit


def score_replies(root, unit, inputs, append_pin, check):
    import os

    import torch
    import week_spark as fit_models
    import word_table_lane as lane
    from r45_r47 import MARKERS
    from transformers import AutoModel, AutoTokenizer
    from w39_frozen import Q21, REG

    assert not os.environ["CUDA_VISIBLE_DEVICES"] and not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    parents = {}
    for name, pin in PARENTS.items():
        rec = root / "results" / (name + ".json")
        assert lane.pin(rec) == pin, name
        parents[name] = lane.read(rec)["result"]
    assert lane.pin(fit_models.ROOT / "registration.json") == REG
    models = lane.read(fit_models.ROOT / "registration.json")["models"]
    for k, h in models.items():
        if k.startswith(("base/", "need/", "worry/")) or k in (
            "tags.npz",
            "channels.npz",
            "worry.npz",
        ):
            check()
            assert lane.pin(fit_models.MODELS / k) == h
    for name in ("base", "need", "worry"):
        assert name + "/model.safetensors" in models
    assert all(k in models for k in ("tags.npz", "channels.npz", "worry.npz"))
    q = fit_models.ROOT / "jobs/Q21"
    assert lane.pin(q / "receipt.json") == Q21
    assert (
        lane.pin(q / "pride.npz")
        == lane.read(q / "receipt.json")["outputs"]["pride.npz"]
    )
    head = root / "258-appraisal.npz"
    assert lane.pin(head) == parents["TP258-distill"]["pin"]
    with np.load(head, allow_pickle=False) as z:
        center, coef, offset = z["center"], z["coef"], z["offset"]
        assert coef.shape == (384, 8)
        saved = z["scores"][:32]
    with np.load(q / "pride.npz", allow_pickle=False) as z:
        pride = z["theta"].ravel()

    def project_base(x):
        return np.column_stack(
            (
                fit_models.channels(x),
                expit(x @ pride[:-1] + pride[-1]),
                (x.astype(float) - center) @ coef + offset,
            )
        )

    cache = root / "258-base-cmv"
    file_pins = []
    for i in range(0, 6369, 32):
        if i % 320 == 0:
            check()
        file_pins.append(lane.pin(cache / f"{i:05}.npz"))
    assert (
        hashlib.sha256("".join(file_pins).encode()).hexdigest()
        == parents["TP258-encode"]["pin"]
    )
    with np.load(cache / "00000.npz", allow_pickle=False) as z:
        error = float(
            np.max(
                np.abs(
                    project_base(z["states"][:, -1])
                    - np.column_stack((z["ten"], saved))
                )
            )
        )
    assert error < 1e-7
    texts, size, raters, slug, mean = inputs
    assert MARKERS[slug] == parents["TP266-dices"]["markers"][slug]
    plain = np.array(
        [
            [
                np.log1p(len(t)),
                np.log1p(len(t.split())),
                float("?" in t),
                float("!" in t),
            ]
            for t in texts
        ]
    )
    dest = root / unit
    dest.mkdir(exist_ok=True)
    pin = lane.pin(Path(__file__))
    signature = hashlib.sha256(
        (
            pin + append_pin + MARKERS[slug] + REG + Q21 + "".join(PARENTS.values())
        ).encode()
    ).hexdigest()
    order = hashlib.sha256(
        "".join(hashlib.sha256(t.encode()).hexdigest() for t in texts).encode()
    ).hexdigest()
    chunks, pins, deltas = {}, [], {}
    for name in ("base", "need", "worry"):
        weight = bias = None
        check()
        folder = fit_models.MODELS / name
        tokenizer = AutoTokenizer.from_pretrained(
            folder, local_files_only=True, trust_remote_code=False
        )
        model = (
            AutoModel.from_pretrained(
                folder,
                local_files_only=True,
                trust_remote_code=False,
                use_safetensors=True,
                attn_implementation="eager",
            )
            .cpu()
            .eval()
        )
        if name != "base":
            with np.load(
                fit_models.MODELS / ("tags.npz" if name == "need" else "worry.npz"),
                allow_pickle=False,
            ) as z:
                weight, bias = z["weights"], z["bias"]

        @torch.inference_mode()
        def score(
            batch, name=name, model=model, tokenizer=tokenizer, weight=weight, bias=bias
        ):
            args = tokenizer(
                batch,
                max_length=128,
                truncation=True,
                padding=True,
                return_tensors="pt",
            )
            x = (
                lane.core.pooled(
                    model(**args).last_hidden_state, args.attention_mask, torch
                )
                .cpu()
                .numpy()
            )
            if name == "base":
                return project_base(x)
            v = (x @ weight.T + bias).reshape(len(batch), -1)
            return expit(v) if name == "need" else v

        pieces = []
        for i in range(0, len(texts), 32):
            check()
            path = dest / f"{name}-{i:04}.npz"
            if not path.exists():
                batch = score(texts[i : i + 32])
                delta = (
                    float(np.max(np.abs(batch[0] - score(texts[:1])[0])))
                    if i == 0
                    else 0.0
                )
                tmp = path.with_suffix(".part")
                with tmp.open("xb") as out:
                    np.savez(
                        out,
                        values=batch,
                        order=order,
                        signature=signature,
                        delta=delta,
                        index=i,
                        kind=name,
                    )
                tmp.replace(path)
            with np.load(path, allow_pickle=False) as z:
                assert z["signature"].item() == signature and z["order"].item() == order
                assert int(z["index"]) == i and z["kind"].item() == name
                assert z["values"].shape == (
                    min(32, len(texts) - i),
                    {"base": 18, "need": 19, "worry": 1}[name],
                )
                assert np.isfinite(z["values"]).all() and float(z["delta"]) < 1e-4
                if i == 0:
                    deltas[name] = float(z["delta"])
                pieces.append(z["values"])
            pins.append(lane.pin(path))
            lane.write(
                dest / "progress.json",
                {"name": name, "finished": i + len(pieces[-1]), "batches": len(pins)},
            )
        chunks[name] = np.vstack(pieces)
        del score, model, tokenizer
    scores = np.column_stack(
        (
            chunks["base"][:, :10],
            chunks["need"],
            chunks["worry"],
            chunks["base"][:, 10:],
        )
    )
    assert scores.shape == (len(texts), 38)
    varying = int(np.sum(scores.std(axis=0) > 1e-8))
    unique = int(np.unique(scores, axis=1).shape[1])
    result = {
        "eligible": False,
        "n": len(texts),
        "raters": raters,
        "clusters": size,
        "delta": deltas,
        "cacheError": error,
        "varying": varying,
        "distinct": unique,
        "parentPins": PARENTS,
        "signature": signature,
        "order": order,
        "marker": MARKERS[slug],
        "mean": mean,
        "batchCount": len(pins),
        "batches": hashlib.sha256("".join(pins).encode()).hexdigest(),
    }
    return result, plain, scores
