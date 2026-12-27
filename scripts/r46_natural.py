"""Frozen response encoder for human outcome models. No trained or generated content leaves B."""

import hashlib
import time
from pathlib import Path

import numpy as np
import r46_features as v
import word_table_lane as lane

PRODUCER = "1a1bb2bb1d2289b9f71a08ad0085913ddd2b0725479e0ac2486d3fdd70195bc1"
CURRENT = "afd772e6ffd83246a7ccacb99509c003ad86d4f794723f53bdf492607f7b06b3"


def verified_producer(root):
    gate = lane.read(root / "room-parent.json")
    receipt = root / "results/TP271-spark.json"
    assert lane.pin(receipt) == gate["receipt"]
    job = lane.read(receipt)
    assert job["block"] == gate["block"] and job["unit"] == "TP271-spark"
    folder = root / job["block"]
    assert lane.pin(folder / "plan.json") == job["plan"] == gate["plan"]
    assert lane.read(folder / "released.json")["owner"] == job["owner"]
    assert lane.read(folder / "plan.json")["scripts"]["r46_features.py"] == PRODUCER
    assert lane.pin(folder / "r46_features.py") == PRODUCER
    assert lane.pin(Path(v.__file__)) == CURRENT
    return PRODUCER


def signature(texts, producer):
    h = hashlib.sha256((producer + v.REG + v.Q21 + v.APP).encode())
    for s in texts:
        h.update(hashlib.sha256(s.encode()).digest())
    return h.hexdigest()


def reuse(root, name, check):
    from r46_text import community, prism

    if name not in ("community", "prism"):
        return {}, None
    f = root / "results/TP271-spark.json"
    proof = lane.read(root / "room-parent.json")
    assert lane.pin(f) == proof["receipt"]
    meta = lane.read(f)["result"]["panels"][name]["models"]
    folder = root / "glass" / name
    assert (
        lane.pin(folder / "inputs.npz")
        == proof["checked"][name]["features"]
        == meta["features"]
    )
    rows = (community if name == "community" else prism)(check)[0]
    texts = sorted(
        dict.fromkeys([*v.ANCHORS, *[s for row in rows for s in row]]), key=len
    )
    assert signature(texts, verified_producer(root)) == meta["signature"]
    with np.load(folder / "inputs.npz", allow_pickle=False) as z:
        assert z["signature"].item() == meta["signature"]
        a = z["base"]
        assert a.shape == (len(texts), 384)
    return dict(zip(texts, a, strict=True)), meta["features"]


def embed(w, root, dest, name, pairs, check):
    return encode_pairs(w, root, dest, name, pairs, check, reuse(root, name, check))


def encode_pairs(w, root, dest, name, pairs, check, cached, *, audit=False):
    """Use pinned vectors first. A read-only audit cannot load a model or fill gaps."""
    start = time.monotonic()
    texts = sorted(dict.fromkeys(t for pair in pairs for t in pair), key=len)
    prior, cache = cached
    prior = prior.copy()
    old_index = {text: i for i, text in enumerate(prior)}
    origin = np.array([old_index.get(t, -1) for t in texts])
    missing = [t for t in texts if t not in prior]
    assert lane.pin(Path(v.__file__)) == CURRENT
    signature_pin = signature(missing, CURRENT)
    chain = hashlib.sha256()
    model = None
    for i in range(0, len(missing), 32):
        check()
        batch = missing[i : i + 32]
        part = dest / f"base-{i:06}.npz"
        if not part.exists():
            if audit:
                raise FileNotFoundError(part)
            if model is None:
                import torch
                from transformers import AutoModel, AutoTokenizer

                assert not torch.cuda.is_available()
                torch.set_num_threads(1)
                _, encoders, _, _ = v.pins(w, root, "B", check)
                tok = AutoTokenizer.from_pretrained(
                    encoders["base"], local_files_only=True, trust_remote_code=False
                )
                model = (
                    AutoModel.from_pretrained(
                        encoders["base"],
                        local_files_only=True,
                        use_safetensors=True,
                        trust_remote_code=False,
                        attn_implementation="eager",
                    )
                    .cpu()
                    .eval()
                )
            with torch.inference_mode():
                z = tok(
                    batch,
                    max_length=384,
                    truncation=True,
                    padding=True,
                    return_tensors="pt",
                )
                a = (
                    lane.core.pooled(
                        model(**z).last_hidden_state, z.attention_mask, torch
                    )
                    .cpu()
                    .numpy()
                )
                v.batchwrite(part, x=a, signature=signature_pin)
        with np.load(part, allow_pickle=False) as z:
            assert z["signature"].item() == signature_pin
            a = z["x"]
            assert a.shape == (len(batch), 384) and np.allclose(
                np.linalg.norm(a, axis=1), 1, atol=2e-5
            )
        prior.update(zip(batch, a, strict=True))
        chain.update(lane.pin(part).encode())
        if not audit and (i % 320 == 0 or i + len(batch) == len(missing)):
            lane.write(
                dest.parent / "progress.json",
                {
                    "cohort": name,
                    "stage": "base",
                    "done": i + len(batch),
                    "total": len(missing),
                    "seconds": time.monotonic() - start,
                },
            )
    bank = np.stack([prior[t] for t in texts])
    loc = {t: i for i, t in enumerate(texts)}
    ix = np.array([[loc[p], loc[a]] for p, a in pairs])
    lengths = np.array([[len(p.split()), len(a.split())] for p, a in pairs])
    file = dest / "inputs.npz"
    if not audit and not file.exists():
        v.batchwrite(file, base=bank, indices=ix, lengths=lengths, origin=origin)
    with np.load(file, allow_pickle=False) as z:
        assert np.array_equal(origin, z["origin"])
        assert np.array_equal(bank, z["base"]) and np.array_equal(ix, z["indices"])
        assert np.array_equal(lengths, z["lengths"])
    return design(bank, ix, lengths), {
        "inputs": lane.pin(file),
        "previous": cache,
        "unique": len(texts),
        "fresh": len(missing),
        "signature": signature_pin,
        "chunks": chain.hexdigest(),
        "ordered": signature(texts, CURRENT),
    }


def design(base, ix, lengths):
    assert np.isfinite(base).all() and np.allclose(
        np.linalg.norm(base, axis=1), 1, atol=2e-5
    )
    assert ix.shape == lengths.shape and ix.shape[1] == 2
    assert ix.min() >= 0 and ix.max() < len(base)
    return np.column_stack((np.log1p(lengths), base[ix[:, 0]], base[ix[:, 1]]))


def prepare(w, root, n, check, prior):
    from r46_targets import cohort_list
    from r46_utility import fit_targets, fixture

    assert prior(f"TP{n}-cal")["eligible"] and prior(f"TP{n}-bind")["eligible"]
    checks = fixture(check)
    closed = {}
    for name, fields, (pairs, y, groups, links) in cohort_list(root, n, check):
        check()
        folder = root / "natural" / name
        folder.mkdir(parents=True, exist_ok=True)
        if len(np.unique(groups)) < 11:
            closed[name] = {"held": "insufficient independent prompt groups"}
            continue
        x, meta = embed(w, root, folder, name, pairs, check)
        check()
        lane.write(
            root / "natural/progress.json", {"cohort": name, "stage": "nested ridge"}
        )
        targets = fit_targets(x, y, groups, fields, name, links, folder, check)
        closed[name] = {"features": meta, "targets": targets}
    record = {
        "controls": checks,
        "cohorts": closed,
        "primary": False,
        "generated": False,
        "bootstrap": 2000,
    }
    if n == 269:
        a = prior("TP268-human")
        assert set(a["cohorts"]) >= {"S2", "S3"} and a["generated"] is False
        record["sharedCheng"] = lane.pin(root / "results/TP268-human.json")
    return record
