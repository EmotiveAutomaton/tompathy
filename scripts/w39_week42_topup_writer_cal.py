"""Calibrate the writer and the five-reader comparison on the same event shape."""

import csv
import hashlib
import math
import os
import sys
from statistics import median
from zipfile import ZipFile

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cpu import guarded_child
from w39_week42_topup import BUNDLE, BUNDLE_PIN, PACKET_PIN


def rater_noise(split_agreement):
    """Residual/signal variance for independent, equal-noise means of two and three raters."""
    if not 0 < split_agreement <= 1:
        raise ValueError("The two-versus-three agreement must lie in (0, 1]")
    return (math.sqrt(1 + 24 / split_agreement**2) - 5) / 2


def source_table(week, dest, name, settings, pins, check):
    output = dest / f"pf_{name}.tsv"
    stamp = dest / f"pf_{name}-receipt.json"
    if stamp.exists():
        previous = lane.read(stamp)
        if previous["pins"] != pins or previous["settings"] != settings:
            raise ValueError("Earlier calibration used a different source")
        require_pin(output, previous["tablePin"])
    else:
        temp = dest / f"pf_{name}.partial"
        env = {k: v for k, v in os.environ.items() if not k.startswith("PF_")}
        env.update({k: str(v) for k, v in settings.items()})
        env.update(PF_PROCS="1", PF_OUT=str(temp), OPENBLAS_NUM_THREADS="1",
                   OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        code = guarded_child([sys.executable, "-B", str(week / f"bundle43/pf_{name}.py")], check, env=env)
        if code or not temp.is_file():
            raise RuntimeError("The writer/reader calibration did not finish: " + name)
        temp.replace(output)
        lane.write(stamp, {"settings": settings, "pins": pins, "tablePin": lane.pin(output)})
    lines = output.read_text(encoding="utf8").splitlines()
    rows = list(csv.DictReader((s for s in lines if s and not s.startswith("#")), delimiter="\t"))
    size = settings.get("PF_N", settings.get("PF_SHAPES"))
    if not rows or any(int(r["n"]) != size for r in rows):
        raise ValueError("Calibration table has the wrong writer count")
    if name == "lead" and (len(rows) != 12 or any(int(r["N_REP"]) != 20 for r in rows)):
        raise ValueError("Incomplete lead calibration")
    if name == "adds" and (not any(r["cell"].startswith("EXTRA_") for r in rows)
                           or any(int(r["worlds"]) != (20 if r["cell"].startswith("EXTRA_") else 100) for r in rows)):
        raise ValueError("Incomplete add calibration")
    return {"tablePin": lane.pin(output), "settings": settings, "rows": rows,
            "notes": [s for s in lines if s.startswith("#")]}


def target_noise_check(week, dest, binding, pins, check):
    """Paired synthetic outcomes with the same latent target and no writer-specific extra."""
    # The packet's bundle is ahead of the older, identically named modules in the card dispatcher.
    import importlib.util

    def bundled(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    sim = bundled("tp176_made_world", week / "bundle43/pf_lead.py")
    op = bundled("tp176_op_lead", week / "bundle43/ops/op_lead.py")
    splits = {name: rater_noise(s["pearson"]) for name, s in binding["humanAgreement"].items()}
    noise = median(splits.values())
    r = binding["modelAgreement"]["pearson"]
    rows = []
    for rep in range(20):
        check()
        stamp = dest / f"target-noise-{rep:02d}.json"
        if stamp.exists():
            record = lane.read(stamp)
            if record["pins"] != pins or record["replicate"] != rep:
                raise ValueError("A saved target-noise check has a different source")
        else:
            rng = np.random.default_rng([43, 176, rep])
            n = binding["writers"]
            latent, reading, plain, _ = sim.world(rng, n, .3, .2, 0., r, max(.9, (1 + r) / 2), .7, False)
            # Five independent rating errors average to one fifth the variance.
            targets = np.column_stack([latent + rng.normal(0, math.sqrt(noise / k), n) for k in (1, 5)])
            result = op.run(targets, reading, plain, seed=rep, rel_b=[1., r], score_names=["one", "five"],
                            B=2000, n_shuffle=200)
            values = {key: {metric: score[metric]["est"] for metric in ("lead", "lead_corrected", "adds")}
                      for key, score in result["scores"].items()}
            if set(values) != {"one", "five"} or not all(math.isfinite(v) for row in values.values() for v in row.values()):
                raise ValueError("The paired constructed target comparison did not return finite estimates")
            record = {"pins": pins, "replicate": rep, "estimates": values}
            lane.write(stamp, record)
        rows.append(record["estimates"])
    return {"worlds": len(rows), "noiseToSignalVariance": noise, "oneRatingReliability": 1 / (1 + noise),
            "fiveRatingReliability": 1 / (1 + noise / 5),
            "medianFiveMinusOne": {k: median(x["five"][k] - x["one"][k] for x in rows) for k in rows[0]["one"]},
            "perWorld": rows, "assumption": "Both targets share a latent score. Rating errors are independent with "
            "equal variance at the median of the human two-versus-three estimates. Writer repeat reliability is unmeasured."}


def calibrate_writer(week, dest, check):
    path = week / "cards/TP176-bind/result.json"
    qual = week / "cards/TP182-qualify-workstation/result.json"
    bound, evidence = lane.read(path), lane.read(qual)
    n, r = bound["writers"], bound["modelAgreement"]["pearson"]
    if (bound["unit"] != "TP176-bind" or bound["packetPin"] != PACKET_PIN or bound["bundlePin"] != BUNDLE_PIN
            or bound["eventsPerWriter"] != {"1": n} or bound["events"] != n or bound["ratings"] != 5 * n
            or bound["modelAgreement"]["pairedEvents"] != n or not 0 < r <= 1):
        raise ValueError("The one-event per writer, five-reader binding does not match")
    test = evidence["selftests"]["operators"]["lead"]
    if (evidence["bundlePin"] != BUNDLE_PIN or not test["passed"] or not any(
            s.startswith(("pf_adds.txt: identical", "pf_adds.txt: within one run", "pf_adds.txt: differs"))
            for s in evidence["replay"]["lines"])):
        raise ValueError("The writer comparison needs a qualified lead operator and add replay")
    pins = {"binding": lane.pin(path), "qualification": lane.pin(qual)}
    archive = week / "week42/intake" / BUNDLE
    require_pin(archive, BUNDLE_PIN)
    with ZipFile(archive) as z:
        for file in ("pf_lead.py", "pf_adds.py", "ops/op_lead.py"):
            pins[file] = hashlib.sha256(z.read("PREFLIGHT_2026-12-12/" + file)).hexdigest()
            require_pin(week / "bundle43" / file, pins[file])
    require_pin(week / "bundle43/ops/op_lead.py", test["sha256"])
    lead = source_table(week, dest, "lead", {"PF_SHAPES": n, "PF_REL": r}, pins, check)
    adds = source_table(week, dest, "adds", {"PF_N": n, "PF_REL": r, "PF_BV": .3, "PF_BL": .2}, pins, check)
    return {"state": "complete", "writers": n, "readerAgreement": r, "pins": pins,
            "lead": lead, "adds": adds, "targetNoise": target_noise_check(week, dest, bound, pins, check),
            "limit": "Both simulations use the bound event count and model agreement. The common .3 and .2 plain "
            "weights are the calibration script defaults. The target-noise comparison uses constructed ratings."}
