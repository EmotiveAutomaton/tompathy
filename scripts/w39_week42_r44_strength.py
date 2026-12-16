"""TP188. Calibrate ranking sensitivity without fitting to observed channel scores."""
import gzip
import importlib.util
import json
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_week42_r44 import BUNDLE_PIN
from w39_week42_r44_bind import EVENTS, TEXTS
from w39_week42_r44_builds import synth_strength

BLOCKS = "6f4fe77cb7a8b20e89843fe3592d62a218b66319d10f45fac068bb7b25103f61"
CELLS = ("noise", "length", "typical", .1, .15, .2, .3)
STEPS = [("own", [], ["own"]), ("others_after_own", ["own"], ["others"])]


def operator(week, host):
    source = week/"bundle44/ops/op_blocks.py"
    path = week/"cards"/("TP183-qualify-"+host)/"result.json"
    proof = lane.read(path)
    entry = proof["selftests"]["operators"]["blocks"]
    if proof["bundlePin"] != BUNDLE_PIN or not entry["passed"] or entry["sha256"] != BLOCKS:
        raise ValueError("Unqualified blocks operator")
    require_pin(source, BLOCKS)
    spec = importlib.util.spec_from_file_location("registered_blocks", source)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    return op, lane.pin(path)


def first_panel(week):
    source = week.parent/"rapid-20261127/inputs/envent.jsonl.gz"
    require_pin(source, TEXTS)
    require_pin(week/"copies/events.npz", EVENTS)
    with gzip.open(source, "rt", encoding="utf8") as fh:
        lengths = {z["id"]: len(z["text"].split()) for z in map(json.loads, fh)}
    with np.load(week/"copies/events.npz", allow_pickle=False) as d:
        ids, f, people, y = d["id"], d["emotion"], d["writer"], d["Y"][:, -1].astype(float)
    if len(ids) != 6600 or len(set(ids)) != 6600 or set(lengths) != set(ids):
        raise ValueError("Different first-source order or coverage")
    log = np.log([lengths[i] for i in ids])
    if not np.isfinite(log).all() or not np.all(np.isin(y, np.arange(1, 6))):
        raise ValueError("Invalid event shape")
    return ids, f, people, y, log


def shapes(week, source):
    if source == "first":
        _, f, people, y, log = first_panel(week)
        result = {}
        for k in ("anger", "disgust", "fear", "pride", "sadness", "shame"):
            ok = f == k
            _, group = np.unique(people[ok], return_inverse=True)
            counts = np.unique(y[ok], return_counts=True)[1].tolist()
            result[k] = (dict(events=int(ok.sum()), people=int(group.max())+1,
                              stepCounts=counts, link=float(np.corrcoef(log[ok], y[ok])[0, 1])), group)
        pins = dict(events=EVENTS, texts=TEXTS)
    elif source == "second":
        path = week/"cards/TP188-build/result.json"
        proof = lane.read(path)
        if proof["bundlePin"] != BUNDLE_PIN or proof["unit"] != "TP188-build":
            raise ValueError("Unexpected strength design")
        result = {}
        for k, a in proof["shapes"]["second"].items():
            if a["events"] != a["people"]:
                raise ValueError("Second source needs writer grouping")
            result[k] = a, np.arange(a["events"])
        pins = dict(build=lane.pin(path))
    else:
        raise ValueError(source)
    # Break event-count ties by writer count, then by the absolute nuisance link.
    order = sorted(result, key=lambda k: (result[k][0]["events"], result[k][0]["people"],
                                           abs(result[k][0]["link"]), k))
    return {k: result[k] for k in (order[0], order[-1])}, pins


def generated(spec, cell, seed):
    """Exact step counts and Pearson link. No observed reader scores."""
    rng = np.random.default_rng(seed)
    y = rng.permutation(np.repeat(np.arange(len(spec["stepCounts"])), spec["stepCounts"])).astype(float)
    if len(y) != spec["events"] or y.std() == 0:
        raise ValueError("Bad intensity distribution")
    standard = (y-y.mean())/y.std()
    residual = rng.normal(size=len(y))
    residual -= residual.mean()
    residual -= (residual @ standard)/len(y) * standard
    link = spec["link"]
    length = link*standard + np.sqrt(1-link**2)*residual/residual.std()
    if not np.isclose(np.corrcoef(y, length)[0, 1], link, atol=1e-10):
        raise ValueError("Length link differs")
    blocks, rot = synth_strength(y, length, cell, seed+10000)
    return y, blocks, rot


def run(op, y, blocks, people, rot):
    r = op.run(y, blocks, people, ["plain"], STEPS, rot={"own": rot},
               n_folds=5, B=2000, n_shuffle=200, seed=0)
    if r["void"] or r["steps"]["own"]["mean_gain"]["band_hi"] is None:
        raise ValueError("Unusable strength comparison: " + r.get("reason", ""))
    return r


def calibrate(week, name, dest, check):
    start = time.monotonic()
    source = name.split("-")[-1]
    op, pin = operator(week, "spark" if source == "first" else "workstation")
    groups, pins = shapes(week, source)
    code = lane.pin(Path(__file__))
    samples = {}
    nulls = []
    for j, (k, (spec, people)) in enumerate(groups.items()):
        for i, cell in enumerate(CELLS):
            results = []
            for rep in range(20):
                check()
                seed = 140*j+20*i+rep
                binding = dict(code=code, qualification=pin, pins=pins, cell=str(cell),
                               operator=BLOCKS, group=k, seed=seed)
                target = dest/"strength-worlds"/f"{seed:03d}.json"
                if target.exists():
                    saved = lane.read(target)
                    if saved["binding"] != binding:
                        raise ValueError("Strength checkpoint mismatch")
                    r = saved["result"]
                else:
                    y, blocks, rot = generated(spec, cell, seed)
                    r = run(op, y, blocks, people, rot)
                    write(target, dict(binding=binding, result=r))
                results.append(r)
            samples[k, str(cell)] = results
            if i < 3:
                nulls.append(float(np.quantile([r["steps"]["own"]["mean_gain"]["est"]
                                                 for r in results], .95)))
    margin = max(nulls)
    table, smallest, found = [], {}, {}
    for k in groups:
        hits = {}
        for cell in CELLS:
            sample = samples[k, str(cell)]
            verdicts = [op.verdict(r, "adds", m=margin, step="own")["verdict"] for r in sample]
            hits[str(cell)] = verdicts.count("met")
            gains = [r["steps"]["own"]["mean_gain"]["est"] for r in sample]
            table.append(dict(group=k, cell=str(cell), hits=hits[str(cell)], void=verdicts.count("void"),
                              n=20, median=float(np.median(gains)), p95=float(np.quantile(gains, .95))))
        smallest[k] = next((t for t in CELLS[3:] if hits[str(t)] >= 16), None)
        found[k] = hits["0.3"] >= 16
    return dict(shapes={k: x[0] for k, x in groups.items()}, pins=pins, margin=margin,
                qualification=pin, operator=BLOCKS, smallest=smallest, foundAtPointThree=found,
                table=table, rotations=50, draws=2000, shuffles=200, seconds=time.monotonic()-start,
                limit="Simulated intensity and log length only. Use the largest null 95th percentile across both sizes. Break count ties by writers then absolute length link.")

