"""Spark-only input construction. No transformer forward pass and no gradient updates."""

import csv
import hashlib
import os
import re
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_sources import project
from r46_bind import key, staged
from r46_features import batchwrite
from r50_pairs import COLUMNS, signature

PAIR_RECEIPT = "7ee68bc81876d983bcabf384f4111fe763876dccd693ac0991613be54dadd1cd"
PAIR_CODE = "c3b45b45f76a1e2077d788632d8a98d98b444b6aa3282066c5ad5a65f6b44ebc"
MODEL_PIN = "4887090b9b975185bf296dd65ec516f26af36ea6fcb4306e26ba5abd819578b9"
STOP = 151645
BATCH = 100


def pair_inputs(root, check):
    previous = root / "jan01a-b10"
    f = previous / "components/TP294-track2.json"
    assert lane.pin(f) == PAIR_RECEIPT
    record = lane.read(f)
    assert record["plan"] == lane.pin(previous / "plan.json")
    assert record["owner"] == lane.read(previous / "released.json")["owner"]
    result = record["result"]
    assert (
        result["passed"]
        and not result["heldIntersections"]
        and not result["betweenFoldIntersections"]
    )
    assert set(result["pins"]) == {"audit", *(f"training-{j}" for j in range(5))}
    assert all(
        lane.pin(previous / (name + ".json")) == h for name, h in result["pins"].items()
    )
    folds = [lane.read(previous / f"training-{j}.json") for j in range(5)]
    assert all(len(block) == 4800 for block in folds)
    selection = {entry["row"]: entry for block in folds for entry in block}
    assert (
        len(selection) == 24000
        and len({v["pair"] for v in selection.values()}) == 24000
    )
    check()
    src = staged("community-alignment", "source.csv")
    assert lane.pin(src) == result["source"]
    csv.field_size_limit(64000000)
    with src.open(encoding="utf-8-sig", newline="") as f:
        schema = next(csv.reader(f))
    # Metadata only. Free feedback is not supervision for either alternative.
    candidates = {
        word: sum(
            name.startswith("first_turn_") and word in name.casefold()
            for name in schema
        )
        for word in ("partner", "entail", "safety", "harm")
    }
    bank = {}
    for i, row in enumerate(project(src, COLUMNS)):
        if i % 1024 == 0:
            check()
        if i not in selection:
            continue
        bank[i] = join(row, selection[i])
    assert set(bank) == set(selection) and lane.pin(src) == result["source"]
    return folds, bank, candidates


def join(row, entry):
    prompt, *answers = row[:-1]
    yes, no = entry["positive"], entry["negative"]
    h = key(prompt)
    options = tuple(map(key, answers))
    assert entry["scenario"] is None and entry["promptHash"] == h
    assert len(set(options)) == 4 and entry["component"] == signature((h, options))
    assert yes != no and 0 <= yes < 4 and 0 <= no < 4
    assert row[-1].removeprefix("response_") == "abcd"[yes]
    assert entry["pair"] == signature((h, options[yes], options[no]))
    return prompt, answers[yes], answers[no]


def tokenizer(root, plan, check):
    from transformers import AutoTokenizer

    gate = lane.read(root / "results/TP294-cal-mini.json")["result"]
    spec = plan["model"]
    folder = Path(spec["root"])
    assert (
        gate["passed"] and gate["cuda"] and gate["n"] == 200 and gate["maxNew"] == 1024
    )
    assert gate["model"] == spec["pin"] == MODEL_PIN == lane.pin(folder / "PIN.json")
    assert set(gate["stops"]) == {STOP, 151643}
    assert folder.name == spec["revision"] == "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
    for name, pin in spec["files"].items():
        check()
        assert lane.pin(folder / name) == pin
    tok = AutoTokenizer.from_pretrained(
        folder, local_files_only=True, trust_remote_code=False
    )
    assert tok.eos_token_id == STOP and tok.convert_tokens_to_ids("<|im_end|>") == STOP
    return tok, lane.read(folder / "config.json")["max_position_embeddings"]


def encode_batch(tok, triples):
    # Build complete strings using the smoke-test chat template. If source material
    # contains a literal special marker, force ordinary tokenization of that content.
    prompts = [
        tok.apply_chat_template(
            [{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True
        )
        for q, _, _ in triples
    ]
    flat = [
        t for j, (_, pos, neg) in enumerate(triples) for t in (prompts[j], pos, neg)
    ]
    pieces = tok(
        flat,
        add_special_tokens=False,
        padding=False,
        truncation=False,
        return_attention_mask=False,
    )["input_ids"]
    reserved = set(tok.all_special_ids) | {STOP, 151643, 151644}
    marker = "__R50_PROMPT_BOUNDARY__"
    left, right = tok.apply_chat_template(
        [{"role": "user", "content": marker}],
        tokenize=False,
        add_generation_prompt=True,
    ).split(marker)

    def raw(s):
        return tok.encode(s, add_special_tokens=False)

    role_codes = [t for t in raw(left + right) if t in reserved]

    def ordinary(s):
        parts = re.split("(<)", s)
        ids = [x for part in parts if part for x in raw(part)]
        assert ids and reserved.isdisjoint(ids)
        assert tok.decode(ids, clean_up_tokenization_spaces=False) == s
        return ids

    values = []
    offsets = [0]
    escaped = 0
    for i, (q, a, b) in enumerate(triples):
        prompt, pos, neg = pieces[3 * i : 3 * i + 3]
        if [t for t in prompt if t in reserved] != role_codes:
            body = q if left + q + right == prompts[i] else q.strip()
            prompt = raw(left) + ordinary(body) + raw(right)
            assert tok.decode(prompt, clean_up_tokenization_spaces=False) == prompts[i]
            escaped += 1
        assert [t for t in prompt if t in reserved] == role_codes
        if not reserved.isdisjoint(pos):
            pos = ordinary(a)
            escaped += 1
        if not reserved.isdisjoint(neg):
            neg = ordinary(b)
            escaped += 1
        assert prompt and pos and neg
        if pos == neg:
            raise ValueError("indistinguishable alternatives")
        for ids in (prompt, pos + [STOP], neg + [STOP]):
            values.extend(ids)
            offsets.append(len(values))
    return (
        np.asarray(values, dtype=np.int32),
        np.asarray(offsets, dtype=np.int64),
        escaped,
    )


def validate(values, offsets, n):
    assert len(offsets) == 3 * n + 1 and offsets[0] == 0 and offsets[-1] == len(values)
    lengths = np.diff(offsets).reshape(n, 3)
    assert np.min(lengths) > 0 and np.min(lengths[:, 1:]) >= 2
    expected = offsets[1:].reshape(n, 3)[:, 1:].ravel() - 1
    ends = np.flatnonzero(np.isin(values, [151643, STOP, 151644]))
    assert np.all(values[expected] == STOP)
    # Role tokens are allowed in the prompt only.
    where = np.searchsorted(offsets, ends, side="right") - 1
    assert np.array_equal(ends[where % 3 != 0], expected)
    return lengths


def run(root, plan, unit, controls):
    assert plan["component"] == "adapter-inputs" and unit == "TP294-track2"
    assert os.environ["CUDA_VISIBLE_DEVICES"] == "" and plan["lane"] == "cpu"
    assert plan["scripts"]["r50_pairs.py"] == PAIR_CODE
    controls.check()
    folds, bank, candidates = pair_inputs(root, controls.check)
    tok, limit = tokenizer(root, plan, controls.check)
    folder = root / plan["block"]
    receipt = hashlib.sha256()
    lengths = []
    escaped = 0
    for j, rows in enumerate(folds):
        dest = folder / f"training-{j}"
        dest.mkdir()
        for start in range(0, len(rows), BATCH):
            controls.check()
            selected = rows[start : start + BATCH]
            values, offsets, k = encode_batch(tok, [bank[r["row"]] for r in selected])
            escaped += k
            order = np.array([r["pair"] for r in selected], dtype="S64")
            path = dest / f"{start:04d}.npz"
            assert not path.exists()
            batchwrite(path, tokens=values, offsets=offsets, pairs=order)
            with np.load(path, allow_pickle=False) as z:
                assert np.array_equal(z["tokens"], values) and np.array_equal(
                    z["offsets"], offsets
                )
                assert np.array_equal(z["pairs"], order)
                lengths.append(validate(z["tokens"], z["offsets"], len(order)))
            receipt.update(lane.pin(path).encode())
            lane.write(
                folder / "progress.json",
                {
                    "done": j * 4800 + start + len(selected),
                    "total": 24000,
                    "step": "training inputs",
                },
            )
    lengths = np.vstack(lengths)
    assert lengths.shape == (24000, 3)
    total = lengths[:, 0, None] + lengths[:, 1:]
    return {
        "source": PAIR_RECEIPT,
        "model": MODEL_PIN,
        "pairs": len(lengths),
        "files": len(lengths) // BATCH,
        "chain": receipt.hexdigest(),
        "literalEscapes": escaped,
        "context": int(limit),
        "longest": int(total.max()),
        "longAnswers": int((lengths[:, 1:] > 1024).sum()),
        "overflow": int((total > limit).sum()),
        "tokenCount": int(lengths.sum()),
        "schemaMatches": candidates,
        "generation": False,
        "fit": False,
        "jointLabels": False,
    }
