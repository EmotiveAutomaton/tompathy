"""Frozen CPU-only live speech features. Runs on the admitted Spark CPU, no inference server."""

import hashlib
import json
import os

import numpy as np
import word_table_lane as lane
from r44_lock import seed
from r44_meetings import grouped, load
from r44_modes import tournament
from scipy.special import expit


def features(root, texts, check):
    os.environ.update(
        CUDA_VISIBLE_DEVICES="",
        TOKENIZERS_PARALLELISM="false",
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
    )
    import torch
    import week_spark as fit
    from transformers import AutoModel, AutoTokenizer
    from w39_frozen import Q21, REG

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    reg = fit.ROOT / "registration.json"
    assert lane.pin(reg) == REG
    for k, h in lane.read(reg)["models"].items():
        if k.startswith("base/") or k == "channels.npz":
            assert lane.pin(fit.MODELS / k) == h
    q = fit.ROOT / "jobs/Q21"
    assert (
        lane.pin(q / "receipt.json") == Q21
        and lane.pin(q / "pride.npz")
        == lane.read(q / "receipt.json")["outputs"]["pride.npz"]
    )
    with np.load(q / "pride.npz") as a:
        theta = a["theta"].reshape(-1)
    enc = fit.MODELS / "base"
    tok = AutoTokenizer.from_pretrained(
        enc, local_files_only=True, trust_remote_code=False
    )
    model = (
        AutoModel.from_pretrained(
            enc,
            local_files_only=True,
            trust_remote_code=False,
            attn_implementation="eager",
            torch_dtype=torch.float32,
        )
        .to("cpu")
        .eval()
    )
    assert all(p.device.type == "cpu" for p in model.parameters())
    folder = root / "TP249-CPU-vectors"
    folder.mkdir(exist_ok=True)
    table = []
    pins = []
    for pos in range(0, len(texts), 256):
        check()
        block = texts[pos : pos + 256]
        proof = hashlib.sha256(json.dumps(block).encode()).hexdigest()
        f = folder / f"{pos:06}.npz"
        if not f.exists():
            vectors = []
            with torch.inference_mode():
                for k in range(0, len(block), 32):
                    batch = tok(
                        block[k : k + 32],
                        max_length=128,
                        padding=True,
                        truncation=True,
                        return_tensors="pt",
                    )
                    vectors.append(
                        fit.core.pooled(
                            model(**batch).last_hidden_state,
                            batch.attention_mask,
                            torch,
                        ).numpy()
                    )
            v = np.concatenate(vectors)
            y = np.column_stack([fit.channels(v), expit(v @ theta[:-1] + theta[-1])])
            assert np.isfinite(y).all() and v.shape == (len(block), 384)
            with f.with_suffix(".tmp").open("wb") as fp:
                np.savez(fp, pin=np.array(proof), ten=y)
            f.with_suffix(".tmp").replace(f)
        with np.load(f) as a:
            assert (
                str(a["pin"]) == proof
                and a["ten"].shape == (len(block), 10)
                and np.isfinite(a["ten"]).all()
            )
            table.append(a["ten"])
        pins.append(lane.pin(f))
        lane.write(
            root / "TP249-CPU-progress.json",
            {
                "rows": pos + len(block),
                "total": len(texts),
                "batches": len(pins),
                "device": "cpu",
                "last": pins[-1],
            },
        )
    return np.vstack(table), hashlib.sha256("".join(pins).encode()).hexdigest()


def bursts(root, enabled, check):
    from r44_text import ordered

    data, v = ordered(root)
    people, time = data["u"], data["t"]
    valid = np.flatnonzero(np.isfinite(v))
    order = valid[np.lexsort((time[valid], people[valid]))]
    gaps = np.diff(time[order])
    cuts = (
        np.flatnonzero((np.diff(people[order]) != 0) | (gaps <= 0) | (gaps >= 900)) + 1
    )
    keep = {}
    for ix in np.split(order, cuts):
        if len(ix) >= 12:
            keep.setdefault(int(people[ix[0]]), ix[:12])
    if len(keep) < 22:
        return {
            "eligible": False,
            "reason": "Under 22 writers with twelve successive eligible messages and gaps strictly under fifteen minutes.",
        }
    users = sorted(keep, key=lambda u: seed("TP249-rapid" + str(u)))
    x = data["ten"][np.stack([keep[i] for i in users])]
    part = np.zeros(len(x), int)
    part[len(x) // 3 :] = 1
    part[len(x) // 2 :] = 2
    return {
        "eligible": True,
        "writers": len(users),
        "table": tournament(
            (x, part, np.arange(len(x))),
            np.random.default_rng(seed("TP249-rapid")),
            enabled,
            check,
        ),
    }


def binning(seq, lookup):
    # A turn only becomes usable on completion. Empty bins carry the last completed value.
    bins = {}
    for row in seq:
        bins.setdefault(int(row[1] // 30), []).append(lookup[row[5]])
    levels = []
    for k in range(min(bins), max(bins) + 1):
        if k in bins:
            levels.append(np.mean(bins[k], axis=0))
        else:
            levels.append(levels[-1])
    return np.array(levels)


def chunks(z):
    # All disjoint 72-step sequences of each meeting, then a shorter tail is excluded.
    return [z[i : i + 72] for i in range(0, len(z) - 71, 72)]


def trajectories(root, check, enabled):
    corp = load(root)
    g = {}
    selected = {}
    for tag, panel in corp.items():
        links = grouped(panel)
        for key, seq in panel.items():
            if 2700 <= max(v[1] for v in seq) <= 5400:
                selected[key] = (tag, seq)
                g[key] = min(k for k in links if links[k] == links[key])
    # AMI trains and chooses K without a single ICSI measurement. All ICSI meetings
    # share a connected component. Hold the entire corpus away from tuning.
    train = [k for k, (tag, _) in selected.items() if tag == "ami"]
    test = sorted(
        [k for k, (tag, _) in selected.items() if tag == "icsi"],
        key=lambda k: seed("TP249-icsi" + k),
    )
    assert len(train) == 24 and len(test) == 58
    groups = sorted({g[k] for k in train}, key=lambda k: seed("TP249-ami" + k))
    assert len(groups) >= 2
    dev = set(groups[: max(1, len(groups) // 4)])
    texts = sorted(
        {z[5] for tag, seq in selected.values() for z in seq},
        key=lambda s: (len(s.split()), s),
    )
    vectors, proof = features(root, texts, check)
    lookup = dict(zip(texts, vectors, strict=True))
    output = {}
    for unit in ["turn", "seconds30"]:
        streams = {}
        for k, (_, seq) in selected.items():
            arr = (
                np.array([lookup[z[5]] for z in sorted(seq, key=lambda t: t[1])])
                if unit == "turn"
                else binning(seq, lookup)
            )
            streams[k] = chunks(arr)
        for size in (24, 58):
            seqs = []
            split = []
            meetings = []
            selected_keys = train + test[:size]
            for k in selected_keys:
                for x in streams[k]:
                    seqs.append(x)
                    split.append(2 if k in test else int(g[k] in dev))
                    meetings.append(k)
            assert len(set(meetings)) == len(selected_keys)
            trial = tournament(
                (np.stack(seqs), np.array(split), np.array(meetings)),
                np.random.default_rng(seed(f"TP249-{unit}{size}")),
                enabled,
                check,
            )
            for m in trial["models"].values():
                m.pop("call")
            output[unit + str(size)] = trial
            lane.write(root / "TP249-partial.json", output)
    return {
        "evaluated": True,
        "held": output,
        "trainMeetings": 24,
        "heldMeetings": 58,
        "uniqueTexts": len(texts),
        "batchDigest": proof,
        "rapid": bursts(root, enabled, check),
        "admitted": False,
    }
