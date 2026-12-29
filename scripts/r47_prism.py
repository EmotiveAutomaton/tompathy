"""TP275, Spark only. Extend verified frozen PRISM vectors without regenerating a scored string."""

import hashlib
import json
import time
from collections import Counter
from pathlib import Path

import numpy as np
import r45_sources
import r46_features as features
import r46_natural as natural
import r46_targets
import word_table_lane as lane
from r46_textproof import bank
from r47_open import keypress
from scipy.special import expit

PANEL = "TP275-prism"
SOURCES = {
    "TP271-spark": "2691752f0d0cb8fdf5e0e3006d539f952136cd78e07a6139a9df3d037f77e0b6",
    "TP268-human": "45bfba0e4cb5361a59a3d49cf56242453910a54dc80e4bee011100b1fac33324",
}


def roster(rows, check):
    # Gate on the presence of a score only. Do not choose a response by its rating.
    digest = hashlib.sha256()
    pairs = []
    users, chats = set(), set()
    menus = Counter()
    invalid = 0
    for i, x in enumerate(rows):
        if i % 2048 == 0:
            check()
        if type(x["score"]) not in (int, float):
            continue
        u, c, j = x["user_id"], x["conversation_id"], x["turn"]
        p, t = x.get("user_prompt"), x.get("model_response")
        keypress(digest, [u, c, j, p, t])
        if not all([u, c, p, t]) or not p.strip() or not t.strip():
            invalid += 1
            continue
        users.add(u)
        chats.add(c)
        menus[(u, c, j, p)] += 1
        pairs.append((p, t))
    return pairs, {
        "order": digest.hexdigest(),
        "rows": len(pairs),
        "missing": invalid,
        "raters": len(users),
        "chats": len(chats),
        "menus": len(menus),
        "multi": sum(n >= 2 for n in menus.values()),
    }


def sources(old, check):
    prior = {}
    for unit, code in SOURCES.items():
        path = old / "results" / (unit + ".json")
        assert lane.pin(path) == code
        data = lane.read(path)
        assert data["identity"] == "r46/dec26a" and data["unit"] == unit
        assert (
            lane.read(old / data["block"] / "released.json")["owner"] == data["owner"]
        )
        prior[unit] = data["result"]
    # The first bank contains all heads for selected pairs on the first turn.
    vectors, pin = natural.reuse(old, "prism", check)
    folder = old / "glass/prism"
    meta = prior["TP271-spark"]["panels"]["prism"]["models"]
    assert pin == meta["features"] and bank(folder, meta) == 1384
    with np.load(folder / "inputs.npz", allow_pickle=False) as z:
        full = dict(zip(vectors, z["glass"], strict=True))
    # The second bank has many more base vectors, but no worry estimates.
    meta = prior["TP268-human"]["cohorts"]["prism"]["features"]
    pts = [(p, t) for p, t, *_ in r46_targets.prism(check)]
    texts = sorted(dict.fromkeys(s for pair in pts for s in pair), key=len)
    assert (
        meta["previous"] == pin
        and natural.signature(texts, natural.CURRENT) == meta["ordered"]
    )
    file = old / "natural/prism/inputs.npz"
    assert lane.pin(file) == meta["inputs"]
    pos = {s: i for i, s in enumerate(texts)}
    with np.load(file, allow_pickle=False) as z:
        assert np.array_equal(z["indices"], [[pos[p], pos[t]] for p, t in pts])
        values = z["base"]
        assert values.shape == (len(texts), 384) and np.isfinite(values).all()
        for t, x in zip(texts, values, strict=True):
            if t in vectors:
                assert np.array_equal(vectors[t], x)
            else:
                vectors[t] = x
    return vectors, full, {"glass": pin, "base": meta["inputs"]}


def infer(path):
    import torch
    from transformers import AutoModel, AutoTokenizer

    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    options = {"local_files_only": True, "trust_remote_code": False}
    tok = AutoTokenizer.from_pretrained(path, **options)
    model = (
        AutoModel.from_pretrained(
            path, use_safetensors=True, attn_implementation="eager", **options
        )
        .cpu()
        .eval()
    )

    def call(batch):
        with torch.inference_mode():
            a = tok(
                batch,
                max_length=384,
                truncation=True,
                padding=True,
                return_tensors="pt",
            )
            return (
                lane.core.pooled(model(**a).last_hidden_state, a.attention_mask, torch)
                .cpu()
                .numpy()
            )

    return call


def worry(dest, texts, encoder, check, *, audit, panel=PANEL):
    stage = time.monotonic()
    sig = natural.signature(texts, natural.CURRENT)
    chain = hashlib.sha256()
    call = None
    result = np.empty((len(texts), 384), np.float32)
    for i in range(0, len(texts), 32):
        check()
        batch = texts[i : i + 32]
        file = dest / f"worry-{i:06}.npz"
        if not file.exists():
            if audit:
                raise FileNotFoundError(file)
            if call is None:
                call = infer(encoder)
            features.batchwrite(file, x=call(batch), signature=sig)
        with np.load(file, allow_pickle=False) as z:
            assert z["signature"].item() == sig
            x = z["x"]
            assert x.shape == (len(batch), 384) and np.allclose(
                np.linalg.norm(x, axis=1), 1, atol=2e-5
            )
            result[i : i + len(batch)] = x
        chain.update(lane.pin(file).encode())
        if not audit and (i % 320 == 0 or i + len(batch) == len(texts)):
            lane.write(
                dest.parent / "progress.json",
                {
                    "cohort": panel,
                    "stage": "worry",
                    "done": i + len(batch),
                    "total": len(texts),
                    "seconds": time.monotonic() - stage,
                },
            )
    return result, {"signature": sig, "chunks": chain.hexdigest(), "rows": len(texts)}


def complete(w, root, dest, texts, full, check, *, audit, panel=PANEL):
    folder, encoders, files, primary = features.pins(w, root, "B", check)
    assert all(
        files[k] == files.get(k.replace("base/", "need/", 1))
        for k in files
        if k.startswith("base/")
    )
    ix = np.array([i for i, t in enumerate(texts) if t not in full], int)
    assert len(ix) > 0
    fresh = [texts[i] for i in ix]
    values, meta = worry(dest, fresh, encoders["worry"], check, audit=audit, panel=panel)
    check()
    with np.load(dest / "inputs.npz", allow_pickle=False) as z:
        x = z["base"][ix]
    assert x.shape == values.shape
    a = primary(x.astype(float))
    with np.load(folder / "tags.npz", allow_pickle=False) as z:
        needs = expit(x @ z["weights"].T + z["bias"])
    with np.load(folder / "worry.npz", allow_pickle=False) as z:
        score = (values @ z["weights"].T + z["bias"]).reshape(len(ix), -1)
    g = np.empty((len(texts), 38), float)
    g[ix] = np.column_stack((a[:, :10], needs, score, a[:, 10:]))
    for i, t in enumerate(texts):
        if t in full:
            g[i] = full[t]
    assert np.isfinite(g).all()
    path = dest / "readings.npz"
    if not audit and not path.exists():
        features.batchwrite(path, glass=g, fresh=ix)
    with np.load(path, allow_pickle=False) as z:
        assert np.array_equal(g, z["glass"]) and np.array_equal(ix, z["fresh"])
    return meta, lane.pin(path)


def run(root, plan, check, *, audit=False):
    assert plan["units"] == ["TP275-panels"] and plan["gear"] == 2
    binding = root / "results/TP275-bind.json"
    assert lane.pin(binding) == plan["parents"]["TP275-bind"]
    b = lane.read(binding)["result"]["panels"]["prism"]
    assert b["matches"] and b["scored"] == 68371
    path = next(p for p in r45_sources.checked("prism") if p.stem == "utterances")
    with path.open("rb") as f:
        pairs, spec = roster(map(json.loads, f), check)
    assert spec["order"] == b["order"] and len(pairs) + spec["missing"] == b["scored"]
    w = root.parents[1] / "week-20261129"
    old = root.parents[1] / "r46/dec26a"
    check()
    base, glass, pins = sources(old, check)
    texts = sorted(dict.fromkeys(t for pair in pairs for t in pair), key=len)
    spec.update(
        unique=len(texts),
        cachedBase=sum(s in base for s in texts),
        cachedGlass=sum(s in glass for s in texts),
    )
    assert 0 < spec["cachedGlass"] <= spec["cachedBase"] < len(texts)
    check()
    dest = root / "glass" / PANEL
    note = dest / "roster.json"
    if not audit:
        dest.mkdir(exist_ok=True, parents=True)
        if not note.exists():
            lane.write(note, spec)
    assert lane.read(note) == spec
    assert lane.pin(Path(features.__file__)) == natural.CURRENT
    design, meta = natural.encode_pairs(
        w, root, dest, PANEL, pairs, check, (base, pins), audit=audit
    )
    assert (
        design.shape == (len(pairs), 770)
        and meta["fresh"] == len(texts) - spec["cachedBase"]
    )
    del design, base
    check()
    extra, feature_pin = complete(w, root, dest, texts, glass, check, audit=audit)
    for key, n in (("base", meta["fresh"]), ("worry", extra["rows"])):
        assert sorted(dest.glob(key + "-*.npz")) == [
            dest / f"{key}-{i:06}.npz" for i in range(0, n, 32)
        ]
    return {
        "inputs": spec,
        "base": meta,
        "worry": extra,
        "readings": feature_pin,
        "scored": False,
        "operation": "frozen PRISM inputs only",
    }
