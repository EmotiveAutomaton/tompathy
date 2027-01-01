"""Round 50 Stage 0 identity, prerequisites and live safety. No study clock."""

import hashlib
import json
import shutil
from pathlib import Path

IDENTITY = "r50/jan01a"
PACKET = "d46e406a9a34d5cca8f177589ffbaf11c4037b8364eae8cc8cf0a64896f86ea7"
END = None


def check(root, block, shared=()):
    root = Path(root).resolve()
    if root.parts[-2:] != ("r50", "jan01a") or not block.startswith("jan01a-"):
        raise ValueError("Wrong study identity")
    if Path(block).name != block or "/" in block or "\\" in block:
        raise ValueError("Wrong block identity")
    binding = json.loads((root / "qualification.json").read_bytes())
    if binding.get("phase") != "stage0" or (root / "STAGE1").exists():
        raise RuntimeError("Wrong qualification phase")
    if (binding["identity"], binding["packet"], binding["end"]) != (
        IDENTITY,
        PACKET,
        None,
    ):
        raise ValueError("Registration mismatch")
    if binding["lock"] != hashlib.sha256(Path(__file__).read_bytes()).hexdigest():
        raise ValueError("Lock mismatch")
    for directory in (root.parent, root, root / block, *shared):
        for name in ("STOP", "SAFETY_STOP"):
            if (Path(directory) / name).exists():
                raise RuntimeError("Owner or safety stop")
    if shutil.disk_usage(root).free < 20 * 2**30:
        raise RuntimeError("Research disk floor")


def seed(label):
    return int.from_bytes(
        hashlib.sha256(("jan01a:" + label).encode()).digest()[:8], "big"
    )
