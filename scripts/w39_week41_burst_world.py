"""Run the bundle's pause worlds with the number of sessions containing a usable boundary."""

import csv
import importlib.util
import os

import word_table_lane as lane
from rapid_gpu import require_pin


def measure(week, check):
    intake = week / "cards/TP135-intake/result.json"
    real = lane.read(intake)
    count = real["writersWithEligibleBoundary"]
    sessions = real["sessionsWithEligibleBoundary"]
    if (count, sessions) != (61, 1309):
        raise ValueError("Boundary roster differs")
    test = lane.read(week / "week41/selftests/bursts.json")
    program = week / "bundle41/pf_bursts.py"
    require_pin(program.parent / "ops/op_bursts.py", test["sha256"])
    if not test["passed"]:
        raise ValueError("Pause operator selftest failed")
    spec = importlib.util.spec_from_file_location("bundle41_burst_world", program)
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    if (sim.W, sim.S, sim.N_REP, sim.B, sim.NSH) != (61, 23, 12, 200, 25):
        raise ValueError("Unexpected bundle simulation settings")
    sim.W, sim.S = count, round(sessions / count)
    folder = week / "cards/TP158-TP135"
    table = folder / "simulation.tsv"
    original = sim.one
    pins = {
        "script": lane.pin(program),
        "operator": test["sha256"],
        "intake": lane.pin(intake),
    }
    done = 0

    def one(rng, kind, size, rep):
        nonlocal done
        check()
        ci = sim.CELLS.index((kind, size))
        target = folder / f"world-{ci:02}-{rep:02}.json"
        key = {"pins": pins, "shape": [sim.W, sim.S], "cell": ci, "rep": rep}
        if not target.exists():
            value = original(rng, kind, size, rep)
            lane.write(target, {"binding": key, "result": value})
        saved = lane.read(target)
        if saved["binding"] != key:
            raise ValueError("Saved constructed world differs")
        done += 1
        lane.write(
            folder / "progress.json",
            {"rows": done, "total": len(sim.CELLS) * sim.N_REP},
        )
        return saved["result"]

    sim.one = one
    os.environ["PF_OUT"] = str(table)
    sim.main()
    with table.open(encoding="utf8") as stream:
        rows = list(
            csv.DictReader(
                (line for line in stream if not line.startswith("#")), delimiter="\t"
            )
        )
    if (
        len(rows) != len(sim.CELLS)
        or [(r["world"], float(r["d"])) for r in rows] != sim.CELLS
        or done != 120
    ):
        raise ValueError("Incomplete pause simulation")
    return {
        "pins": pins,
        "peopleInSource": count,
        "eligibleSessions": sessions,
        "simulatedSessionsPerWriter": sim.S,
        "shapeRule": "Round the source mean of sessions with at least one eligible boundary. The source contains 1,309 such sessions across 61 writers; its usable count for the final within-session correlation is smaller.",
        "simulationPin": lane.pin(table),
        "rows": rows,
    }
