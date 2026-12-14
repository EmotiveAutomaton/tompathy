"""Compare the two primary slopes on identical writer draws."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_blocks import writer_halves
from w39_week42_control import pool


def difference(sadness, fear):
    d = sadness - fear
    if sadness.shape != fear.shape or not np.isfinite(d).all():
        raise ValueError("Unpaired estimates")
    lo, hi = np.quantile(d[1:], [0.025, 0.975])
    return {"est": float(d[0]), "lo": float(lo), "hi": float(hi)}


def measure(week, check):
    from week_control import leaders, resamples

    specfile = Path(__file__).with_suffix(".json")
    spec = lane.read(specfile)
    parent = week / "cards" / spec["parent"] / "result.json"
    require_pin(parent, spec["pin"])
    prior = lane.read(parent)
    archive = week / "copies/events.npz"
    require_pin(archive, prior["pins"]["events"])
    resp = ["self_responsblt", "other_responsblt", "chance_responsblt"]
    with np.load(archive, allow_pickle=False) as d:
        plain, text = event_plain_rows(week, d["id"])
        require_pin(text, prior["pins"]["text"])
        use = np.isin(d["emotion"], ["anger", "sadness", "fear"])
        y, names = d["emotion"][use], d["writer"][use]
        ratings = d["Y"][use]
    groups = np.asarray(leaders(ratings[:, [RATINGS.index(k) for k in resp]], resp))
    raw = np.column_stack([ratings[:, RATINGS.index("self_control")], plain[use]])
    x = np.column_stack([np.ones(len(y)), (raw - raw.mean(0)) / raw.std(0)])
    unique, inverse = np.unique(names, return_inverse=True)
    halves = writer_halves(unique)[inverse]
    rows = {}
    for panel, mask in [
        ("all", np.ones(len(y), bool)),
        ("0", halves == 0),
        ("1", halves == 1),
    ]:
        ids, g = np.unique(names[mask], return_inverse=True)
        draws = np.vstack([np.ones(len(ids)), resamples(len(ids))])
        values = {}
        for k in ["sadness", "fear"]:
            keep = np.isin(y[mask], ["anger", k])
            ix = np.flatnonzero(mask)[keep]
            z, _ = pool(
                groups[ix], x[ix], (y[ix] == k).astype(float), g[keep], draws, check
            )
            values[k] = z
            if panel == "all":
                ref = prior["slopes"]["responsibility"][k]
                if not np.allclose(
                    np.r_[z[0], np.quantile(z[1:], [0.025, 0.975])],
                    [ref["est"], ref["lo"], ref["hi"]],
                    rtol=0,
                    atol=1e-8,
                ):
                    raise ValueError("Paired draws differ from the parent")
        rows[panel] = {
            "reports": int(mask.sum()),
            "writers": len(ids),
            "difference": difference(**values),
            **{k: float(v[0]) for k, v in values.items()},
        }
    return {
        "rows": rows,
        "pins": {"parent": spec["pin"], "registration": lane.pin(specfile)},
    }
