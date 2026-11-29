"""Fixed-wording selection only on independent reader agreement. Preserve unusable arms."""

import json

import numpy as np
import word_table_lane as lane
from day_need_agreement import calculate
from day_need_agreement_check import verify
from rapid_gpu import require_pin
from w39_carry import differences, load
from w39_questions import FIELDS
from w39_rosters import pilot


def choose(a, b):
    usable = [(v, i) for i, v in enumerate((a, b), 1) if v is not None]
    if not usable:
        return {"wording": None, "tier": "unavailable", "ask": False}
    i = 1 if a is not None and (b is None or b - a <= 0.02 + 1e-12) else 2
    v = (a, b)[i - 1]
    return {
        "wording": i,
        "kappa": v,
        "tier": "usable" if v >= 0.6 else "descriptive" if v >= 0.4 else "unused",
        "ask": v >= 0.4,
    }


def run(week, check):
    archive, _ = load(week)
    writers = {}
    for name in ("ed", "envent"):
        ids = np.load(archive / (name + "-ids.npy"), allow_pickle=False)
        with np.load(archive / (name + "-mark.npz"), allow_pickle=False) as f:
            writers.update(
                {i: name + ":" + str(w) for i, w in zip(ids, f["writer"], strict=True)}
            )
    ordered = [r["id"] for r in pilot(week)]
    who = np.array([writers[i] for i in ordered])
    data = {}
    for job in ("Q38", "G17"):
        folder = week / "jobs" / job
        proof = lane.read(folder / "done.json")
        require_pin(folder / "rows.jsonl", proof["rowsPin"])
        with (folder / "rows.jsonl").open(encoding="utf8") as f:
            rows = [json.loads(s) for s in f]
        if [r["id"] for r in rows] != ordered:
            raise ValueError("Pilot identity differs from Q36")
        for role in ("B", "C") if job == "Q38" else ("W",):
            for field, (_, vocab) in FIELDS.items():
                for phr in ("joint",) if role == "C" else ("joint", field):
                    values = []
                    for row in rows:
                        v = row["values"][role + "-" + phr]
                        val = v.get(field) if isinstance(v, dict) else None
                        values.append(list(vocab).index(val) if val in vocab else -1)
                    data[role, field, phr] = np.array(values)
    results = {}
    parameters = {}
    for field, (_, vocab) in FIELDS.items():
        points = []
        for left, right, phr in (
            ("B", "W", "joint"),
            ("B", "W", field),
            ("B", "C", "joint"),
        ):
            a = data[left, field, phr]
            b = data[right, field, phr]
            use = (a >= 0) & (b >= 0)
            for fold in [False, True] if field == "audience" else [False]:
                x = a[use]
                y = b[use]
                n = len(vocab)
                if fold:
                    x = (x != list(vocab).index("none")).astype(int)
                    y = (y != list(vocab).index("none")).astype(int)
                    n = 2
                key = "/".join((field, left + right, phr, "folded" if fold else "full"))
                if len(x):
                    row = calculate(x, y, who[use], n, check)
                    second = verify(x, y, who[use], n, check)
                    if differences(row, second):
                        raise ValueError("Independent agreement calculation differs")
                else:
                    row = {"n": 0, "tier": "unavailable", "kappa": {"value": None}}
                results[key] = row
                if not fold and right == "W":
                    points.append(row["kappa"]["value"])
        parameters[field] = choose(*points)
    out = week / "cards/TP101"
    out.mkdir(exist_ok=True, parents=True)
    # The folded audience row is a separate description. It cannot silently replace the registered three-way question.
    decision = out / "gate"
    decision.mkdir(exist_ok=True)
    lane.write(
        decision / "gate.json",
        {
            "parameters": parameters,
            "sourcePins": {
                j: lane.pin(week / "jobs" / j / "done.json") for j in ("G17", "Q38")
            },
        },
    )
    return {
        "card": "TP101",
        "counts": {"texts": len(ordered), "writers": len(set(who))},
        "control": {"independentTablesAgree": True},
        "results": results,
        "parameters": parameters,
        "limit": "Agreement measures repeatability of the questions. Accuracy requires an independent answer key.",
    }
