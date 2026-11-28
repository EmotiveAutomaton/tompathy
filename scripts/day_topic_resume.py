"""Resume the independent TP80 calculation after the verified November 28 memory stop."""

import hashlib
import json
from pathlib import Path

ORIGINAL = "98fd67dcf956b3138432deada77cb4c24b1b1174269bf22fd353784d837921b9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def preservation(day):
    old = day / "TP80-a"
    proof = read(old / "exit-verification.json")
    progress = read(old / "progress.json")
    if (
        sha(day / "TP80-plan.json") != ORIGINAL
        or not all(
            proof.get(k) is True
            for k in (
                "nativeExited",
                "releaseMatches",
                "sharedLeaseAbsent",
                "localLeaseAbsent",
            )
        )
        or "Resource gate" not in read(old / "failed.json")["reason"]
        or progress["build"] != "b"
        or progress["completedRotations"] != 700
        or progress["latest"] != "rot-b-0675.npz"
        or progress["latestPin"] != sha(old / progress["latest"])
    ):
        raise ValueError("TP80 stop, release or last completed rotation differs")
    names = {
        "owner.json",
        "released.json",
        "failed.json",
        "progress.json",
        "input.json",
        "build-a.json",
        "exit-verification.json",
    }
    for build, rows in (("a", 1000), ("b", 700)):
        names.update(f"rot-{build}-{start:04d}.npz" for start in range(0, rows, 25))
    if {p.name for p in old.iterdir()} != names:
        raise ValueError(
            "Unexpected TP80 evidence or partial block in the stopped attempt"
        )
    return {
        "originalPlan": ORIGINAL,
        "preserved": {k: sha(old / k) for k in sorted(names)},
    }


def resume(out, check):
    import numpy as np
    from day_topic_inputs import load
    from day_topic_verify import rebuild
    from word_table_lane import write

    day = out.parent
    original = day / "TP80-a"
    cfg = read(day / "TP80-confirm-plan.json")
    for k, value in preservation(day).items():
        if cfg[k] != value:
            raise ValueError("Frozen first-attempt evidence changed")
    args = load(check)
    if args[0] != read(original / "input.json"):
        raise ValueError("TP80 continuation inputs differ")
    saved = {}
    for name, digest in cfg["preserved"].items():
        if not (name.startswith("rot-") or name in ("input.json", "build-a.json")):
            continue
        check()
        raw = (original / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("TP80 source changed before copy")
        with (out / name).open("xb") as f:
            f.write(raw)
        if sha(out / name) != digest:
            raise ValueError("TP80 copy differs")
        if name.startswith("rot-b-"):
            with np.load(out / name, allow_pickle=False) as f:
                block = f["rows"]
            if block.shape != (25, 6) or not np.isfinite(block).all():
                raise ValueError("Invalid saved independent rotation block")
            saved[int(Path(name).stem.split("-")[-1])] = block
    first = read(out / "build-a.json")
    second = rebuild(out, check, *args, 1000, saved_blocks=saved)
    write(out / "build-b.json", second)
    return args[0], [first, second]
