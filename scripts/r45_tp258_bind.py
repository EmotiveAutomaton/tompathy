"""Encoder pin and shape checks on made inputs only. Never use an inference service."""

import gc
import json
import os
import time
import zipfile
from collections import Counter
from pathlib import Path

import word_table_lane as lane

HOST = "W"
NEEDS = ()
AW = "84e2d1ac60a3269251b5e175e549fc65cec875fdc926f99172b5b70d3ca1b122"
MENUS = "0d0e8c2bd94f1e08f972925638f15f9e14253b306b63a9ba0bf1062076846b06"


def encoder(w, tag, width, depth, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    p = (
        w.parent
        / ("readers/models" if tag in ("base", "minilm") else "preview-readers")
        / tag
    )
    m = p / ("intake.json" if tag in ("base", "minilm") else "manifest.json")
    if not m.exists():
        return dict(eligible=False, reason="intake unavailable")
    a = lane.read(m)
    for k in (
        "model.safetensors",
        "tokenizer.json",
        "config.json",
        "tokenizer_config.json",
    ):
        check()
        if k not in a["files"] or lane.pin(p / k) != a["files"][k]:
            return dict(eligible=False, reason="manifest mismatch", file=k)
    t = time.perf_counter()
    tok = AutoTokenizer.from_pretrained(
        p, local_files_only=True, trust_remote_code=False
    )
    model = (
        AutoModel.from_pretrained(
            p,
            local_files_only=True,
            trust_remote_code=False,
            use_safetensors=True,
            attn_implementation="eager",
        )
        .to("cpu")
        .eval()
    )
    load = time.perf_counter() - t
    timings = []
    with torch.inference_mode():
        for _ in range(3):
            check()
            t = time.perf_counter()
            b = tok("A proposal and an alternative.", return_tensors="pt")
            h = model(**b, output_hidden_states=True).hidden_states
            assert len(h) == depth + 1 and all(
                x.shape[-1] == width and torch.isfinite(x).all() for x in h
            )
            timings.append(time.perf_counter() - t)
    return dict(
        eligible=True,
        weights=a["files"]["model.safetensors"],
        manifest=lane.pin(m),
        width=width,
        depth=depth,
        load=load,
        seconds=timings,
    )


def run(w, root, check):
    import torch

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert os.environ.get("CUDA_VISIBLE_DEVICES") == "-1" and not torch.cuda.is_available()
    enc = {}
    for t, width, depth in (
        ("minilm", 384, 6),
        ("base", 768, 12),
        ("qwen", 896, 24),
        ("smol", 960, 32),
    ):
        try:
            enc[t] = encoder(w, t, width, depth, check)
        except (ImportError, TypeError, ValueError, OSError) as e:
            enc[t] = dict(eligible=False, reason=type(e).__name__)
        gc.collect()
        check()
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"]) / "open"
    src = base / "conversations-gone-awry-corpus/raw/conversations-gone-awry-corpus.zip"
    assert lane.pin(src) == AW
    with zipfile.ZipFile(src) as z:
        group = Counter(
            r.get("pair_id")
            for r in json.loads(
                z.read("conversations-gone-awry-corpus/conversations.json")
            ).values()
        )
    co = w / "cards/TP215-bind/menus.jsonl"
    assert lane.pin(co) == MENUS
    with co.open("rb") as f:
        users = Counter(json.loads(row)["user"] for row in f)
    old = w.parent / "r43/dec21a/results/TP241-bind.json"
    assert (
        lane.pin(old)
        == "1146bbcd0740a91a11e5c2158471680dd56896251fd7c628ca72cfdc2ad47ec8"
    )
    prior = lane.read(old)["result"]
    return dict(
        eligible=any(x["eligible"] for x in enc.values()),
        encoders=enc,
        wikiConversations=sum(group.values()),
        wikiPairs=sum(x == 2 for x in group.values()),
        awryCMVStaged=(base / "conversations-gone-awry-cmv-corpus").is_dir(),
        awryPin=AW,
        coauthorMenus=sum(users.values()),
        coauthorPeople=len(users),
        coauthorPin=MENUS,
        openedNegotiations=prior["dialogues"],
        negotiationTurns=prior["turns"],
        negotiationPin=lane.pin(old),
    )
