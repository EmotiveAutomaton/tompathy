"""TP126. Apply the original speaker adjustment to the observed and 200 rotated Respect heads."""

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS
from w39_frozen import REG
from w39_leg40 import write
from w39_leg40_competence import single_call
from w39_standing_observed import centered_speakers


def reading(covariance, weights):
    variance = np.sum((weights @ covariance) * weights, axis=1)
    if np.any(variance <= 0) or not np.isfinite(variance).all():
        raise ValueError("Respect tag lacks a finite scale")
    return (weights / np.sqrt(variance)[:, None]).mean(axis=0)


def measure(week, check):
    import op_own_cross as op

    job = week / "jobs/Q61"
    rec = lane.read(job / "done.json")
    root = week / "copies/TP108"
    proof = lane.read(root / "inputs.json")
    require_pin(root / "observed.npz", proof["arrayPin"])
    with np.load(root / "observed.npz", allow_pickle=False) as q:
        sp, cv, admin, edits, length = (
            q[k] for k in ("speaker", "conversation", "admin", "edits", "length")
        )
    if (
        len(sp) != rec["rows"]
        or len(sp) != 391294
        or rec["inputPin"] != lane.pin(week / "cards/TP126-source/result.json")
    ):
        raise ValueError("TP126 lost the saved message ordering")
    x = np.empty((len(sp), 384), np.float32)
    position = 0
    second = np.zeros((384, 384))
    total = np.zeros(384)
    for file, digest in sorted(rec["batches"].items()):
        check()
        path = job / "batches" / file
        require_pin(path, digest)
        with np.load(path, allow_pickle=False) as d:
            chunk = d["needX"].astype(float)
        size = len(chunk)
        if file != f"from-{position:06}.npz" or chunk.shape != (size, 384):
            raise ValueError("Discontinuous Q61 batches")
        x[position : position + size] = chunk
        total += chunk.sum(axis=0)
        second += chunk.T @ chunk
        position += size
    if position != len(sp):
        raise ValueError("Incomplete TP126 roster")
    mean = total / position
    cov = second / position - np.outer(mean, mean)
    reduced = []
    for start in range(0, 384, 24):
        check()
        values, eligible = centered_speakers(
            x[:, start : start + 24].astype(float), sp, cv
        )
        reduced.append(values)
    x = np.column_stack(reduced)
    n = len(x)
    counts = np.bincount(sp, minlength=n)
    positives = np.bincount(sp, weights=admin, minlength=n)
    flags = np.where(positives == 0, 0.0, np.where(positives == counts, 1.0, np.nan))
    low = np.full(n, np.iinfo(np.int64).max, dtype=np.int64)
    high = np.full(n, -1, dtype=np.int64)
    np.minimum.at(low, sp, edits)
    np.maximum.at(high, sp, edits)
    if not np.array_equal(low, high):
        raise ValueError("Edit count changed within speaker")
    logs = np.full(n, np.nan)
    logs[low >= 0] = np.log1p(low[low >= 0])
    y = np.column_stack((flags, logs))
    controls = np.column_stack(
        (np.log(counts), np.bincount(sp, weights=length) / counts)
    )
    require_pin(fit.ROOT / "registration.json", REG)
    require_pin(
        fit.MODELS / "tags.npz",
        lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"],
    )
    with np.load(fit.MODELS / "tags.npz", allow_pickle=False) as d:
        tw = d["weights"][[TAG_MAP_V2.get(t) == "N4" for t in TAGS]].astype(float)
    registered = reading(cov, tw)
    rotated = []
    for i in range(200):
        if i % 10 == 0:
            check()
        rotated.append(reading(cov, heads(tw, "TP126", "rot", i)))
    observed = (x @ registered)[:, None]
    rr = (x @ np.stack(rotated).T).T[:, :, None]
    check()
    earlier = lane.read(week / "cards/TP108a-observed/result.json")
    reference = earlier["tables"]["allCells"]["cells"]
    respect = earlier["tables"]["groups"].index("Respect")
    rows = {}
    for j, name in enumerate(("administrator", "log1pEdits")):
        check()
        result = op.run(
            observed,
            y[:, j : j + 1],
            [(0, 0)],
            np.arange(n),
            person_level=True,
            covariates=controls,
            R_rot=rr,
            B=2000,
            seed=23,
        )
        c = result["pairs"][0]
        source = next(a for a in reference if a["j"] == respect and a["q"] == j)
        rows[name] = {
            "n": c["n"],
            "own": c["own"],
            "lo": c["own_lo"],
            "hi": c["own_hi"],
            "rotatedBand": [c["band_lo"], c["band_hi"]],
            "original": source["rho"],
            "originalN": source["n"],
            "checked": c["n"] == source["n"]
            and round(c["own"], 3) == round(source["rho"], 3),
            "call": single_call(c),
        }
    write(
        week / "cards/TP126/result.json",
        {
            "card": "TP126",
            "messages": len(sp),
            "speakers": n,
            "eligibleMessages": int(eligible.sum()),
            "rotations": 200,
            "tables": rows,
            "control": all(r["checked"] for r in rows.values())
            and rec["originalTagsReproduced"],
            "maxOriginalTagError": rec["maxTagAbsError"],
            "q61Pin": lane.pin(job / "done.json"),
            "earlierPin": lane.pin(week / "cards/TP108a-observed/result.json"),
            "limit": "The administrative flag and edit count measure standing on one site.",
        },
    )
    return 0
