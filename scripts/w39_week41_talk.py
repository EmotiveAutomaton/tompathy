"""TP138. The two prespecified Competence readings on talk-page conversations."""

from pathlib import Path

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from tompathy_engine.packs.trigger import TAGS
from w39_standing_inputs import Q33_RECEIPT


def measure(week, name, check):
    import op_awards as op

    test = lane.read(week / "week41/selftests/awards.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("The awards operator is unqualified")
    old = week.parent / "day-20261128/archive-b/jobs/Q33"
    require_pin(old / "receipt.json", Q33_RECEIPT)
    rec = lane.read(old / "receipt.json")
    observed = week / "copies/TP108"
    meta = lane.read(observed / "inputs.json")
    if meta["sourceReceiptPin"] != Q33_RECEIPT:
        raise ValueError("Wrong conversation source")
    require_pin(observed / "observed.npz", meta["arrayPin"])
    with np.load(observed / "observed.npz", allow_pickle=False) as z:
        speakers, group, flag, curiosity = (
            z["speaker"],
            z["conversation"],
            z["admin"],
            z["tags"][:, TAGS.index("curiosity")],
        )
        substantive = z["length"] > 0
    n = len(group)
    if n != 391294 or not np.isin(flag, [0, 1]).all():
        raise ValueError("Unexpected talk-page standing table")
    tag_job = week / "jobs/Q61"
    tag_receipt = lane.read(tag_job / "done.json")
    if (
        tag_receipt["sourceReceiptPin"] != Q33_RECEIPT
        or not tag_receipt["originalTagsReproduced"]
    ):
        raise ValueError("Tag inputs are unbound")
    teacher = week / "cards/TP121/competence-direction.npz"
    require_pin(teacher, lane.read(teacher.parent / "result.json")["directionPin"])
    with np.load(teacher, allow_pickle=False) as z:
        mu, sd, direction = z["mu"], z["sd"], z["direction"].reshape(-1)
    tags = fit.MODELS / "tags.npz"
    require_pin(tags, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"])
    j = TAGS.index("curiosity")
    with np.load(tags, allow_pickle=False) as z:
        weights = np.vstack((direction, z["weights"]))
        bias = z["bias"][j]
    rotating = name.startswith("TP159-")
    base = np.empty((n, 384), np.float32)
    tagx = np.empty_like(base) if rotating else None
    cursor = 0
    for key, h in sorted(rec["artifacts"].items()):
        if not key.startswith("frozen/from-") or not key.endswith(".npz"):
            continue
        check()
        p = old / key
        require_pin(p, h)
        if p.name != f"from-{cursor:06}.npz":
            raise ValueError("Discontinuous talk data")
        with np.load(p, allow_pickle=False) as b:
            ids, x = b["id"], b["x"]
            end = cursor + len(ids)
            if not np.array_equal(b["tags"][:, j], curiosity[cursor:end]):
                raise ValueError("Changed message order")
            base[cursor:end] = x
        if rotating:
            f = tag_job / "batches" / p.name
            require_pin(f, tag_receipt["batches"][p.name])
            with np.load(f, allow_pickle=False) as b:
                if not np.array_equal(b["id"], ids):
                    raise ValueError("Different tag and base messages")
                tagx[cursor:end] = b["needX"]
        cursor = end
    if cursor != n or not np.isfinite(base).all():
        raise ValueError("Incomplete talk vectors")
    if rotating and not np.allclose(
        expit(tagx @ weights[j + 1] + bias), curiosity, atol=1e-5
    ):
        raise ValueError(
            "Rotations do not reproduce the original curiosity reading before rotation"
        )

    # Avoid a second 391294 x 384 floating-point array for the standardization.
    def taught(w):
        return base @ (w / sd) - mu @ (w / sd)

    keep = substantive
    info = {
        "Q33": Q33_RECEIPT,
        "TP108": lane.pin(observed / "inputs.json"),
        "Q61": lane.pin(tag_job / "done.json"),
        "directionPin": lane.pin(teacher),
        "operatorPin": test["sha256"],
        "messages": int(keep.sum()),
        "blankExcluded": int((~keep).sum()),
        "speakers": len(np.unique(speakers[keep])),
        "conversations": len(np.unique(group[keep])),
        "margin": 0.0016,
        "limit": "The administrative flag repeats for each speaker. All talk-page estimates are descriptive.",
    }
    out = week / "cards" / name
    real = week / "cards/TP138-talk/result.json"

    def fit_one(x, B, shuffles):
        return op.relative(
            flag[keep], x[keep], group[keep], B=B, n_shuffle=shuffles, seed=41, m=0.0016
        )

    if not rotating:
        rows = {}
        for label, values in (("taught", taught(direction)), ("curiosity", curiosity)):
            check()
            p = out / (label + ".json")
            if not p.exists():
                lane.write(p, {"sources": info, "table": fit_one(values, 2000, 200)})
            item = lane.read(p)
            if item["sources"] != info:
                raise ValueError("Stale talk comparison")
            rows[label] = item["table"]
        return dict(info, tables=rows)
    parent = lane.read(real)
    if any(parent[k] != v for k, v in info.items()):
        raise ValueError("Different registered talk-page population")
    parent_pin = lane.pin(real)
    draws = out / "draws"
    draws.mkdir(exist_ok=True)
    samples = []
    for i in range(200):
        check()
        p = draws / f"{i:03}.json"
        if not p.exists():
            rw = heads(weights, "TP159-TP138-talk", "rot", i)
            gains = [
                fit_one(a, 1, 0)["relative_minus_raw"]
                for a in (taught(rw[0]), expit(tagx @ rw[j + 1] + bias))
            ]
            lane.write(p, {"draw": i, "parentPin": parent_pin, "gains": gains})
        d = lane.read(p)
        if (d["draw"], d["parentPin"]) != (i, parent_pin):
            raise ValueError("Stale talk rotation")
        samples.append(d["gains"])
    if not np.isfinite(samples).all():
        raise ValueError("Nonfinite talk rotation")
    return dict(
        info,
        parentPin=parent_pin,
        draws=200,
        bands=dict(
            zip(
                ("taught", "curiosity"),
                np.quantile(samples, [0.025, 0.975], axis=0).T.tolist(),
                strict=True,
            )
        ),
    )
