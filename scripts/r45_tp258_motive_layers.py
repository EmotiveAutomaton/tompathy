"""Cache the three independently pinned RoBERTa encoders. No motive scores or task labels."""

import gc
import hashlib
import json
import os
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_tp258_motive_bind import TAGS
from r45_tp258_wiki import openings

HOST = "W"
NEEDS = ("TP258-motive-bind", "TP258-wiki-audit", "TP260-deep")


def cache(folder, root, tag, info, rows, order, check):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    manifest = folder / "intake.json"
    assert lane.pin(manifest) == info["manifest"]
    for k, h in lane.read(manifest)["files"].items():
        check()
        assert lane.pin(folder / k) == h
    tokenizer = AutoTokenizer.from_pretrained(
        folder, local_files_only=True, trust_remote_code=False
    )
    tokenizer.padding_side = tokenizer.truncation_side = "right"
    outer, log = AutoModelForSequenceClassification.from_pretrained(
        folder,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
        attn_implementation="eager",
        output_loading_info=True,
    )
    assert (
        not log["missing_keys"]
        and not log["mismatched_keys"]
        and not log["unexpected_keys"]
    )
    model = outer.base_model.cpu().eval()
    assert model.config.model_type == "roberta"

    @torch.inference_mode()
    def encode(texts):
        a = tokenizer(
            texts, padding=True, truncation=True, max_length=64, return_tensors="pt"
        )
        layers = model(**a, output_hidden_states=True).hidden_states
        assert len(layers) == 25
        mask = a.attention_mask.unsqueeze(-1).float()
        return torch.stack(
            [(z.float() * mask).sum(1) / mask.sum(1) for z in layers[1:]], dim=1
        ).numpy()

    identity = hashlib.sha256(
        (lane.pin(Path(__file__)) + order + info["manifest"]).encode()
    ).hexdigest()
    dest = root / "258-wiki" / tag
    dest.mkdir(exist_ok=True)
    start = time.monotonic()
    files = []
    for i in range(0, len(rows), 8):
        check()
        group = rows[i : i + 8]
        path = dest / f"{i:06}.npz"
        shape = (len(group), 2, 24, 1024)
        ids = [q[0] for q in group]
        if not path.exists():
            texts = [t for item in group for t in item[2:]]
            vals = encode(texts).reshape(shape)
            assert np.isfinite(vals).all()
            if i == 0:
                delta = float(np.abs(encode([texts[0]])[0] - vals[0, 0]).max())
                assert delta < 1e-3
            part = path.with_suffix(".part")
            with part.open("xb") as stream:
                np.savez(stream, ids=ids, identity=identity, values=vals, delta=delta)
            part.replace(path)
        with np.load(path, allow_pickle=False) as f:
            assert f["identity"].item() == identity and np.array_equal(f["ids"], ids)
            z = f["values"]
            assert z.shape == shape and np.isfinite(z).all()
            delta = float(f["delta"])
        files.append(lane.pin(path))
        lane.write(
            root / "TP258-motive-layers-progress.json",
            {
                "encoder": tag,
                "done": i + len(group),
                "total": len(rows),
                "seconds": time.monotonic() - start,
                "batchDelta": delta,
            },
        )
    return {
        "layers": 24,
        "width": 1024,
        "batches": len(files),
        "delta": delta,
        "model": info["weights"],
        "seconds": time.monotonic() - start,
        "pin": hashlib.sha256("".join(files).encode()).hexdigest(),
    }


def run(w, root, check):
    import torch

    assert os.environ["CUDA_VISIBLE_DEVICES"] == "-1" and not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    rows = openings(check)
    order = hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()
    assert order == lane.read(root / "results/TP258-wiki.json")["result"]["order"]
    bindings = lane.read(root / "results/TP258-motive-bind.json")["result"]["encoders"]
    encoders = {}
    for tag in TAGS:
        check()
        encoders[tag] = cache(
            w.parent / "readers/models" / tag,
            root,
            tag,
            bindings[tag],
            rows,
            order,
            check,
        )
        gc.collect()
    return {
        "eligible": True,
        "n": len(rows),
        "pairs": len(rows) // 2,
        "order": order,
        "encoders": encoders,
    }
