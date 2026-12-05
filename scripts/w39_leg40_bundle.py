"""Install the curator's immutable Round 40 bundle beside the earlier operators."""

import hashlib
import io
import os
import sys
import zipfile
from pathlib import Path, PurePosixPath

BUNDLE_PIN = "9a4e7b567e5a14dbc938ef63043599f61c2de434453e79a3e1892ab6f5991b02"
PACKET_PIN = "09e18c80e1711748708328d9a85a66e5ff3c4924be414500ab5b95131538135e"
HANDOFF_PIN = "0d706c455c4b6e7362907afb143c74de9158606a90d51aa29d4c404d4a217cbb"


def unpack(week, archive, *, pin=BUNDLE_PIN, folder="bundle40", prefix="PREFLIGHT_2026-12-03",
           handoff="THEORY_HANDOFF_R40.md", handoff_pin=HANDOFF_PIN):
    blob = archive.read_bytes()
    if hashlib.sha256(blob).hexdigest() != pin:
        raise ValueError("Curator bundle hash differs")
    target = week.resolve() / folder
    if target.resolve() != target:
        raise ValueError("Redirected bundle directory")
    files = {}
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for member in z.infolist():
            name = PurePosixPath(member.filename)
            if (
                name.parts[0] != prefix
                or ".." in name.parts
                or "\\" in member.filename
                or ":" in member.filename
                or member.external_attr >> 28 == 10
            ):
                raise ValueError("Unexpected bundle member")
            if member.is_dir():
                continue
            rel = name.relative_to(prefix)
            path = target / rel
            if not path.resolve().is_relative_to(target) or rel in files:
                raise ValueError("Duplicate or external bundle path")
            data = z.read(member)
            files[rel] = hashlib.sha256(data).hexdigest()
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                if path.read_bytes() != data:
                    raise ValueError(f"Saved bundle member differs: {rel}")
            else:
                with path.open("xb") as f:
                    f.write(data)
    if files[PurePosixPath(handoff)] != handoff_pin:
        raise ValueError("Handoff differs from the bundle")
    print(
        f"{len(files)} bundle files verified, {len(list((target / 'ops').glob('op_*.py')))} operators"
    )


def use_operators(week):
    new, old = (
        str((week / folder / "ops").resolve()) for folder in ("bundle40", "bundle")
    )
    for folder in (new, old):
        if folder in sys.path:
            sys.path.remove(folder)
    sys.path[:0] = [new, old]
    for name, module in sys.modules.copy().items():
        if (
            name.startswith("op_")
            and (Path(new) / (name + ".py")).is_file()
            and Path(module.__file__).resolve().parent != Path(new)
        ):
            raise RuntimeError(f"Already imported another bundle's {name}")
    os.environ["PYTHONPATH"] = os.pathsep.join(
        [new, old, os.environ.get("PYTHONPATH", "")]
    )
    return Path(new)


if __name__ == "__main__":
    unpack(Path(sys.argv[1]), Path(sys.argv[2]))
