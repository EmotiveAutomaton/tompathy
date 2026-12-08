"""Evaluate every bundle world at the measured need-mark and Q57 source shapes."""

import csv
import importlib.util
import os
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin


def with_shapes(source, shapes):
    # The bundle has three separate shape selectors, one for each table.
    for old, new in (
        ("SHAPES = [(852, 150), (2000, 40)]", "SHAPES = " + repr(shapes)),
        ("enumerate([(852, 150), (300, 300)])", "enumerate(SHAPES)"),
        ("if match and (blk != 10 or W != 2000):", "if match and blk != 10:"),
    ):
        if source.count(old) != 1:
            raise ValueError("Original shape selector differs")
        source = source.replace(old, new)
    return source


def measure(week, check, *, unit="TP158-TP136"):
    import op_setpoint as op

    out = week / "cards" / unit
    source = week / "bundle41/pf_setpoint.py"
    require_pin(
        source, "1acad308f8800208297f57738313728bf5b1a9eedecd46f8397ea907c244e397"
    )
    proof = lane.read(week / "week41/selftests/setpoint.json")
    require_pin(Path(op.__file__), proof["sha256"])
    if not proof["passed"]:
        raise ValueError("Setpoint selftest failed")
    shapes = {}
    all_pins = {"bundleWorld": lane.pin(source), "operator": proof["sha256"]}
    sources = {
        "needs": week / "cards/TP136-needs/result.json",
        "topics": week / "cards/TP136-topics/result.json",
    }
    if unit == "TP158-TP136-needs-long":
        path = week / "week41/verified/46/TP136-needs-long.json"
        require_pin(
            path, "d60432da6b341d10cdffd79433a1ee6e73b3524a7b13df78082df8eca72abc08"
        )
        sources = {"needs-long": path}
    elif unit == "TP158-TP136-needs-W":
        path = week / "cards/TP154-TP136-needs-W/result.json"
        require_pin(
            path, "995837e8a8e9293deb0563ef0ccd0e74062812f022c5fcf482f769616ee2d01c"
        )
        sources = {"needs-W": path}
    elif unit != "TP158-TP136":
        raise ValueError("Unknown set-point calibration")
    for arm, path in sources.items():
        rec = lane.read(path)
        if rec["sourcePins"]["operator"] != proof["sha256"]:
            raise ValueError("Real study used a different operator")
        all_pins[arm] = lane.pin(path)
        if rec["eligibleWriters"] >= 20:
            shapes[arm] = (
                rec["eligibleWriters"],
                round(rec["eligibleOpenings"] / rec["eligibleWriters"]),
            )
    sample_shapes = list(dict.fromkeys(shapes.values()))
    if not sample_shapes:
        return {
            "shapeByArm": shapes,
            "pins": all_pins,
            "rows": {},
            "limit": "Neither table has twenty eligible writers.",
        }
    adapted = out / "source_shapes.py"
    code = with_shapes(source.read_text(encoding="utf8"), sample_shapes).encode("utf8")
    if not adapted.exists():
        with adapted.open("xb") as f:
            f.write(code)
    if adapted.read_bytes() != code:
        raise ValueError("The saved shape adaptation differs")
    spec = importlib.util.spec_from_file_location("registered_setpoint_world", adapted)
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    if sim.ops is not op or (sim.N_REP, sim.B, sim.NSH, sim.NSTR) != (10, 200, 30, 50):
        raise ValueError("Unexpected calibration settings")
    # Execute unchanged calls and retain every completed world. A resumption regenerates
    # the same source RNG stream and validates its binding before reusing the result.
    original = {k: getattr(op, k) for k in ("run", "drift")}
    ordinal = 0

    def wrap(kind):
        def saved(*args, **kwargs):
            nonlocal ordinal
            check()
            path = out / f"world-{ordinal:04}.json"
            binding = {
                "sources": all_pins,
                "ordinal": ordinal,
                "kind": kind,
                "seed": kwargs["seed"],
                "shape": list(args[2].shape),
                "block": kwargs["block"],
                "match": kwargs.get("match_stretches"),
            }
            if not path.exists():
                lane.write(
                    path, {"binding": binding, "table": original[kind](*args, **kwargs)}
                )
            result = lane.read(path)
            if result["binding"] != binding:
                raise ValueError("Different saved simulation")
            ordinal += 1
            lane.write(
                out / "progress.json",
                {"rows": ordinal, "total": 360 * len(sample_shapes)},
            )
            return result["table"]

        return saved

    try:
        for k in original:
            setattr(op, k, wrap(k))
        os.environ["PF_PART"] = "drift,main,match"
        os.environ["PF_OUT"] = str(out / "pf_setpoint.txt")
        sim.main()
    finally:
        for k, func in original.items():
            setattr(op, k, func)
    tables = {}
    for kind, expected in (("main", 18), ("match", 9), ("drift", 9)):
        p = out / ("pf_setpoint.txt" if kind == "main" else f"pf_setpoint_{kind}.txt")
        with p.open(encoding="utf8") as f:
            rows = list(
                csv.DictReader(
                    (line for line in f if not line.startswith("#")), delimiter="\t"
                )
            )
        if len(rows) != expected * len(sample_shapes) or any(
            int(r["N_REP"]) != 10 for r in rows
        ):
            raise ValueError("Incomplete constructed table")
        tables[kind] = rows
    if ordinal != 360 * len(sample_shapes):
        raise ValueError("Incomplete calibration")
    return {
        "shapeByArm": shapes,
        "pins": all_pins,
        "rows": tables,
        "worlds": ordinal,
        "shapeEdit": "Only the shape selectors in the three supplied tables changed. Each real table uses its eligible writers and rounded mean openings per writer. Main retains blocks 10 and 20, matched and drift retain block 10.",
    }
