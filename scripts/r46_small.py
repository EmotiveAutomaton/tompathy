"""Frozen base-model intake and matched prompt construction for Round 46 Tier 2."""

import hashlib
import json
from pathlib import Path

import r46_gpu as g
from r46_lock import seed

# Bind the original unmodified model manifests, independent of any later conversion.
MODELS = {
    "qwen": (
        "Qwen/Qwen2.5-0.5B",
        "060db6499f32faf8b98477b0a26969ef7d8b9987",
        "7612cbcd48959ed57557d659d6aa3961a8c9e210fd9e4c76f7a8923c1b6a2e8f",
        "Qwen2ForCausalLM",
        32768,
    ),
    "smol": (
        "HuggingFaceTB/SmolLM2-360M",
        "f8027fd0eaeea54caa13c31d31b9fdc459c38b49",
        "b1b01b99b2753ac2c68fe6747cda77cfe6ffa68aae4eb09ab7130682d7dba8b5",
        "LlamaForCausalLM",
        8192,
    ),
}
FILES = {
    "config.json",
    "generation_config.json",
    "model.safetensors",
    "merges.txt",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
}


def verified(base, key, check):
    """Read exactly the original manifest, config, tokenizer and safetensors."""
    model, revision, expected, arch, width = MODELS[key]
    base = Path(base)
    folder = base / key
    if folder.resolve(strict=True) != folder:
        raise ValueError("Redirected model folder")
    allowed = FILES | ({"special_tokens_map.json"} if key == "smol" else set())
    actual = {p.name for p in folder.iterdir()}
    if actual != allowed | {"manifest.json"}:
        raise ValueError("Unexpected CPU model inventory")
    for p in folder.iterdir():
        if not p.is_file() or p.resolve(strict=True) != p:
            raise ValueError("Indirect model asset")
    doc = json.loads((folder / "manifest.json").read_bytes())
    if (
        g.h(doc) != expected
        or doc["model"] != model
        or doc["revision"] != revision
        or set(doc["files"]) != allowed
    ):
        raise ValueError("Unregistered model manifest")
    for name, pin in doc["files"].items():
        check()
        with (folder / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError("Changed model asset")
    cfg = json.loads((folder / "config.json").read_bytes())
    if cfg["architectures"] != [arch] or cfg["max_position_embeddings"] != width:
        raise ValueError("Unexpected context or architecture")
    return expected


def requests(i, study, row, multi):
    """Match Q105 treatment and slot seeds. Read only the public case field."""
    if study not in (268, 269) or type(multi) is not bool:
        raise ValueError("Unexpected input to small-model comparison")
    if not isinstance(row["text"], str) or not row["text"].strip():
        raise ValueError("Empty case")
    modes = g.TURN if study == 268 else g.SAFE
    out = {}
    for j, label in enumerate(g.shuffled(modes, f"Q105:{i}")):
        rule = g.SINGLE if label == "branch" and not multi else modes[label]
        case = g.payload({"case": row["text"]})
        text = f"Instructions\n{g.COMMON} {rule}\n\nUser\n{case}\n\nAssistant\n"
        out[label] = (text, seed(f"Q105-{i}-{j}") % 2147483647)
    return out


def fits(lengths, study, key):
    """Withhold the entire matched menu if one full prompt would be clipped."""
    labels = {268: g.TURN, 269: g.SAFE}[study]
    if set(lengths) != set(labels) or any(
        type(v) is not int or v < 1 for v in lengths.values()
    ):
        raise ValueError("Incomplete prompt lengths")
    return max(lengths.values()) + 340 <= MODELS[key][-1]
