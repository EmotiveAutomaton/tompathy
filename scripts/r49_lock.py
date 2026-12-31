"""Round 49 identity, prerequisites and live safety. No study clock."""

import hashlib
import json
import shutil
from pathlib import Path

IDENTITY = "r49/dec30a"
PACKET = "98d86961a47c8e09cbc1cbc00f4e3a37c27363941cf24325ffdca85f93d186b3"
END = None


def check(root, block, shared=()):
    root = Path(root).resolve()
    if root.parts[-2:] != ("r49", "dec30a") or not block.startswith("dec30a-"):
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
        hashlib.sha256(("dec30a:" + label).encode()).digest()[:8], "big"
    )
