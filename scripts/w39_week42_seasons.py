"""Round 42: rerun TP97d's seasonal contrasts with plain features and joint head rotations."""

from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_cards import CHANNELS
from w39_frozen import REG
from w39_source import COSO
from w39_week42_contrasts import adjust
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed

PARENT = "4ff67aa8a9f722b42a29ffadf4d43cace801830c9b9e50c1f6fe93be00ab2f63"
PRIMARY = "yesterdayAndFuture/FEAR"


def season_groups(kind, session):
    """Exactly the parent's prompts and seasons; picture descriptions belong to neither cell."""
    masks = {"yesterdayAndFuture": np.isin(kind, ("yesterday", "future")),
             "distantPast": kind == "past"}
    return {k: (take & (session == "t2"), take & (session == "t1")) for k, take in masks.items()}


def seasonal_plain(week, rows):
    panels, pins = {}, {}
    for job, count, cookie in (("G50", 8832, False), ("G56", 2943, True)):
        data, pins[job] = answer_panel(week, job, count)
        ids = [r["id"] for r in rows if (r["kind"] == "cookie") == cookie]
        if list(data) != ids or set(data).intersection(panels):
            raise ValueError("The two CoSoWELL passes do not reconstruct the original roster")
        panels.update(data)
    lengths = np.array([len(r["text"].split()) for r in rows])
    if np.any(lengths == 0):
        raise ValueError("Unexpected empty narrative in the original seasonal panel")
    vals = np.asarray([panels[r["id"]] for r in rows], float)
    return np.column_stack((np.log(lengths), signed(vals))), pins


def cleared(y, plain, left, right, people):
    keep = left | right
    result = np.full(len(y), np.nan)
    result[keep], _ = adjust(y[keep], plain[keep], left[keep], people[keep], parent="TP97d")
    return result


def measure(week, name, check):
    import op_cell_contrast as op
    from w39_waves import frozen

    path = week / "cards/TP97d/result.json"
    require_pin(path, PARENT)
    parent = lane.read(path)
    test = lane.read(week / "week41/selftests/cell_contrast.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("The registered cell-contrast selftest did not pass")
    form_b = name == "TP163-TP97d"
    adjusted = name.endswith("-adj")
    rows, data = frozen(week, COSO, ("ten",) if form_b else ("ten", "x"), check)
    kinds = np.array([r["kind"] for r in rows])
    people = np.array([r["writer"] for r in rows])
    groups = season_groups(kinds, np.array([r["session"] for r in rows]))
    _, clusters = np.unique(people, return_inverse=True)
    if len(rows) != parent["counts"]["texts"] or len(set(people)) != parent["counts"]["writers"]:
        raise ValueError("The original seasonal roster differs")
    pins = {"parent": PARENT, "frozen": lane.pin(week / "jobs/Q37" / COSO / "done.json"),
            "operator": lane.pin(Path(op.__file__))}
    labels = ("FEAR", "SADNESS")
    idx = [CHANNELS.index(k) for k in labels]
    observed = data["ten"][:, idx]
    out = week / "cards" / name
    plain = None
    if form_b or adjusted:
        plain, pins["readers"] = seasonal_plain(week, rows)
    if form_b:
        tables = {}
        for group, (left, right) in groups.items():
            for j, label in enumerate(labels):
                check()
                key = group + "/" + label
                y = observed[:, j]
                forms = {"original": y, "length": plain[:, 0], "pleasantness": plain[:, 1],
                         "adjusted": cleared(y, plain, left, right, people)}
                comparisons = {}
                for f, values in forms.items():
                    check()
                    path = out / f"{group}-{label}-{f}.json"
                    binding = {"key": key, "form": f, "pins": pins}
                    if path.exists():
                        saved = lane.read(path)
                        if saved["binding"] != binding:
                            raise ValueError("Saved seasonal form differs")
                        result = saved["result"]
                    else:
                        result = op.run(values, left, right, kinds, clusters, B=2000, seed=23)
                        lane.write(path, {"binding": binding, "result": result})
                    comparisons[f] = result
                prior = parent["tables"][key]["result"]
                covs = []
                for values in plain.T:
                    valid = (left | right) & np.isfinite(values)
                    covs.append(float(np.corrcoef(values[valid], left[valid])[0, 1]))
                tables[key] = {"comparisons": comparisons, "plainGroupCorrelations": covs,
                               "parentContrast": prior["strat"], "replayMatches": bool(np.isclose(
                                   prior["strat"], comparisons["original"]["strat"], rtol=0, atol=1e-12))}
        return {"unit": name, "pins": pins, "primary": PRIMARY, "tables": tables,
                "texts": len(rows), "writers": len(set(people)),
                "adjustment": "Four whole-writer folds per contrast. Remove only the held-out contribution of length and signed pleasantness; keep the session indicators. Crowd, pandemic and prompt effects cannot be separated."}
    prior = None
    if adjusted:
        f = week / "cards/TP163-TP97d/result.json"
        prior = lane.read(f)
        if prior["pins"] != pins:
            raise ValueError("The adjusted parent used different seasonal inputs")
        pins["adjustedParent"] = lane.pin(f)
    require_pin(fit.ROOT / "registration.json", REG)
    m = fit.MODELS / "channels.npz"
    require_pin(m, lane.read(fit.ROOT / "registration.json")["models"]["channels.npz"])
    with np.load(m, allow_pickle=False) as model:
        if list(model["active"]) != list(range(9)):
            raise ValueError("Unexpected seasonal channel-head order")
        weights, bias = model["parameters"][:-1, idx].T, model["parameters"][-1, idx]
    x = data["x"].astype(float)
    if not np.allclose(expit(x @ weights.T + bias), observed, rtol=0, atol=1e-5):
        raise ValueError("The trained seasonal directions do not reproduce their originals")
    pins["channels"] = lane.pin(m)
    keys = {g + "/" + label for g in groups for label in labels}
    draws = []
    for i in range(200):
        check()
        path = out / f"draw-{i:03}.json"
        if path.exists():
            saved = lane.read(path)
            if saved["pins"] != pins or saved["draw"] != i or set(saved["values"]) != keys:
                raise ValueError("Saved seasonal rotation differs")
        else:
            rotated = expit(x @ heads(weights, "TP164-TP97d", "rot", i).T + bias)
            values = {}
            for group, (left, right) in groups.items():
                for j, label in enumerate(labels):
                    y = rotated[:, j]
                    if adjusted:
                        y = cleared(y, plain, left, right, people)
                    result = op.run(y, left, right, kinds, clusters, B=1, seed=23)
                    if result["void"] or result["strat"] is None:
                        raise ValueError("A seasonal rotated contrast is undefined")
                    values[group + "/" + label] = result["strat"]
            saved = {"pins": pins, "draw": i, "values": values}
            lane.write(path, saved)
        draws.append(saved["values"])
        lane.write(out / "progress.json", {"at": lane.now(), "draws": i + 1, "total": 200})
    table = {}
    for key in sorted(keys):
        point = (prior["tables"][key]["comparisons"]["adjusted"]["strat"] if adjusted
                 else parent["tables"][key]["result"]["strat"])
        lo, hi = np.quantile([d[key] for d in draws], [0.025, 0.975])
        table[key] = {"parent": point, "bandLower": float(lo), "bandUpper": float(hi),
                      "position": "above" if point > hi else "below" if point < lo else "inside"}
    return {"unit": name, "pins": pins, "table": table, "rotations": 200, "primary": PRIMARY,
            "texts": len(rows), "writers": len(set(people)), "headReproductionPassed": True,
            "limit": "Arbitrary directions of these same vectors are the reference. A band cannot establish what a named direction measures."}
