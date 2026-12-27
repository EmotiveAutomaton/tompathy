"""Tier 2 CPU generation on the original blinded cases. This stage never reads a GPU reply."""

import hashlib
import os
import time
from pathlib import Path

import r46_gpu as g
import r46_small as small
import word_table_lane as lane
from r46_lock import IDENTITY

PREFIX = "small-prefix-v1"
UNITS = ["TP268-small", "TP269-small"]
WIDTH = {268: 5, 269: 4}
LIMIT = 340
TEMPERATURE = 0.2


def menus(roster, n):
    selected = [
        (i, row, multi) for i, (study, row, multi) in enumerate(roster) if study == n
    ]
    if len(selected) != {268: 1198, 269: 1633}[n]:
        raise ValueError("Unexpected source roster")
    if len({r["id"] for _, r, _ in selected}) != len(selected):
        raise ValueError("Repeated case key")
    return selected


def encode(tokenizer, i, n, row, multi):
    requests = small.requests(i, n, row, multi)
    prompts = [s for s, _ in requests.values()]
    ids = tokenizer(prompts, add_special_tokens=True, truncation=False)["input_ids"]
    if len(ids) != WIDTH[n] or not all(ids):
        raise ValueError("Incomplete tokenization")
    return requests, ids


def sample(model, encoded, seeds, eos, vocabulary, check):
    """One menu, left-padded. Each slot uses its own CPU sampling stream."""
    import torch

    if len(seeds) != len(encoded) or not encoded or type(eos) is not int:
        raise ValueError("Invalid sampling inputs")
    width = max(map(len, encoded))
    ids = torch.full((len(encoded), width), eos, dtype=torch.long, device="cpu")
    mask = torch.zeros_like(ids)
    for j, toks in enumerate(encoded):
        ids[j, -len(toks) :] = torch.tensor(toks, dtype=torch.long)
        mask[j, -len(toks) :] = 1
    positions = (mask.cumsum(1) - 1).clamp_min(0)
    random = [torch.Generator(device="cpu").manual_seed(s) for s in seeds]
    answers = [[] for _ in seeds]
    finished = [False] * len(seeds)
    cache = None
    with torch.inference_mode():
        for step in range(LIMIT):
            if step % 8 == 0:
                check()
            output = model(
                input_ids=ids,
                attention_mask=mask,
                position_ids=positions,
                use_cache=True,
                past_key_values=cache,
                logits_to_keep=1,
            )
            cache = output.past_key_values
            # Qwen's LM head has padding beyond the tokenizer's usable rows.
            logits = output.logits[:, -1, :vocabulary].float()
            assert logits.shape == (len(encoded), vocabulary) and eos < vocabulary
            if cache is None or not torch.isfinite(logits).all():
                raise ValueError("Invalid generation state")
            next_tokens = [eos] * len(seeds)
            for j, rng in enumerate(random):
                if finished[j]:
                    continue
                prob = torch.softmax(logits[j] / TEMPERATURE, dim=0)
                token = int(torch.multinomial(prob, 1, generator=rng).item())
                next_tokens[j] = token
                answers[j].append(token)
                finished[j] = token == eos
            if all(finished):
                break
            ids = torch.tensor(next_tokens, dtype=torch.long).unsqueeze(1)
            positions = positions[:, -1:] + 1
            mask = torch.cat([mask, torch.ones_like(ids)], dim=1)
    check()
    return answers


def decoded(tokenizer, tokens):
    return tokenizer.decode(tokens, skip_special_tokens=True).strip()


def verify_menu(record, spec, key, n, i, requests, ids, tokenizer):
    """Recheck all seed, identity, length, decoding and exclusion decisions."""
    labels = list(requests)
    lengths = dict(zip(labels, map(len, ids), strict=True))
    assert record["binding"] == g.h(spec) and record["index"] == i
    assert record["requests"] == g.h(list(requests.items()))
    assert record["tokensIn"] == g.h(ids) and record["lengths"] == lengths
    assert 0 <= record["seconds"] < float("inf")
    if not small.fits(lengths, n, key):
        assert record["values"] is None
        return (1, 0, 0, 0, 0)
    assert set(record["values"]) == set(requests)
    missing = capped = tokens = 0
    for k in labels:
        answer = record["values"][k]
        t = answer["ids"]
        assert 0 < len(t) <= LIMIT and all(
            type(x) is int and 0 <= x < len(tokenizer) for x in t
        )
        assert spec["eos"] not in t[:-1]
        assert len(t) == LIMIT or t[-1] == spec["eos"]
        text = decoded(tokenizer, t)
        assert answer["textPin"] == lane.string_pin(text)
        missing += int(not text)
        capped += int(t[-1] != spec["eos"])
        tokens += len(t)
    return (0, len(labels), missing, capped, tokens)


def model_context(base, key, check):
    import torch
    from transformers import AutoTokenizer

    if os.getenv("CUDA_VISIBLE_DEVICES") not in ("", "-1") or torch.cuda.is_available():
        raise RuntimeError("CPU-only reserve")
    torch.set_num_threads(1)
    pin = small.verified(base, key, check)
    tok = AutoTokenizer.from_pretrained(
        base / key, local_files_only=True, trust_remote_code=False
    )
    eos = lane.read(base / key / "generation_config.json")["eos_token_id"]
    if type(eos) is not int or tok.eos_token_id != eos:
        raise ValueError("EOS mismatch")
    return pin, tok, eos


def load_model(folder, check):
    import torch
    from transformers import AutoModelForCausalLM

    check()
    model = (
        AutoModelForCausalLM.from_pretrained(
            folder,
            local_files_only=True,
            trust_remote_code=False,
            use_safetensors=True,
            torch_dtype=torch.float32,
            attn_implementation="sdpa",
        )
        .cpu()
        .eval()
    )
    if any(x.device.type != "cpu" for x in model.parameters()):
        raise ValueError("Non-CPU model")
    check()
    return model


def run_model(root, n, key, cases, check, audit=False):
    import torch
    import transformers

    base = root / "cpu-models-v1"
    parent = root / "small-cpu-v1"
    folder = parent / str(n) / key
    if not audit:
        folder.mkdir(parents=True, exist_ok=True)
    pin, tok, eos = model_context(base, key, check)
    spec = {
        "identity": IDENTITY,
        "study": n,
        "key": key,
        "model": pin,
        "roster": g.h(cases),
        "limit": LIMIT,
        "temperature": TEMPERATURE,
        "eos": eos,
        "torch": str(torch.__version__),
        "transformers": transformers.__version__,
        "implementation": {
            p.name: lane.pin(p)
            for p in map(Path, [g.__file__, small.__file__, __file__])
        },
    }
    f = folder / "binding.json"
    if not f.exists() and not audit:
        lane.write(f, spec)
    assert lane.read(f) == spec
    counts = [0] * 5
    seconds = 0.0
    model = None
    chain = hashlib.sha256()
    # The timing prefix is retained and checked before extending this same full roster.
    for j, (i, row, multi) in enumerate(cases[:20]):
        check()
        path = folder / f"{i:05}.json"
        start = time.monotonic()
        req, ids = encode(tok, i, n, row, multi)
        lengths = dict(zip(req, map(len, ids), strict=True))
        if not path.exists() and not audit:
            values = None
            if small.fits(lengths, n, key):
                if model is None:
                    model = load_model(base / key, check)
                    start = time.monotonic()
                answers = sample(
                    model, ids, [s for _, s in req.values()], eos, len(tok), check
                )
                values = {
                    label: {
                        "ids": sequence,
                        "textPin": lane.string_pin(decoded(tok, sequence)),
                    }
                    for label, sequence in zip(req, answers, strict=True)
                }
            lane.write(
                path,
                {
                    "binding": g.h(spec),
                    "index": i,
                    "tokensIn": g.h(ids),
                    "requests": g.h(list(req.items())),
                    "lengths": lengths,
                    "values": values,
                    "seconds": time.monotonic() - start,
                },
            )
        rec = lane.read(path)
        part = verify_menu(rec, spec, key, n, i, req, ids, tok)
        counts = [a + b for a, b in zip(counts, part, strict=True)]
        seconds += rec["seconds"]
        chain.update(bytes.fromhex(lane.pin(path)))
        if not audit:
            lane.write(
                parent / "progress.json",
                {
                    "model": key,
                    "study": n,
                    "menus": j + 1,
                    "total": 20,
                    "calls": counts[1],
                    "seconds": seconds,
                    "tokens": counts[4],
                    "missing": counts[2],
                    "capped": counts[3],
                    "excluded": counts[0],
                },
            )
    assert counts[1] == (20 - counts[0]) * WIDTH[n]
    return {
        "binding": g.h(spec),
        "chain": chain.hexdigest(),
        "menus": 20,
        "excluded": counts[0],
        "calls": counts[1],
        "missing": counts[2],
        "capped": counts[3],
        "tokens": counts[4],
        "seconds": seconds,
    }


def run(root, unit, plan, check, audit=False):
    if (
        unit not in UNITS
        or plan["units"] != UNITS
        or plan["lane"] != "cpu"
        or plan["component"] != PREFIX
        or plan["identity"] != IDENTITY
    ):
        raise ValueError("Wrong CPU component")
    assert lane.pin(root / "cpu-models-v1/verified.json") == plan["cpuModels"]
    g.validate(root, plan["gatePins"])
    for parent in ("TP268-human", "TP269-human"):
        assert (
            lane.pin(root / "results" / (parent + ".json")) == plan["humanPins"][parent]
        )
    n = int(unit[2:5])
    cases = menus(g.roster(root), n)
    results = {}
    for key in ("smol", "qwen"):
        check()
        results[key] = run_model(root, n, key, cases, check, audit=audit)
    return {
        "component": PREFIX,
        "models": results,
        "available": len(cases),
        "primary": False,
    }
