"""Jointly rotate the active channel heads, leaving fitted constants and biases intact."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_leg40_gpu import pride
from w39_week41_calendar import TIMING
from w39_week41_setpoint import chronological, features, monthly_others


def measure(week, check, kind="channels"):
    import op_setpoint as op
    import week_spark as fit

    parent = week / "cards" / ("TP136-" + kind) / "result.json"
    observed = lane.read(parent)
    require_pin(Path(op.__file__), observed["sourcePins"]["operator"])
    test = lane.read(week / "week41/selftests/setpoint.json")
    if (
        not test["passed"]
        or test["sha256"] != observed["sourcePins"]["operator"]
        or observed["sourcePins"]["timing"] != TIMING
    ):
        raise ValueError("Unverified parent")
    if kind == "tags":
        from w39_week41_blog_tag_vectors import recover

        ids, x, weights, bias, worst = recover(week, fit.MODELS, check)
        keys, real, source = features(week, "tags", check)
        if ids != keys or observed["sourcePins"]["pack"] != source:
            raise ValueError("Tag parent and registered opening roster differ")
        active = np.arange(len(weights))
        constants = np.zeros(len(weights))
    elif kind == "channels":
        ids, x, source = features(week, "vectors", check)
        keys, real, _ = features(week, kind, check)
        if ids != keys or observed["sourcePins"]["pack"] != source:
            raise ValueError("Channel parent and vector roster differ")
        theta = pride()
        file = fit.MODELS / "channels.npz"
        with np.load(file, allow_pickle=False) as d:
            active = np.arange(9)[d["active"]]
            weights = np.vstack((d["parameters"][:-1].T, theta[:-1]))
            bias = np.r_[d["parameters"][-1], theta[-1]]
            constants = np.r_[d["constants"], 0.0]
        active = np.r_[active, 9]
    else:
        raise ValueError("Unexpected setpoint rotation")
    order, people, day, month = chronological(week, ids)
    x = x[order].astype(np.float64)

    def scores(w):
        y = np.tile(constants, (len(x), 1))
        y[:, active] = expit(x @ w.T + bias)
        return y

    if not np.allclose(scores(weights), real[order], rtol=0, atol=1e-5):
        raise ValueError("Saved head outputs failed reconstruction")
    out = week / "cards" / ("TP159-TP136-" + kind)
    result = rotation_bands(
        out, parent, observed, people, day, month, scores, weights, "TP136", check
    )
    return {
        **result,
        **(
            {"maxTagDifference": worst, "uniqueReconstructed": 124171}
            if kind == "tags"
            else {}
        ),
        "limit": "The 19 tag heads were rotated together after reproducing the original outputs on the matched tag encoder. An incomplete draw series cannot provide a band."
        if kind == "tags"
        else "The same orthogonal rotation acts on the active channel directions, including PRIDE. Constant columns and biases are retained. A statistic missing on any draw has no full 200-draw band.",
    }


def rotation_bands(
    out, parent, observed, people, day, month, scores, weights, seed_name, check
):
    """Apply the parent forecast and monthly adjustment to each saved head rotation."""
    import op_setpoint as op

    keep = np.bincount(people)[people] >= 150
    seq = np.arange(len(people))
    if int(keep.sum()) != observed["eligibleOpenings"]:
        raise ValueError("Eligible opening count differs")
    parent_pin = lane.pin(parent)
    values = []
    for i in range(200):
        check()
        path = out / f"draw-{i:03}.json"
        if not path.exists():
            y = scores(heads(weights, seed_name, "rot", i))
            adjusted, ok = monthly_others(y, people, month)
            drift_keep = ok & (
                np.bincount(people[ok], minlength=people.max() + 1)[people] >= 150
            )
            if int(drift_keep.sum()) != observed["driftOpenings"]:
                raise ValueError("Drift eligibility differs")
            forecasts = op.run(
                people[keep],
                seq[keep],
                y[keep],
                date=day[keep],
                block=10,
                match_stretches=True,
                B=1,
                n_shuffle=0,
            )
            d = op.drift(
                people[drift_keep],
                seq[drift_keep],
                adjusted[drift_keep],
                block=10,
                B=1,
                n_shuffle=0,
            )
            val = {
                k: forecasts[k]["est"]
                for k in ("own_minus_stranger", "own_minus_community", "adds_to_last")
            }
            val.update({k: d.get(k, {}).get("est") for k in ("growth", "first_step")})
            lane.write(path, {"draw": i, "parentPin": parent_pin, "values": val})
        row = lane.read(path)
        if (row["draw"], row["parentPin"]) != (i, parent_pin):
            raise ValueError("A saved rotation differs")
        values.append(row["values"])
        lane.write(out / "progress.json", {"rotations": i + 1, "total": 200})
    summary = {}
    for k in values[0]:
        finite = [v[k] for v in values if v[k] is not None and np.isfinite(v[k])]
        summary[k] = {
            "valid": len(finite),
            "void": len(values) - len(finite),
            "band": np.quantile(finite, [0.025, 0.975]).tolist()
            if len(finite) == len(values)
            else None,
        }
    return {
        "parentPin": parent_pin,
        "draws": 200,
        "statistics": summary,
        "rows": len(people),
        "eligibleWriters": observed["eligibleWriters"],
    }
