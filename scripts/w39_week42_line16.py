"""Local December 16 work. Parent retains the counted CPU lease throughout each search."""
import sys
import time
from pathlib import Path

import numpy as np
import tp197_line as line
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44 import LINE_PIN, PIN16
from w39_week42_r44_pairs import projection

CELLS = {"PLAIN": 100, "LEVEL": 100, "STYLE": 100, "HEAVY": 50, "SKEW": 50,
         "TYPED0.6": 20, "TYPED1.5": 20, "TYPED3": 20}


def census(week):
    path = week / "cards/TP197-bind/result.json"
    answers, feeling, person, pin = projection(week)
    if lane.read(path)["second"]["projectionPin"] != pin:
        raise ValueError("Coping projection changed")
    keys, who = np.unique(person, return_inverse=True)
    codes = np.full((len(keys), 6), -1, dtype=int)
    bound = lane.read(week / "cards/TP185-bind/result.json")["groups"].values()
    counts = []
    for j, label in enumerate(line.FEEL):
        take = (feeling == label) & np.isfinite(answers["coping"])
        if len(set(who[take])) != take.sum():
            raise ValueError("Repeated respondent and feeling")
        codes[who[take], j] = answers["coping"][take].astype(int) - 1
        row = np.bincount(codes[:, j] + 1, minlength=6)[1:].tolist()
        expected = next(g["coping"] for g in bound if g["feeling"] == label)
        if row != [expected.get(str(k), 0) for k in range(1, 6)]:
            raise ValueError("Table differs from the earlier binding")
        counts.append(row)
    if codes.shape != (1096, 6) or np.sum(counts) != 6343:
        raise ValueError("Six-feeling inventory mismatch")
    return codes, dict(table=counts, counts=dict(zip(line.FEEL, np.sum(counts, axis=1).tolist())),
                       respondents=len(keys), projectionPin=pin, bindingPin=lane.pin(path),
                       modulePin=LINE_PIN, descriptionOnly=True)


def cached(path, binding, fn):
    if not path.exists():
        start = time.monotonic()
        value = fn()
        lane.write(path, dict(binding=binding, value=value, seconds=time.monotonic()-start))
    row = lane.read(path)
    if row["binding"] != binding:
        raise ValueError("Checkpoint has a different source or seed")
    return row


def fit(counts, starts, bounds):
    r = line.fit_line(np.asarray(counts, dtype=float), starts=starts, seed=0, bounds=bounds)
    parts = line.deviance_parts(r["theta"], counts)
    if not np.isclose(r["deviance"], parts.sum()) or not np.isfinite(r["start_nll"]).all():
        raise ValueError("Incomplete search")
    return dict(theta=r["theta"].tolist(), nll=float(r["nll"]), deviance=float(r["deviance"]),
                parts=dict(zip(line.FEEL, parts.tolist())), onBound=int(r["on_bound"]),
                near=int(np.sum(r["start_nll"] <= r["nll"]+.05)), starts=starts, seed=0)


def made(theta, has, cell, seed):
    delta = None
    if cell.startswith("TYPED"):
        delta = np.zeros((6, 5))
        delta[line.FEEL.index("shame"), 2] = float(cell[5:])
        cell = "PLAIN"
    counts = line.make_counts(theta, has, cell=cell, d=delta, seed=seed)
    if not np.array_equal(counts.sum(axis=1), has.sum(axis=0)):
        raise ValueError("Changed missingness in made data")
    result = fit(counts, 6, line.BOUNDS)
    return dict(deviance=result["deviance"], onBound=result["onBound"],
                generatingDeviance=line.deviance(theta, counts), table=counts.astype(int).tolist())


def source_fit(parent, base):
    parent_result = lane.read(parent)
    if (any(parent_result[k] != v for k, v in base.items()) or parent_result["packet16Pin"] != PIN16
            or parent_result["unit"] != "TP197-line"):
        raise ValueError("Different line source")
    return parent_result["boxes"]["default"]["value"]


def simulate(week, dest, codes, base):
    parent = week / "cards/TP197-line/result.json"
    ref = source_fit(parent, base)
    theta, has = np.array(ref["theta"]), codes >= 0
    base = dict(base, sourcePin=lane.pin(parent))
    cells, total = {}, 0
    for cell, n in CELLS.items():
        seed = 0
        values = []
        while seed < n:
            binding = dict(base, cell=cell, seed=seed)
            row = cached(dest / f"{cell}-{seed:03d}.json", binding,
                         lambda: made(theta, has, cell, seed))
            if not total:
                seconds = row["seconds"]
                halve = seconds*460 > 3*3600
                pilot = dict(seconds=seconds, projectedSeconds=seconds*460,
                             halved=halve, planned=230 if halve else 460)
                lane.write(dest / "projection.json", pilot)
                print(pilot, flush=True)
            n = CELLS[cell] // (2 if halve else 1)
            values.append(row["value"])
            seed += 1
            total += 1
            lane.write(dest / "progress.json", dict(completed=total, cell=cell, **pilot))
        dev = np.array([r["deviance"] for r in values])
        cells[cell] = dict(n=n, mean=float(dev.mean()), p95=float(np.percentile(dev, 95)),
                           highest=float(dev.max()), atLeastSource=int(np.sum(dev >= ref["deviance"])),
                           bound=sum(r["onBound"] > 0 for r in values))
        if cell == "PLAIN":
            cells[cell]["stoppedShort"] = sum(r["deviance"] > r["generatingDeviance"] for r in values)
    if total != pilot["planned"]:
        raise ValueError("Missing made fits")
    return dict(base, projection=pilot, cells=cells, sourceDeviance=ref["deviance"],
                mainN=sum(cells[k]["n"] for k in ("PLAIN", "LEVEL", "STYLE")),
                mainAbove=sum(cells[k]["atLeastSource"] for k in ("PLAIN", "LEVEL", "STYLE")),
                largest=sorted(ref["parts"], key=ref["parts"].get, reverse=True)[:2])


def run_search(week, name):
    start = time.monotonic()
    require_pin(Path(line.__file__), LINE_PIN)
    dest = week / "cards" / name
    codes, base = census(week)
    print(base["table"], base["counts"], flush=True)
    if name == "TP197-line":
        boxes = {}
        for label, bounds in (("default", line.BOUNDS), ("wide", line.WIDE)):
            boxes[label] = cached(dest / (label+".json"), dict(base, box=list(bounds), starts=60),
                                  lambda: fit(base["table"], 60, bounds))
        data = dict(base, boxes=boxes)
    elif name == "TP197-cal-line":
        data = simulate(week, dest, codes, base)
    else:
        raise ValueError(name)
    data["seconds"] = time.monotonic()-start
    print("elapsed seconds", data["seconds"], flush=True)
    lane.write(dest / "search.json", data)


def measure(week, name, dest, check):
    from w39_cpu import guarded_child

    require_pin(Path(line.__file__), LINE_PIN)
    check()
    if name in ("TP197-line", "TP197-cal-line"):
        if guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
            raise RuntimeError("Line search stopped")
        check()
        data = lane.read(dest / "search.json")
        if data["modulePin"] != LINE_PIN:
            raise ValueError("Unbound analyst module")
        return data
    from w39_week42_descriptions16 import describe
    return describe(week, name, dest, check)


if __name__ == "__main__":
    run_search(Path(sys.argv[1]), sys.argv[2])

