"""TP188. Reuse the original event-specific heads and frozen scores in verified row order."""
import time

import numpy as np
from scipy.special import expit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_cards import CHANNELS
from w39_key_events import intercept
from w39_week42_event_plain import half_mask
from w39_week42_r44_bind import EVENTS, TEXTS
from w39_week42_r44_strength import BLOCKS, STEPS, first_panel, operator

PINS = {
    "copies/carry/manifest.json": "26d8a62c71e72e1fbfc4ea77e30073befeb8b8d3d11d33bad3f675380e5b9fd9",
    "copies/carry/envent-ids.npy": "bc5a3b4b5486596eb3237a149c5336bbd206356fffec863f395b6c16de4cfa1c",
    "copies/carry/envent-mark.npz": "4188e6c97a0f85cc125260bba49ebb9c941f5bbe600b6953d9804e123894034f",
    "../week-20261122/jobs/Q21/receipt.json": "574e724abfdeafbe0ce067a495f21142cc0a557f9a560a1cf796ae816f1e8695",
    "../week-20261122/jobs/Q21/envent-ten.npz": "31c666aa93f76ee6ca7ec82f1e186a32638478864f77b33d37c776e816f197df",
    "copies/events.npz": EVENTS, "../rapid-20261127/inputs/envent.jsonl.gz": TEXTS,
}
KIND = dict(anger="RAGE", fear="FEAR", sadness="SADNESS", shame="SHAME",
            pride="PRIDE", disgust="DISGUST")
EXTRA = ("boredom", "guilt", "joy", "no-emotion", "relief", "surprise", "trust")


def verify_heads(x, weights, saved, original, labels):
    """The ninth column of the event panel is a frozen constant, without a fitted head."""
    selected = [CHANNELS.index(k) for k in labels]
    if (selected != [*range(8), 9] or np.ptp(original[:, 8]) != 0 or
            not np.array_equal(saved, original[:, selected]) or not np.isfinite(original).all()):
        raise ValueError("Different Q21 event scoring panel")
    bias = np.array([intercept(x, row, target) for row, target in zip(weights, saved.T, strict=True)])
    return bias


def load(week):
    for path, pin in PINS.items():
        require_pin(week/path, pin)
    ids, feelings, people, y, length = first_panel(week)
    carry = week/"copies/carry"
    q = week.parent/"week-20261122/jobs/Q21"
    labels = lane.read(carry/"manifest.json")["source"]["panels"]["envent"]["channels"]
    if not np.array_equal(ids, np.load(carry/"envent-ids.npy", allow_pickle=False)):
        raise ValueError("Event vector row order differs")
    require_pin(q/"envent-ten.npz", lane.read(q/"receipt.json")["outputs"]["envent-ten.npz"])
    with np.load(carry/"envent-mark.npz", allow_pickle=False) as a, \
            np.load(q/"envent-ten.npz", allow_pickle=False) as t:
        x, weights, saved, ten = a["x"], a["channels"], a["scores"], t["ten"]
    if x.shape != (6600, 384) or weights.shape != (9, 384) or ten.shape != (6600, 10):
        raise ValueError("Invalid event forecast dimensions")
    bias = verify_heads(x, weights, saved, ten, labels)
    return feelings, people, y, length, x, weights, ten, labels, bias


def rating(op, y, reading, length, who, j, rotations, margin):
    blocks = dict(plain=length[:, None], own=reading[:, [j]], others=np.delete(reading, j, axis=1))
    rot = {} if rotations is None else {"own": rotations[:, :, None]}
    r = op.run(y, blocks, who, ["plain"], STEPS, rot=rot, n_folds=5, B=2000, n_shuffle=200, seed=0)
    if r["void"]:
        return dict(channel=CHANNELS[j], void=True, reason=r["reason"])
    d = r["steps"]["own"]
    result = dict(channel=CHANNELS[j], void=False, counts=r["counts"],
                  own=d["mean_gain"], shuffles=d["shuffles"],
                  others=r["steps"]["others_after_own"]["mean_gain"])
    if margin is not None and rotations is not None:
        result["operatorReading"] = op.verdict(r, "adds", m=margin, step="own")
    return result


def rotations_for(x, weights, bias, active, check):
    if not active:
        return {}
    output = np.empty((200, len(x), len(active)))
    for i in range(200):
        if i % 5 == 0:
            check()
        rotated = heads(weights, "TP188", "rot", i)[active]
        output[i] = expit(x @ rotated.T + bias[active])
    return dict(zip(active, output.transpose(2, 0, 1), strict=True))


def measure(week, name, dest, check):
    start = time.monotonic()
    op, qualification = operator(week, "spark")
    source = week/"cards/TP188-cal-first/result.json"
    require_pin(source, "1b55b401468f72c888a017ae880504392ba921f389a1376b74b3b51f4b7d9249")
    cal = lane.read(source)
    if (cal["operator"] != BLOCKS or cal["qualification"] != qualification or
            cal["pins"] != dict(events=EVENTS, texts=TEXTS) or len(cal["table"]) != 14 or
            sum(row["n"] for row in cal["table"]) != 280):
        raise ValueError("Unbound strength calibration")
    allowed = {spec["events"]: cal["foundAtPointThree"][k] for k, spec in cal["shapes"].items()}
    if set(allowed) != {275, 550}:
        raise ValueError("Different first-source calibration shape")
    lattice = name.startswith("TP188-lattice-")
    halves = name == "TP188-halves-first"
    keys = list(KIND) if halves else [name.removeprefix("TP188-lattice-") if lattice else name.split("-")[1]]
    if not set(keys) <= set(EXTRA if lattice else KIND):
        raise ValueError("Unknown intensity cell")
    f, people, y, length, x, weights, ten, labels, bias = load(week)
    split = half_mask(people, 0)
    panels = []
    for k in keys:
        selected = f == k
        rated = list(CHANNELS) if lattice else [KIND[k]]
        active = [labels.index(ch) for ch in rated if ch in labels]
        check()
        rotations = rotations_for(x[selected], weights, bias, active, check)
        for half in ([0, 1] if halves else [None]):
            part = np.ones(selected.sum(), bool) if half is None else split[selected] == (half == 0)
            mask = selected.copy()
            mask[selected] = part
            cells = []
            for ch in rated:
                check()
                rot = rotations[labels.index(ch)][:, part] if ch in labels else None
                cell = rating(op, y[mask], ten[mask], length[mask], people[mask], CHANNELS.index(ch),
                              rot, None if lattice or not allowed[int(selected.sum())] else cal["margin"])
                cells.append(cell)
            panels.append(dict(feeling=k, half=half, writers=len(np.unique(people[mask])),
                               events=int(mask.sum()), cells=cells,
                               permitsWord=bool(not lattice and allowed[int(selected.sum())] and active)))
    return dict(inputs=PINS, operator=BLOCKS, qualification=qualification, seed=0,
                calibration=lane.pin(source), margin=cal["margin"], panels=panels,
                seconds=time.monotonic()-start,
                limit="SHAME has a constant held score and no rotated head. Lattice cells are descriptions. A decision needs calibration and both writer halves.")

