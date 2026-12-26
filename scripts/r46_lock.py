"""Round 46 identity, prerequisites and live safety. No study clock."""

import hashlib
import json
import shutil
from pathlib import Path

IDENTITY = "r46/dec26a"
PACKET = "62ce9e89f064f8905d8ed20b214ce453223ad4a870bfe797def42252d3891935"
END = None


def check(root, block, shared=()):
    root = Path(root).resolve()
    if root.parts[-2:] != ("r46", "dec26a") or not block.startswith("dec26a-"):
        raise ValueError("Wrong study identity")
    if Path(block).name != block or "/" in block or "\\" in block:
        raise ValueError("Wrong block identity")
    binding = json.loads((root / "registration.json").read_bytes())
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
        hashlib.sha256(("dec26a:" + label).encode()).digest()[:8], "big"
    )
