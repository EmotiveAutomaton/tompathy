"""Compare named-loss SADNESS with rotated directions on the parent's original narratives."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_anxiety_loss import standardized
from w39_week42_named_loss import PARENTS, adjusted_contrast, intake


def adjusted_scores(op, values, groups, people, plain, parent):
    out = {}
    for role, (need, anxious, marks) in groups.items():
        left, right, y = adjusted_contrast(
            values, plain, people, need, anxious, marks, parent
        )
        result = op.run(y, left, right, need, people, B=0, seed=23)
        if result["void"] or not np.isfinite(result["strat"]):
            raise ValueError("The matched named-loss contrast is undefined")
        out[role] = result["strat"]
    return out


def band_row(point, lo, hi):
    if not np.isfinite([point, lo, hi]).all() or lo > hi:
        raise ValueError("Invalid named-loss band")
    return {"parent": point, "bandLower": float(lo), "bandUpper": float(hi),
            "position": "below" if point < lo else "above" if point > hi else "inside"}


def measure(week, name, check):
    import op_cell_contrast as op

    base = name.removeprefix("TP164-").removesuffix("-adj")
    source = base.removeprefix("TP102c-")
    parent = week / "cards" / base / "result.json"
    require_pin(parent, PARENTS[source])
    original = lane.read(parent)
    counts = original["counts"]
    common = {"unit": name, "rotations": 200, "texts": counts["texts"], "writers": counts["writers"],
              "anxiousEvents": counts["anxious"],
              "limit": "The band compares SADNESS with arbitrary directions on the same text. Both the named loss and the channel come from the writer’s account."}
    if not name.endswith("-adj"):
        table = {}
        for role in ("B", "W"):
            saved = original["tables"][role + "/named-loss/SADNESS"]["result"]
            if saved["n_rot"] != 200 or saved["void"]:
                raise ValueError("The original 200-rotation band is unavailable")
            table[role] = band_row(saved["strat"], saved["band_lo"], saved["band_hi"])
        return {**common, "pins": {"parent": PARENTS[source]}, "table": table,
                "adjusted": False, "method": "Read the original 200-rotation bands from the pinned parent receipt."}
    test = lane.read(week / "week41/selftests/cell_contrast.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("The parent contrast operator failed its selftest")
    panel, vectors, head = intake(week, source, with_direction=True)
    observed, people, anxious, need, marks, plain, pins, _ = panel
    pins.update(parent=PARENTS[source], operator=test["sha256"])
    groups = {r: (need[r], anxious, marks[r]) for r in need}
    parent_path = week / "cards" / ("TP163-" + base) / "result.json"
    comparison = lane.read(parent_path)
    if comparison["pins"] != pins:
        raise ValueError("The original adjustment used a different roster or operator")
    pins["adjustedParent"] = lane.pin(parent_path)
    point = {r: comparison["comparisons"][r]["forms"]["adjusted"]["strat"] for r in groups}
    reproduced = adjusted_scores(op, observed, groups, people, plain, base)
    if any(not np.isclose(point[r], reproduced[r], atol=1e-10, rtol=0) for r in point):
        raise ValueError("The original matched contrast did not reproduce")
    draws = []
    folder = week / "cards" / name
    for i in range(200):
        check()
        path = folder / f"draw-{i:03}.json"
        if path.exists():
            saved = lane.read(path)
            if saved["pins"] != pins or saved["draw"] != i or set(saved["values"]) != set(groups):
                raise ValueError("A saved named-loss rotation has different bindings")
        else:
            # A shared rotation preserves the projection outside the span of the tag heads.
            rotated = heads(head, "TP102", "rot", i)
            y = standardized(vectors @ rotated.T)[:, 0]
            saved = {"draw": i, "pins": pins, "values": adjusted_scores(op, y, groups, people, plain, base)}
            lane.write(path, saved)
        draws.append(saved["values"])
        lane.write(folder / "progress.json", {"at": lane.now(), "draws": i + 1, "total": 200})
    table = {}
    for role, value in point.items():
        lo, hi = np.quantile([row[role] for row in draws], [0.025, 0.975])
        table[role] = band_row(value, lo, hi)
    return {**common, "pins": pins, "table": table, "adjusted": True, "originalReproduced": True,
            "method": "Refit the held-out length and pleasantness adjustment for each original TP102 rotation."}
