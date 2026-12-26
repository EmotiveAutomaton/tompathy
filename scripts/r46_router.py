"""Prompt-only branching and frozen persona binding. No generated answers are used."""

import json
from collections import Counter

import numpy as np
import word_table_lane as lane
from r46_bind import digest, key
from r46_lock import seed
from scipy.special import expit

# Same tag indices as the four open TMP1 groupings in scripts/tmp1/tables.py.
NEEDS = ((5,), (2, 4, 12, 7, 14), (3, 0, 18), (1, 8, 15))


def weights(texts, check):
    import torch
    import week_spark as fit
    from transformers import AutoModel, AutoTokenizer
    from w39_frozen import REG

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    assert lane.pin(fit.ROOT / "registration.json") == REG
    pins = lane.read(fit.ROOT / "registration.json")["models"]
    for f, h in pins.items():
        if f == "tags.npz" or f.startswith("need/"):
            assert lane.pin(fit.MODELS / f) == h
    folder = fit.MODELS / "need"
    tok = AutoTokenizer.from_pretrained(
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
    with np.load(fit.MODELS / "tags.npz", allow_pickle=False) as z:
        a, b = z["weights"], z["bias"]
    scores = []
    with torch.inference_mode():
        for i in range(0, len(texts), 16):
            check()
            args = tok(
                texts[i : i + 16],
                max_length=384,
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
            scores.append(expit(x @ a.T + b))
    y = np.vstack(scores)
    assert y.shape == (len(texts), 19) and np.isfinite(y).all()
    votes = np.stack([y[:, idx].mean(1) for idx in NEEDS], axis=1)
    p = votes / votes.sum(1, keepdims=True)
    return -(p * np.log(p.clip(1e-12))).sum(1), pins["tags.npz"]


def controls(used):
    import re

    from r45_sources import checked

    p = next(x for x in checked("prism") if x.stem == "utterances")
    items = {}
    with p.open("rb") as f:
        for x in map(json.loads, f):
            t = x["user_prompt"]
            if (
                x["conversation_type"] == "unguided"
                and t
                and re.search(
                    r"(?i)^\s*(who|when|what|where|how many|how much|which|define|calculate|convert)\b",
                    t,
                )
                and key(t) not in used
            ):
                items[key(t)] = t
    return [
        items[k] for k in sorted(items, key=lambda k: seed("separate-tau" + k))[:400]
    ]


def poles(root, check):
    rec = lane.read(root / "results/TP268-bind.json")["result"]
    path = root / "blind-268.json"
    assert lane.pin(path) == rec["pin"] and rec["eligible"]
    rows = lane.read(path)
    ref = controls({key(r["text"]) for r in rows})
    assert len(ref) >= 100
    ent, pin = weights(ref + [r["text"] for r in rows], check)
    tau = float(np.quantile(ent[: len(ref)], 0.925))
    routes = []
    counts = Counter()
    for row, h in zip(rows, ent[len(ref) :], strict=True):
        assert len(row["ref"]) == 2
        branch = bool(h >= tau)
        counts[row["source"], branch] += 1
        routes.append(
            {
                "id": row["id"],
                "multi": branch,
                "entropy": float(h),
                "poleHash": digest(json.dumps(row["ref"])),
            }
        )
    dest = root / "route.json"
    lane.write(dest, routes)
    direct = counts["factual", False]
    multi = sum(r["multi"] for r in routes)
    return {
        "eligible": direct >= 85 and multi > 0,
        "control": direct,
        "controlN": 100,
        "total": len(rows),
        "multi": multi,
        "reference": len(ref),
        "head": pin,
        "tau": tau,
        "routes": lane.pin(dest),
        "roster": rec["pin"],
    }
