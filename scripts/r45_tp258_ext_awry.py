"""Frozen 38-coordinate transfer. All reading, inference and output stay on W."""

import json
import re
import time
from collections import defaultdict

import numpy as np
import r45_awry_transfer as op
import r45_tp258_ext_wiki38 as wiki
import r45_wiki_probe as probe
import word_table_lane as lane
from r45_archive25 import CHECKSUMS, CMV, projection
from r45_tp251 import save

UNIT = "TP258-ext-awry"
HOST = "W"
NEEDS = (wiki.UNIT,)
WIKI_PIN = "7488fd731e97123258f353b861c18c30f8b6178a101407d876c20e725d3bba0d"


def meter(turns):
    x, y = (np.log1p(len(turn.split())) for turn in turns)
    polite = [
        len(
            re.findall(
                r"\b(?:please|thanks?|sorry|happy|appreciate|understand|respect)\b",
                s,
                re.IGNORECASE,
            )
        )
        for s in turns
    ]
    return np.asarray([x, y, abs(x - y), *polite])


def convert(rows, check):
    by_pair = defaultdict(list)
    seen = set()
    for i, row in enumerate(rows):
        if not i % 100:
            check()
        t = (row["opening"], row["reply"])
        assert all(isinstance(text, str) and text.strip() for text in t)
        key = wiki.digest(json.dumps([" ".join(s.lower().split()) for s in t]))
        assert key not in seen and isinstance(row["has_removed_comment"], bool)
        seen.add(key)
        by_pair[row["pair"]].append((key, t, row["split"], row["has_removed_comment"]))
    texts = []
    plain = []
    labels = []
    splits = []
    for p in sorted(by_pair):
        a, b = sorted(by_pair[p])
        assert a[2] == b[2] and a[3] != b[3] and a[2] in ("train", "val", "test")
        labels.append(int(a[3]))
        texts.extend((*a[1], *b[1]))
        plain.append(meter(a[1]) - meter(b[1]))
        splits.append(a[2])
    return texts, np.stack(plain), np.asarray(labels), np.asarray(splits)


def fixture(check):
    samples = [
        {
            "opening": text,
            "reply": "Thanks.",
            "pair": "p",
            "split": "train",
            "has_removed_comment": y,
        }
        for text, y in (("Please help", True), ("Hello", False))
    ]
    a = convert(samples, check)
    b = convert(samples[::-1], check)
    assert a[0] == b[0] and np.array_equal(a[1], b[1]) and np.array_equal(a[2], b[2])
    assert abs(a[1][0, 3]) == 1.0 and a[1][0, 4] == 0
    for change in ({"split": "test"}, {"has_removed_comment": True}, {"opening": "  "}):
        try:
            convert([samples[0], samples[1] | change], check)
        except AssertionError:
            continue
        raise AssertionError("Invalid pair passed")
    return op.fixture(check)


def features(w, root, z, worry):
    states = z.astype(float).reshape(-1, 2, 384)
    channels, tags = probe.targets(w, root, states)
    states /= np.linalg.norm(states, axis=-1, keepdims=True)
    g = np.concatenate(
        (channels, tags, worry.reshape(-1, 2, 1), wiki.projections(root, states)),
        axis=-1,
    )
    x, s = wiki.pair_differences(states), wiki.pair_differences(g)
    assert (
        s.shape == (len(x), 38)
        and np.all(s.std(axis=0) > 1e-8)
        and np.unique(s, axis=1).shape[1] == 38
    )
    return x, s


def cached(w, root, check):
    assert lane.pin(root / "results" / (wiki.UNIT + ".json")) == WIKI_PIN
    previous = probe.read(root, wiki.UNIT)
    keys = root / "wiki-pair-keys.npz"
    assert lane.pin(keys) == probe.read(root, "TP258-wiki-audit")["pin"]
    with np.load(keys, allow_pickle=False) as a:
        y, fold, plain = a["y"], a["fold"], a["plain"][:, :5]
    assert len(y) == 1714 and np.isfinite(plain).all()
    z, _, cache = probe.states(root, "minilm", check)
    assert previous["cache"] == cache
    out = []
    pins = []
    for i in range(0, len(y) * 4, 32):
        if not i % 512:
            check()
        path = root / wiki.UNIT / f"worry-{i:06d}.npz"
        with np.load(path, allow_pickle=False) as part:
            assert (
                part["signature"].item() == previous["signature"]
                and part["index"].item() == i
            )
            out.append(part["values"])
        pins.append(lane.pin(path))
    assert len(pins) == previous["audit"]["count"]
    assert wiki.digest("".join(pins)) == previous["audit"]["batches"]
    return *features(w, root, z[:, :, -1], np.concatenate(out)), plain, y, fold


def base_states(w, root, dest, signature, texts, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    assert torch.get_num_threads() == torch.get_num_interop_threads() == 1
    folder = w.parent / "readers/models/minilm"
    spec = probe.read(root, "TP258-bind")["encoders"]["minilm"]
    assert lane.pin(folder / "model.safetensors") == spec["weights"]
    assert lane.pin(folder / "intake.json") == spec["manifest"]
    tok = AutoTokenizer.from_pretrained(
        folder, local_files_only=True, trust_remote_code=False
    )
    tok.padding_side = "right"
    tok.truncation_side = "right"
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

    @torch.inference_mode()
    def encode(turns):
        x = tok(
            turns, return_tensors="pt", padding=True, truncation=True, max_length=64
        )
        mask = x.attention_mask.unsqueeze(-1).float()
        z = model(**x).last_hidden_state
        return ((z.float() * mask).sum(1) / mask.sum(1)).cpu().numpy()

    sent = "A little test."
    err = float(
        np.max(
            abs(encode([sent]) - encode([sent, "Another and somewhat longer one."])[:1])
        )
    )
    assert err < 1e-4
    pins = []
    sec = 0.0
    result = []
    for i in range(0, len(texts), 32):
        check()
        f = dest / f"base-{i:06d}.npz"
        if not f.exists():
            t = time.perf_counter()
            save(
                f,
                index=i,
                signature=signature,
                values=encode(texts[i : i + 32]),
                seconds=time.perf_counter() - t,
            )
        with np.load(f, allow_pickle=False) as batch:
            assert batch["index"].item() == i and batch["signature"].item() == signature
            a = batch["values"]
            assert a.shape == (min(32, len(texts) - i), 384) and np.isfinite(a).all()
            sec += float(batch["seconds"])
            result.append(a)
        pins.append(lane.pin(f))
        lane.write(
            dest / "progress.json",
            {
                "stage": "base",
                "finished": i + len(a),
                "total": len(texts),
                "seconds": sec,
            },
        )
    return np.vstack(result), {
        "seconds": sec,
        "batches": wiki.digest("".join(pins)),
        "count": len(pins),
        "batchDelta": err,
    }


def run(w, root, check):
    control = fixture(check)
    source = projection(CMV, check)
    proof = lane.read(source.parent / "CLOCK_CHECKS.json")
    assert (
        proof["matched_labels_and_splits"]
        and proof["cross_partition_account_labels"] >= 11
    )
    with (source / "opening_pairs.jsonl").open("rb") as stream:
        texts, plain, y, split = convert(map(json.loads, stream), check)
    assert (
        len(texts) == 10272
        and len(y) == 2568
        and set(split) == {"train", "val", "test"}
    )
    assert proof["retention"] == {"held_pairs": 853, "kept_pairs": 2568}
    old = cached(w, root, check)
    dest = root / UNIT
    dest.mkdir(exist_ok=True)
    stamp = wiki.digest(
        CHECKSUMS[CMV][1] + wiki.REG + wiki.PARAMS + wiki.digest(json.dumps(texts))
    )
    worry, meta = wiki.worry(w, dest, texts, stamp, check)
    base, enc = base_states(w, root, dest, stamp, texts, check)
    x, s = features(w, root, base, worry)
    train = split != "test"
    # score() uses fold zero for validation only. Positive IDs mean train.
    f = np.zeros(train.sum(), int)
    f[split[train] == "train"] = 1 + np.arange(np.sum(split == "train")) % 4
    subset = (x[train], s[train], plain[train], y[train], f)
    tables = {}
    private = {}
    for name, src, target, labels in (
        ("wikiToCmv", old, (x, s, plain), y),
        ("cmvToWiki", subset, old[:3], old[3]),
    ):
        logits, shift, audit = op.score(src, target, check)
        if name == "wikiToCmv":
            # Keep each provider partition intact during pair resampling.
            draws = np.zeros((2000, len(op.ARMS)))
            for part in ("train", "val", "test"):
                mask = split == part
                _, sample = op.gain(logits[mask], labels[mask], name + part, check)
                draws += sample * mask.mean()
            loss = np.logaddexp(0, logits) - labels[:, None] * logits
            diff = loss[:, [op.ARMS.index("full")]] - loss
            table = {
                a: [
                    float(loss[:, j].mean()),
                    float(diff[:, j].mean()),
                    *np.quantile(draws[:, j], [0.025, 0.975]).tolist(),
                ]
                for j, a in enumerate(op.ARMS)
            }
        else:
            table, draws = op.gain(logits, labels, name, check)
        tables[name] = {
            "performance": table,
            "shift": shift.mean(0).tolist(),
            "audit": audit,
            "pairs": len(labels),
        }
        for k, arr in (
            ("logits", logits),
            ("labels", labels),
            ("draws", draws),
            ("shifts", shift),
        ):
            private[name + k] = arr
    held = dest / "held.npz"
    save(
        held,
        **private,
        partition=np.where(split == "train", 0, np.where(split == "val", 1, 2)),
    )
    return {
        "eligible": True,
        "controls": control,
        "parent": WIKI_PIN,
        "archive": CHECKSUMS[CMV][1],
        "excluded": 853,
        "signature": stamp,
        "heldPin": lane.pin(held),
        "audit": meta,
        "base": enc,
        "arms": list(op.ARMS),
        "draws": 2000,
        "splitCounts": {p: int((split == p).sum()) for p in ("train", "val", "test")},
        "directions": tables,
    }
