"""Round 48 identity, prerequisites and live safety. No study clock."""

import hashlib
import json
import shutil
from pathlib import Path

IDENTITY = "r48/dec29a"
PACKET = "1da09f9bbe196e8793d650342d4f211ecd16051761a8fddd109b6985fa80ede6"
END = None


def check(root, block, shared=()):
    root = Path(root).resolve()
    if root.parts[-2:] != ("r48", "dec29a") or not block.startswith("dec29a-"):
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
        hashlib.sha256(("dec29a:" + label).encode()).digest()[:8], "big"
    )
