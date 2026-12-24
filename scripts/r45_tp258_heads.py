"""Append independently frozen Need and worry scores to the exact TP258 CMV panel."""
import hashlib
import os
import time
from pathlib import Path

import numpy as np
from scipy.special import expit

import word_table_lane as lane
from r45_sources import cmv

HOST = "B"
NEEDS = ("TP258-encode",)


def run(w, root, check):
    import torch
    import week_spark as fit
    from transformers import AutoModel, AutoTokenizer
    from w39_frozen import REG

    assert not os.environ["CUDA_VISIBLE_DEVICES"] and not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert lane.pin(fit.ROOT / "registration.json") == REG
    models = lane.read(fit.ROOT / "registration.json")["models"]
    for k, h in models.items():
        if k.startswith(("worry/", "need/")) or k in ("tags.npz", "worry.npz"):
            check()
            assert lane.pin(fit.MODELS / k) == h
    base = lane.read(root / "results/TP258-encode.json")["result"]
    prev = root / "cmv-support.json"
    assert lane.pin(prev) == lane.read(root / "results/TP255-support.json")["result"]["support"]
    ids = [tuple(v) for v in lane.read(prev)]
    wanted = set(ids)
    rows = [(i, g, text) for i, g, text, _ in cmv(w, check) if (i,g) in wanted]
    assert len(rows) == base["n"] == len(wanted) and [(i,g) for i,g,_ in rows] == ids
    batches = list(range(0, len(rows), 32))
    raw = [root / "258-base-cmv" / f"{i:05}.npz" for i in batches]
    assert hashlib.sha256("".join(lane.pin(f) for f in raw).encode()).hexdigest() == base["pin"]
    dest = root / "258-heads-cmv"
    dest.mkdir(exist_ok=True)
    pin = lane.pin(Path(__file__))
    start = time.monotonic()
    results = {}
    for kind, filename, width in (("need","tags.npz",19), ("worry","worry.npz",1)):
        assert kind+"/model.safetensors" in models and filename in models
        folder = fit.MODELS / kind
        tok = AutoTokenizer.from_pretrained(folder, local_files_only=True,trust_remote_code=False)
        model = AutoModel.from_pretrained(folder, local_files_only=True,trust_remote_code=False,
                                         use_safetensors=True,attn_implementation="eager").cpu().eval()
        with np.load(fit.MODELS / filename,allow_pickle=False) as data:
            weight, bias = data["weights"], data["bias"]

        @torch.inference_mode()
        def score(texts):
            tokens = tok(texts,padding=True,truncation=True,max_length=128,return_tensors="pt")
            state = model(**tokens).last_hidden_state
            x = lane.core.pooled(state,tokens.attention_mask,torch).cpu().numpy()
            logits = (x @ weight.T + bias).reshape(len(texts),width)
            return expit(logits) if kind == "need" else logits

        pins = []
        for i, f in zip(batches, raw, strict=True):
            check()
            keys, groups, texts = zip(*rows[i:i+32])
            with np.load(f,allow_pickle=False) as d:
                assert np.array_equal(d["index"],keys) and np.array_equal(d["groups"],groups)
            path = dest / f"{kind}-{i:05}.npz"
            if not path.exists():
                z = score(list(texts))
                if not i:
                    delta = float(np.max(np.abs(z[0]-score([texts[0]])[0])))
                    assert delta < 1e-4
                tmp = path.with_suffix(".part")
                with tmp.open("xb") as out:
                    np.savez(out,index=keys,groups=groups,values=z,operator=pin,delta=delta)
                tmp.replace(path)
            with np.load(path,allow_pickle=False) as d:
                assert np.array_equal(d["index"],keys) and np.array_equal(d["groups"],groups)
                assert d["operator"].item()==pin and d["values"].shape==(len(keys),width)
                assert np.isfinite(d["values"]).all()
                delta=float(d["delta"])
            pins.append(lane.pin(path))
            lane.write(root/"TP258-heads-progress.json",dict(head=kind,done=i+len(keys),total=len(rows),
                                                            seconds=time.monotonic()-start))
        results[kind] = dict(pin=hashlib.sha256("".join(pins).encode()).hexdigest(),batchDelta=delta,
                             model=models[kind+"/model.safetensors"],head=models[filename],width=width)
        del model
    return dict(eligible=True,n=base["n"],groups=base["groups"],base=base["pin"],heads=results)
