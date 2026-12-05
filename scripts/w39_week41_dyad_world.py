"""Replay the registered dyad worlds at the verified 1,030-dialogue source shape."""

import csv
import importlib.util
import os
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin


def tables(path):
    with path.open(encoding="utf8") as f:
        return list(
            csv.DictReader(
                (line for line in f if not line.startswith("#")), delimiter="\t"
            )
        )


def measure(week, check):
    import op_dyad as op

    src = week / "cards/TP140-binding/result.json"
    binding = lane.read(src)
    test = lane.read(week / "week41/selftests/dyad.json")
    require_pin(Path(op.__file__), test["sha256"])
    source = week / "bundle41/pf_dyad.py"
    spec = importlib.util.spec_from_file_location("registered_dyad_world", source)
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    if (
        not test["passed"]
        or sim.od is not op
        or (sim.ND, binding["dialogues"], binding["roles"]) != (1030, 1030, 2060)
    ):
        raise ValueError("Dyad shape or operator differs")
    out = week / "cards/TP158-TP140"
    supplied = source.with_name("pf_dyad.txt")
    reference = tables(supplied)
    pins = {
        "source": lane.pin(src),
        "world": lane.pin(source),
        "operator": test["sha256"],
        "reference": lane.pin(supplied),
    }
    n = 0
    target = out / "simulation.tsv"
    originals = {key: getattr(op, key) for key in ("gap", "likeness")}

    def bind(key):
        def cached(*args, **kwargs):
            nonlocal n
            check()
            f = out / f"world-{n:04}.json"
            expected = {"pins": pins, "ordinal": n, "kind": key, "seed": kwargs["seed"]}
            if not f.exists():
                lane.write(
                    f, {"binding": expected, "result": originals[key](*args, **kwargs)}
                )
            saved = lane.read(f)
            if saved["binding"] != expected:
                raise ValueError("Saved constructed world differs")
            n += 1
            lane.write(
                out / "progress.json", {"rows": n, "total": len(reference) * sim.N_REP}
            )
            return saved["result"]

        return cached

    try:
        for key in originals:
            setattr(op, key, bind(key))
        os.environ["PF_OUT"] = str(target)
        sim.main()
    finally:
        for key, value in originals.items():
            setattr(op, key, value)
    actual = tables(target)
    if len(actual) != len(reference) or n != len(actual) * 40:
        raise ValueError("Incomplete calibration")
    return {
        "pins": pins,
        "dyads": sim.ND,
        "worlds": n,
        "rows": actual,
        "replayDifferentCells": sum(
            a != b for a, b in zip(actual, reference, strict=True)
        ),
        "shapeEdit": "The original one-bargain dyad shape exactly matches the observed 1,030 dialogues. No shape edit was necessary. The bundle's repeated-rater comparison worlds are included as constructed references only; the negotiation data do not provide repeat raters across bargains.",
    }
