"""Round 43 identity, prerequisites and live safety. No study clock."""

import hashlib
import json
import shutil
from pathlib import Path

IDENTITY = "r43/dec21a"
PACKET = "3d9ce07b7aec7ee620e08080b04ec3e434515772b216c3ba285e2dad46212893"
END = None


def check(root, block, shared=()):
    root = Path(root).resolve()
    if root.parts[-2:] != ("r43", "dec21a") or not block.startswith("dec21a-"):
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
        hashlib.sha256(("dec21a:" + label).encode()).digest()[:8], "big"
    )
