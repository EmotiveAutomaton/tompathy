"""Replay TP162's vote simulation at the registered second draw's battle count."""
import importlib.util
import os
import sys
from pathlib import Path

import word_table_lane as lane
from rapid_gpu import require_pin

SIMULATION = "5262d8ff250ab66a8fa04fa8490cc9a6dae0fb95dec1c4cd650c97d6255bc4c8"
OPERATOR = "7f16c194767f07b6ba77663355316467f3a4e3677aab8ecdc5dbb129e030cc06"


def margins(table):
    found = {}
    for rate in (.05, .10):
        cells = sorted((r for r in table if r["world"] == "PRAISE" and float(r["prev"]) == rate
                        and int(r["covs"]) == 1), key=lambda r: float(r["odds_planted"]))
        if [float(r["odds_planted"]) for r in cells] != [1., 1.1, 1.2, 1.5, 2.]:
            raise ValueError("Missing registered planted-odds grid")
        if any(int(r["N_REP"]) != 20 for r in cells):
            raise ValueError("Incomplete vote-simulation replicates")
        recovered = next((r for r in cells if float(r["odds_planted"]) > 1. and float(r["met"]) >= .8), None)
        found[f"{rate:.2f}"] = None if recovered is None else {
            "plantedOdds": float(recovered["odds_planted"]), "logOddsMargin": float(recovered["med_beta"]),
            "met": round(20 * float(recovered["met"])), "worlds": 20,
        }
    return found


def calibrate(week, dest):
    from w39_week42_topup_battles import FIRST

    parent = week / "cards/TP179-draw/result.json"
    draw = lane.read(parent)
    meta = week / "week42/inputs/arena-second/source.json"
    require_pin(meta, draw["drawPin"])
    src = lane.read(meta)
    if src != draw["source"] or src["firstDrawPin"] != FIRST or src["battles"] != 20000:
        raise ValueError("The bound second-draw census differs")
    script = week / "bundle41/pf_votes.py"
    operator = week / "bundle41/ops/op_votes.py"
    require_pin(script, SIMULATION)
    require_pin(operator, OPERATOR)
    qualification = week / "week41/selftests/votes.json"
    proof = lane.read(qualification)
    if not proof["passed"] or proof["sha256"] != OPERATOR:
        raise ValueError("Vote operator qualification differs")
    spec = importlib.util.spec_from_file_location("tp179_pf_votes", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if Path(module.op_votes.__file__).resolve() != operator.resolve():
        raise ValueError("Unexpected vote operator on import path")
    pins = {"simulation": SIMULATION, "operator": OPERATOR, "drawReceipt": lane.pin(parent),
            "drawManifest": lane.pin(meta), "qualification": lane.pin(qualification)}
    table = []
    for i, cell in enumerate(module.cells()):
        if cell[1] != src["battles"]:
            continue
        output = dest / f"cell-{i:02d}.json"
        binding = {"pins": pins, "cellIndex": i, "cell": list(cell)}
        if not output.exists():
            # Keep the original cell index in the generator's seed, including gaps between retained cells.
            row = dict(zip(module.COLS, (module.fmt(x) for x in module.run_cell(i, cell)), strict=True))
            lane.write(output, {"binding": binding, "row": row})
        saved = lane.read(output)
        if saved["binding"] != binding:
            raise ValueError("Vote-simulation checkpoint belongs to another cell or draw")
        table.append(saved["row"])
        lane.write(dest / "progress.json", {"testedCells": len(table), "total": 17})
    if len(table) != 17:
        raise ValueError("Unexpected simulation-cell census")
    lines = ["\t".join(module.COLS), *("\t".join(r[k] for k in module.COLS) for r in table)]
    data = ("\n".join(lines) + "\n").encode()
    from w39_week42_delivery import put
    path = dest / "pf_votes.tsv"
    put(path, data)
    limit = "The draw has 20,000 battles. The source simulation has two registered mark prevalences at this size. " \
            "Q90 determines which applies to each eligible fit. The empirical threshold is the larger of .187 and its calibrated margin."
    lane.write(dest / "calibration.json", {"rows": table, "margins": margins(table), "pins": pins,
                                          "tablePin": lane.pin(path), "battles": src["battles"], "limit": limit})


def measure(week, dest, check):
    from w39_cpu import guarded_child

    outfile = dest / "calibration.json"
    if not outfile.exists():
        command = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), str(dest)]
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        if guarded_child(command, check, env=env):
            raise RuntimeError("Vote calibration stopped before the final table")
    check()
    result = lane.read(outfile)
    require_pin(dest / "pf_votes.tsv", result["tablePin"])
    if result["margins"] != margins(result["rows"]) or result["pins"]["drawReceipt"] != lane.pin(week / "cards/TP179-draw/result.json"):
        raise ValueError("Vote calibration conclusion or parent differs")
    return result


if __name__ == "__main__":
    calibrate(Path(sys.argv[1]), Path(sys.argv[2]))
