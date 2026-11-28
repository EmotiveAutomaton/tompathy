"""Make a source-only TP81 snapshot. Never copy a corpus or an existing run directory."""

import argparse
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--card",
        choices=(
            "TP81",
            "TP83",
            "TP81-family",
            "TP85-short",
            "TP81-family-confirm",
            "TP86-inputs",
        ),
        default="TP81",
    )
    card = parser.parse_args().card
    day = Path(".local/day-20261128")
    dst = day / (card + "-plan.json")
    if dst.exists():
        raise FileExistsError("Preserve the registered plan")
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    root = day / "cpu-code" / rev
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", rev, "scripts", "engine/tompathy_engine"]
    )
    pins = {}
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        for item in bundle.infolist():
            name = Path(item.filename)
            if name.suffix != ".py" or name.is_absolute() or ".." in name.parts:
                continue
            file = root / name
            file.parent.mkdir(exist_ok=True, parents=True)
            raw = bundle.read(item)
            if file.exists():
                if file.read_bytes() != raw:
                    raise ValueError("Existing source snapshot differs")
            else:
                with file.open("xb") as f:
                    f.write(raw)
            pins[name.as_posix()] = hashlib.sha256(raw).hexdigest()

    def pin(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()

    cfg = {
        "commit": rev,
        "code": pins,
        "packetPin": pin("TOMPATHY_0.3_ENGINE_ONE_DAY_PACKET_2026-11-28.md"),
        "card": card,
        "protocolPin": pin(
            f"docs/exchange/result-sheets/{card.removesuffix('-confirm').removesuffix('-inputs')}.md"
        ),
        "cutoffUnix": 1795968000,
    }
    prior = {
        "TP83": "TP81",
        "TP81-family": "TP83",
        "TP85-short": "TP83",
        "TP81-family-confirm": "TP85-short",
        "TP86-inputs": "TP85-short",
    }.get(card)
    if prior:
        cfg["predecessorPlan"] = pin(day / (prior + "-plan.json"))
    if card == "TP81-family-confirm":
        stopped = day / "TP81-family-a"
        if (stopped / "complete.json").exists() or (stopped / "counts-b.json").exists():
            raise ValueError("Completed count work must be preserved")
        cfg["preserved"] = {
            name: pin(stopped / name)
            for name in (
                "counts-a.json",
                "build-a.json",
                "input.json",
                "failed.json",
                "owner.json",
                "released.json",
                "exit-verification.json",
            )
        }
    dst.write_text(
        json.dumps(cfg, sort_keys=True) + "\n", encoding="utf8", newline="\n"
    )
    print(rev, pin(dst))


if __name__ == "__main__":
    main()
