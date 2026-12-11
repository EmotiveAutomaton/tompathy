"""Registered joint rotations for the original and adjusted TP97b contrasts."""

from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_cards import CHANNELS
from w39_frozen import Q21, REG
from w39_source import COSO
from w39_week42_contrasts import PARENT, adjust
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed


def measure(week, name, check):
    import op_cell_contrast as op
    from w39_waves import frozen

    adjusted = name.endswith("-adj")
    original_path = week / "cards/TP97b/result.json"
    require_pin(original_path, PARENT)
    original = lane.read(original_path)
    test = lane.read(week / "week41/selftests/cell_contrast.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("The original contrast operator failed its selftest")
    rows, data = frozen(week, COSO, ("x", "ten"), check)
    selected = np.asarray([r["kind"] in ("past", "future") for r in rows])
    records = [r for r, keep in zip(rows, selected, strict=True) if keep]
    x, observed = data["x"][selected], data["ten"][selected]
    people = np.asarray([r["writer"] for r in records])
    future = np.asarray([r["kind"] == "future" for r in records])
    session = np.asarray([r["session"] for r in records])
    require_pin(fit.ROOT / "registration.json", REG)
    model_pins = lane.read(fit.ROOT / "registration.json")["models"]
    path = fit.MODELS / "channels.npz"
    require_pin(path, model_pins["channels.npz"])
    with np.load(path, allow_pickle=False) as z:
        if list(z["active"]) != list(range(9)):
            raise ValueError("Unexpected original channel support")
        weights, bias = z["parameters"][:-1].T, z["parameters"][-1]
    pride = fit.ROOT / "jobs/Q21"
    require_pin(pride / "receipt.json", Q21)
    require_pin(
        pride / "pride.npz", lane.read(pride / "receipt.json")["outputs"]["pride.npz"]
    )
    with np.load(pride / "pride.npz", allow_pickle=False) as z:
        theta = z["theta"].ravel()
    weights = np.vstack((weights, theta[:-1]))
    bias = np.r_[bias, theta[-1]]
    if not np.allclose(
        expit(x.astype(float) @ weights.T + bias), observed, rtol=0, atol=1e-5
    ):
        raise ValueError("The joint channel heads do not reproduce the frozen readings")
    pins = {
        "parent": PARENT,
        "frozen": lane.pin(week / "jobs/Q37" / COSO / "done.json"),
        "operator": lane.pin(Path(op.__file__)),
        "channels": lane.pin(path),
        "pride": lane.pin(pride / "pride.npz"),
    }
    channels = list(CHANNELS)
    plain = None
    if adjusted:
        prior = week / "cards/TP163-TP97b/result.json"
        prior_result = lane.read(prior)
        if prior_result["pins"]["parent"] != PARENT:
            raise ValueError("The adjusted parent has another source")
        ratings, pins["reader"] = answer_panel(week, "G50", 8832)
        plain = np.column_stack(
            (
                np.log([len(r["text"].split()) for r in records]),
                signed(np.asarray([ratings[r["id"]] for r in records], float)),
            )
        )
        pins["adjustedParent"] = lane.pin(prior)
        channels = ["SEEKING", "SADNESS", "PRIDE"]
    out = week / "cards" / name
    draws = []
    for i in range(200):
        check()
        path = out / f"draw-{i:03d}.json"
        if path.exists():
            saved = lane.read(path)
            if saved["pins"] != pins or saved["draw"] != i or set(saved["values"]) != set(channels):
                raise ValueError("Saved rotated contrast has different inputs")
        else:
            rotated = expit(
                x.astype(float) @ heads(weights, "TP164-TP97b", "rot", i).T + bias
            )
            values = {}
            for label in channels:
                left = ~future if label in ("SADNESS", "PRIDE") else future
                y = rotated[:, CHANNELS.index(label)]
                if adjusted:
                    y, _ = adjust(y, plain, left, people)
                result = op.run(y, left, ~left, session, people, B=1, seed=23)
                if result["void"] or result["strat"] is None:
                    raise ValueError("A rotated contrast is undefined")
                values[label] = result["strat"]
            saved = {"pins": pins, "draw": i, "values": values}
            lane.write(path, saved)
        draws.append(saved["values"])
        lane.write(
            out / "progress.json", {"at": lane.now(), "draws": i + 1, "total": 200}
        )
    table = {}
    for label in channels:
        key = (
            "pastMinusFuture/" if label in ("SADNESS", "PRIDE") else "futureMinusPast/"
        ) + label
        point = (
            prior_result["tables"][label]["comparisons"]["adjusted"]["strat"]
            if adjusted
            else original["tables"][key]["result"]["strat"]
        )
        values = [d[label] for d in draws]
        lo, hi = np.quantile(values, [0.025, 0.975])
        table[label] = {
            "parent": point,
            "bandLower": float(lo),
            "bandUpper": float(hi),
            "position": "above" if point > hi else "below" if point < lo else "inside",
            "rotations": 200,
        }
    return {
        "unit": name,
        "pins": pins,
        "table": table,
        "texts": len(records),
        "writers": len(set(people)),
        "draws": draws,
        "headReproductionPassed": True,
        "limit": "The band compares the named direction with joint arbitrary directions of the same vector. It does not establish that a direction means its name. Adjusted results retain error in the reader's pleasantness measure.",
    }
