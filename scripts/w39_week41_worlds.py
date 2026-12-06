"""Run a bundle-made topic world at an observed source shape inside the guarded CPU unit."""

import csv
import importlib.util
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import word_table_lane as lane
from w39_rosters import staged
from w39_source import SUPPORT, WAVES


def child(program, target, count, per_writer, sizes):
    spec = importlib.util.spec_from_file_location("bundle41_world", program)
    simulation = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(simulation)
    simulation.SHAPES = [(count, per_writer, sizes)]
    os.environ["PF_OUT"] = str(target)
    simulation.main()


def measure(week, name, check):
    source = name.rsplit("-", 1)[1]
    if source in ("talk", "forum"):
        manifest = week / f"week41/inputs/{source}-tp141-shape.json"
        shape = lane.read(manifest)
        histogram = {int(k): int(n) for k, n in shape["histogram"].items()}
        minimum = 20 if source == "talk" else 5
        if (
            min(histogram) < minimum
            or min(histogram.values()) < 1
            or sum(histogram.values()) != shape["people"]
            or sum(k * n for k, n in histogram.items()) != shape["texts"]
        ):
            raise ValueError("Source count histogram does not reproduce")
        counts = dict(
            enumerate(value for value, n in histogram.items() for _ in range(n))
        )
    elif source == "events":
        import numpy as np
        from rapid_gpu import require_pin

        manifest = week / "copies/carry/manifest.json"
        marks = manifest.parent / "envent-mark.npz"
        require_pin(marks, lane.read(manifest)["files"][marks.name])
        with np.load(marks, allow_pickle=False) as saved:
            counts = Counter(saved["writer"].tolist())
    elif source == "negotiation":
        from w39_week41_dyads import turn_roles

        manifest = week / "leg40/inputs/Q62-source/done.json"
        _, people = turn_roles(week)
        counts = Counter(people.tolist())
    elif source == "stories":
        from w39_week41_story_traits import story_roster

        folder, _, full, _, who, _, consistent = story_roster(week)
        manifest = folder / "receipt.json"
        counts = Counter(int(i) for i in who if consistent[i])
        if len(counts) != 2589 or len(full) != 2779:
            raise ValueError("Story calibration roster differs")
    else:
        dataset = {"waves": WAVES, "support": SUPPORT}[source]
        manifest = week / "sources" / (dataset + ".json")
        counts = Counter(r["writer"] for r in staged(week, dataset))
    count, texts = len(counts), sum(counts.values())
    expected = {"waves": (1152, 7299), "events": (2379, 6600), "support": (1104, 1104)}
    if source in expected and (count, texts) != expected[source]:
        raise ValueError("Calibration and registered source counts differ")
    per_writer = round(texts / count)
    sizes = (
        [8, 16]
        if source == "stories"
        else ([8, 16, 32] if source == "support" else [16, 32])
    )
    if source in ("negotiation", "talk", "forum"):
        sizes = [32, 8, 16]
    bundle = week / "bundle41"
    test = lane.read(week / "week41/selftests/topics_extra.json")
    if (
        not test["passed"]
        or lane.pin(bundle / "ops/op_topics_extra.py") != test["sha256"]
    ):
        raise ValueError("Topic operator has not passed its own selftest")
    program = bundle / "pf_topics_extra.py"
    out = week / "cards" / name
    table = out / "simulation.tsv"
    with (out / "simulation.log").open("ab") as log:
        env = dict(
            os.environ,
            PF_NREP="6",
            OMP_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
            MKL_NUM_THREADS="1",
        )
        with subprocess.Popen(
            [
                sys.executable,
                "-B",
                __file__,
                str(program),
                str(table),
                str(count),
                str(per_writer),
                *map(str, sizes),
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            env=env,
        ) as proc:
            try:
                while proc.poll() is None:
                    check()
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        continue
                if proc.returncode != 0:
                    raise RuntimeError("Bundle simulation failed; see private log")
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait()
    with table.open(encoding="utf8") as f:
        rows = list(
            csv.DictReader(
                (line for line in f if not line.startswith("#")), delimiter="\t"
            )
        )
    if len(rows) != 17 * len(sizes) or {
        (int(r["W"]), int(r["T"]), int(r["k"]), int(r["N_REP"])) for r in rows
    } != {(count, per_writer, k, 6) for k in sizes}:
        raise ValueError("Incomplete table of made worlds")
    selection = {}
    for k in sizes:
        cells = sorted(
            (r for r in rows if int(r["k"]) == k and r["source"] == "TOPICS"),
            key=lambda r: float(r["size"]),
        )
        first = next((r for r in cells if float(r["ta_met"]) >= 0.8), None)
        selection[str(k)] = (
            None
            if first is None
            else {
                "plantedSize": float(first["size"]),
                "medianGain": float(first["med_bme"]),
            }
        )
    return {
        "peopleInSource": count,
        **(
            {"sourceUnit": "dialogue-local roles; distinct people unknown"}
            if source == "negotiation"
            else {}
        ),
        "peopleInSimulation": 0,
        "sourceReceiptPin": lane.pin(manifest),
        "observedTexts": texts,
        "observedTextsPerPersonHistogram": dict(
            sorted(Counter(counts.values()).items())
        ),
        "worldScriptPin": lane.pin(program),
        "operatorPin": test["sha256"],
        "tablePin": lane.pin(table),
        "shapeEdit": f"Only SHAPES was set to {[(count, per_writer, sizes)]}. The fixed number of texts per simulated writer is the source mean rounded to the nearest integer. Six repetitions retain the script’s seed-by-shape-position rule.",
        "topicsOnlyMarginByK": selection,
        "rows": rows,
    }


if __name__ == "__main__":
    child(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        int(sys.argv[3]),
        int(sys.argv[4]),
        [int(k) for k in sys.argv[5:]],
    )
