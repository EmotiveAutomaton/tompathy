"""TP161. Compare the mapped tags and channels on original recalled-event ratings."""

import hashlib
import os
import sys
from contextlib import chdir
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_week42_cards import qualified

STEPS = [
    ("need_after_all", ["channel"], ["need"]),
    ("need_first", [], ["need"]),
    ("channel_after_need", ["need"], ["channel"]),
    ("channel_first", [], ["channel"]),
]
WRITER_PARENT = "2f5b714a5b97973035165b8460a8801d12a097b055624a4867877f71f82cee89"
GRIDS = {
    "TP172-TP161-ridge-0.3": (0.3, 5, True),
    "TP172-TP161-ridge-3": (3.0, 5, True),
    "TP172-TP161-ten-folds": (1.0, 10, True),
    "TP172-TP161-no-feeling": (1.0, 5, False),
}


def writer_halves(keys):
    if len(set(keys)) != len(keys) or any(not k for k in keys):
        raise ValueError("Each parent writer must supply one distinct key")
    order = sorted(
        range(len(keys)),
        key=lambda i: hashlib.sha256(("R42:half:" + keys[i]).encode()).digest(),
    )
    half = np.ones(len(keys), dtype=int)
    half[order[: len(keys) // 2]] = 0
    return half


def event_writer_halves(week, source_pin, who, ids, writer_count):
    source = week / "copies/events.npz"
    require_pin(source, source_pin)
    with np.load(source, allow_pickle=False) as f:
        by_key = dict(zip(f["id"].tolist(), f["writer"].tolist(), strict=True))
    if len(set(ids)) != len(ids) or set(ids) != set(by_key):
        raise ValueError("The event reports differ from the pinned source")
    keys = [set() for _ in range(writer_count)]
    for writer, text in zip(who, ids, strict=True):
        keys[writer].add(by_key[text])
    if any(len(cell) != 1 for cell in keys):
        raise ValueError("A parent writer maps to multiple opaque event keys")
    return writer_halves([next(iter(cell)) for cell in keys])


def replicated_halves(week, op, y, blocks, who, names, ids, rotations, check):
    p = week / "cards/TP161-writer/result.json"
    require_pin(p, WRITER_PARENT)
    parent = lane.read(p)
    if (
        parent["verdict"]["verdict"] != "met"
        or parent["result"]["score_names"] != names
    ):
        raise ValueError("An eligible TP161 primary result is required for the halves")
    halves = event_writer_halves(week, parent["sourcePins"]["eventRatings"], who, ids, len(y))
    unit = "TP168-TP161-writer"
    out = {}
    for h in range(2):
        check()
        mask = halves == h
        dest = week / "cards" / unit / f"half-{h}.json"
        binding = {
            "parent": WRITER_PARENT,
            "operator": parent["operatorPin"],
            "half": h,
            "writers": int(mask.sum()),
        }
        if dest.exists():
            saved = lane.read(dest)
            if saved["binding"] != binding:
                raise ValueError("The saved half has different inputs")
            result = saved["result"]
        else:
            result = op.run(
                y[mask],
                {k: v[mask] for k, v in blocks.items()},
                np.arange(mask.sum()),
                base=["feeling"],
                steps=STEPS,
                rot={"need": rotations[:, mask]},
                score_names=names,
                score_groups={"traits": names[:5], "appraisals": names[5:]},
            )
            lane.write(dest, {"binding": binding, "result": result})
        verdict = op.verdict(result, "adds", m=0.01, step="need_after_all", group="all")
        out[str(h)] = {"writers": int(mask.sum()), "result": result, "verdict": verdict}
    gains = [
        x["result"]["steps"]["need_after_all"]["groups"]["all"]["mean_gain"]["est"]
        for x in out.values()
    ]
    return {
        "unit": unit,
        "operatorPin": parent["operatorPin"],
        "parentPin": WRITER_PARENT,
        "halves": out,
        "oppositeSigns": bool(gains[0] * gains[1] < 0),
        "sourcePins": parent["sourcePins"],
        "membership": "Sort the original opaque event-writer keys by SHA-256 of R42:half: plus the key. Put the first floor(n/2) in the first half and the remainder in the second.",
    }


def averages(values, who):
    """Average each observed column independently in sorted writer order."""
    valid = np.isfinite(values)
    shape = (int(who.max()) + 1, values.shape[1])
    sums, counts = np.zeros(shape), np.zeros(shape, dtype=int)
    np.add.at(sums, who, np.where(valid, values, 0.0))
    np.add.at(counts, who, valid)
    return np.divide(sums, counts, out=np.full(shape, np.nan), where=counts > 0)


def outcomes_and_channels(week, ids, repeated, names):
    from rapid_inputs import key
    from rapid_outside import FROZEN, Q21, SOURCE, WEEK
    from tompathy_engine.eval.readers.tp39 import saved
    from w39_event import RATINGS

    if list(names[5:]) != list(RATINGS):
        raise ValueError("Original appraisal columns or their order differs")
    with chdir(week.parent.parent):
        require_pin(FROZEN / "receipt.json", SOURCE)
        path = saved(
            FROZEN, "envent-profile-forecasts.npz", lane.read(FROZEN / "receipt.json")
        )
        with np.load(path, allow_pickle=False) as f:
            original = [key("envent", str(i)) for i in f["ids"]]
        source = lane.read(WEEK / "Q21-transfer.json")
        mirror = Path(source["mirror"])
        require_pin(mirror / "receipt.json", Q21)
        q = lane.read(mirror / "receipt.json")
        original_ten = mirror / "envent-ten.npz"
        require_pin(original_ten, q["outputs"][original_ten.name])
        if not source["nativeExited"] or not source["priorFlockReleased"]:
            raise ValueError("Q21 release unverified")
        index = {v: i for i, v in enumerate(original)}
        if set(index) != set(ids) or len(index) != len(original) or len(ids) != 6600:
            raise ValueError("Original channel roster does not match TP141")
        with np.load(original_ten, allow_pickle=False) as f:
            ten = f["ten"][[index[i] for i in ids]]
        if ten.shape != (6600, 10) or not np.isfinite(ten).all():
            raise ValueError("Missing original channel readings")
    p = week / "copies/events.npz"
    require_pin(p, lane.read(p.with_suffix(".json"))["pin"])
    with np.load(p, allow_pickle=False) as f:
        index = {v: i for i, v in enumerate(f["id"].tolist())}
        if (
            set(index) != set(ids)
            or len(f["id"]) != len(ids)
            or f["Y"].shape != (len(ids), 22)
        ):
            raise ValueError("Per-event appraisal rows differ")
        y = np.column_stack((repeated[:, :5], f["Y"][[index[i] for i in ids]]))
    return (
        y,
        ten,
        {
            "eventRatings": lane.pin(p),
            "ten": q["outputs"][original_ten.name],
            "Q21": Q21,
        },
    )


def signed_weights(op, blocks, targets, names, tags):
    """Use the operator's block scaling, fitted intercept and ridge of one."""
    tr = np.arange(len(targets))
    X = np.hstack(
        [op._scale_block(blocks[k], tr) for k in ("feeling", "channel", "need")]
    )
    result = {}
    for j, name in enumerate(names):
        mask = np.isfinite(targets[:, j])
        if mask.sum() < 3:
            result[name] = None
            continue
        x = X[mask] - X[mask].mean(axis=0)
        y = targets[mask, j] - targets[mask, j].mean()
        weights = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ y)
        result[name] = dict(zip(tags, weights[-len(tags) :].tolist(), strict=True))
    return result


def fit(week, unit, check):
    from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS
    from w39_week41_plain import event_plain_rows
    from w39_week41_topics import event_panel

    if unit not in (
        "TP161-writer",
        "TP161-text",
        "TP161-apart",
        "TP161-plain",
        "TP168-TP161-writer",
        *GRIDS,
    ):
        raise ValueError("Unregistered block comparison")
    op = qualified(week, "blocks")
    d, who, repeated, feeling, names, ids, head = event_panel(week, check)
    y, ten, sources = outcomes_and_channels(week, ids, repeated, names)
    mapped = [i for i, t in enumerate(TAGS) if t in TAG_MAP_V2]
    apart = [i for i, t in enumerate(TAGS) if t not in TAG_MAP_V2]
    if len(mapped) != 17 or {TAGS[i] for i in apart} != {"romance", "indep"}:
        raise ValueError("Need map changed")
    people = np.unique(who)
    if not np.array_equal(people, np.arange(2379)) or len(np.unique(feeling)) != 13:
        raise ValueError("Changed writer or assigned-feeling roster")
    blocks = {
        "feeling": np.eye(13)[feeling],
        "channel": ten,
        "need": d["tags"][:, mapped],
    }
    ridge, folds, hold_feeling = GRIDS.get(unit, (1.0, 5, True))
    base = ["feeling"] if hold_feeling else []
    if unit in GRIDS:
        require_pin(week / "cards/TP161-writer/result.json", WRITER_PARENT)
    steps = list(STEPS)
    if unit == "TP161-apart":
        blocks["apart"] = d["tags"][:, apart]
        steps.append(("apart_after_all", ["channel", "need"], ["apart"]))
    if unit == "TP161-plain":
        blocks["plain"], word_source = event_plain_rows(week, ids)
        sources["wordCounts"] = lane.pin(word_source)
        base.append("plain")
    by_writer = unit != "TP161-text"
    if by_writer:
        y = averages(y, who)
        blocks = {k: averages(x, who) for k, x in blocks.items()}
    with np.load(head, allow_pickle=False) as f:
        weights, bias = f["weights"][mapped], f["bias"][mapped]
    rotations = np.empty((200, *blocks["need"].shape), dtype=float)
    for i in range(len(rotations)):
        check()
        rotated = expit(d["needX"] @ heads(weights, "TP161", "rot", i).T + bias)
        rotations[i] = averages(rotated, who) if by_writer else rotated
    check()
    if unit == "TP168-TP161-writer":
        return replicated_halves(week, op, y, blocks, who, names, ids, rotations, check)
    result = op.run(
        y,
        blocks,
        people if by_writer else who,
        base=base,
        steps=steps,
        rot={"need": rotations},
        ridge=ridge,
        n_folds=folds,
        score_names=names,
        score_groups={"traits": names[:5], "appraisals": names[5:]},
    )
    check()
    out = {
        "unit": unit,
        "result": result,
        "sourcePins": dict(sources, head=lane.pin(head)),
        "operatorPin": lane.pin(week / "bundle42/ops/op_blocks.py"),
        "role": "registered" if unit == "TP161-writer" else "descriptive",
    }
    if not result["void"]:
        out["registeredStepRows"] = op.release_rows(result, "need_after_all")
        out["nAboveBand"] = result["steps"]["need_after_all"]["groups"]["all"][
            "n_above_band"
        ]
    if unit == "TP161-writer":
        out["verdict"] = op.verdict(
            result, "adds", m=0.01, step="need_after_all", group="all"
        )
        out["signedNeedWeights"] = signed_weights(
            op,
            blocks,
            y,
            names,
            ["acceptance" if TAGS[i] == "belonging" else TAGS[i] for i in mapped],
        )
    if unit in GRIDS:
        out["parentPin"] = WRITER_PARENT
        out["base"] = base
    return out


def measure(week, unit, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / unit / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), unit]
    if not dest.exists() and guarded_child(cmd, check):
        raise RuntimeError("TP161 operator exited before saving its result")
    result = lane.read(dest)
    if result["unit"] != unit or result["operatorPin"] != lane.pin(
        week / "bundle42/ops/op_blocks.py"
    ):
        raise ValueError("Saved TP161 result has different provenance")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    root, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(root)
    lane.write(
        root / "cards" / unit / "operator-result.json",
        fit(root, unit, lambda: check(root, Path(os.environ["W39_BLOCK_DIR"]))),
    )
