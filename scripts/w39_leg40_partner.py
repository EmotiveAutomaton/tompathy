"""TP129. Compare both roles' mean readings with the opposite partner's liking."""

import gzip
import itertools
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_content import CHANNEL, PRIDE
from rapid_gpu import require_pin
from rapid_head_check import HEAD
from rapid_nulls import heads
from scipy import sparse
from scipy.special import expit
from w39_cards import CHANNELS
from w39_episodes import GROUPS, group_scores
from w39_leg40 import write
from w39_leg40_competence import single_call
from w39_leg40_negotiation import LIKING


def partner_outcome(points, liking):
    points, liking = np.asarray(points, float), np.asarray(liking, float)
    if (
        points.shape != liking.shape
        or points.ndim != 2
        or points.shape[1] != 2
        or not np.isfinite([points, liking]).all()
    ):
        raise ValueError("Expected two finite ratings and points per dialogue")
    design = np.column_stack((np.ones(points.size), points.ravel()))
    params, _, rank, _ = np.linalg.lstsq(design, liking.ravel(), rcond=None)
    if rank != 2:
        raise ValueError("Point adjustment has no variation")
    residual = liking - (design @ params).reshape(liking.shape)
    return residual[:, ::-1].ravel(), float(params[1])


def shuffled_partners(out, parent, readings, rotations, y, check):
    import op_own_cross as op

    original = lane.read(parent)
    names = CHANNELS + GROUPS
    eligible = [
        i for i, name in enumerate(names) if original["rows"][name]["call"] == "met"
    ]
    if not eligible:
        raise ValueError("No primary met result")
    dialogues = np.arange(len(y)) // 2
    target_pairs = y.reshape(-1, 2)
    parent_pin = lane.pin(parent)
    table = {}
    for i in eligible:
        records = []
        for draw in range(200):
            check()
            file = out / "draws" / names[i] / f"{draw:03}.json"
            seed = [23, 132, draw]
            if file.exists():
                row = lane.read(file)
                if row["parent"] != parent_pin or row["seed"] != seed:
                    raise ValueError("A saved shuffle belongs to another source")
            else:
                order = np.random.default_rng(seed).permutation(len(target_pairs))
                result = op.run(
                    readings[:, i : i + 1],
                    target_pairs[order].reshape(-1, 1),
                    [(0, 0)],
                    dialogues,
                    R_rot=rotations[:, :, i : i + 1],
                    B=2000,
                    seed=23,
                )["pairs"][0]
                row = {
                    "seed": seed,
                    "parent": parent_pin,
                    "rho": result["own"],
                    "call": single_call(result),
                }
                write(file, row)
            records.append(row)
            if (draw + 1) % 10 == 0:
                write(
                    out / "progress.json",
                    {"reading": names[i], "completed": draw + 1, "total": 200},
                )
        table[names[i]] = {
            "primary": original["rows"][names[i]],
            "draws": len(records),
            "met": sum(v["call"] == "met" for v in records),
            "undecided": sum(v["call"] == "undecided" for v in records),
            "missed": sum(v["call"] == "missed" for v in records),
            "void": sum(v["call"] == "void" for v in records),
        }
    write(
        out / "result.json",
        {
            "card": "TP132-partner",
            "rows": table,
            "dialogues": len(target_pairs),
            "parentPin": parent_pin,
            "operatorPin": lane.pin(Path(op.__file__)),
            "limit": "Shuffling the pair of role outcomes across dialogues removes their link to a particular conversation while preserving dependence within a dialogue. It measures chance calls under this test.",
        },
    )
    return 0


def measure(week, check, *, shuffle=False):
    import op_own_cross as op

    folder = week / "leg40/inputs/Q62-source"
    done = lane.read(folder / "done.json")
    input_path = week / "leg40/inputs/q62-turns.json"
    require_pin(input_path, done["inputPin"])
    intake = lane.read(input_path)
    turns = input_path.parent / intake["file"]
    require_pin(turns, intake["sha256"])
    binding = week / "cards/TP129-binding/result.json"
    require_pin(binding, intake["bindingPin"])
    source = week.parent / "readers/data/casino/data/casino.json"
    require_pin(source, lane.read(binding)["sourcePin"])
    who, x, tx, ten, logits = [], [], [], [], []
    with gzip.open(turns, "rt", encoding="utf8") as f:
        roster = map(json.loads, f)
        for name, digest in sorted(done["batches"].items()):
            check()
            require_pin(folder / name, digest)
            with np.load(folder / name, allow_pickle=False) as d:
                expected = np.array(
                    [row[:2] for row in itertools.islice(roster, len(d["who"]))]
                )
                if not np.array_equal(d["who"], expected):
                    raise ValueError(
                        "Dialogue and speaker order differs from the bound ordinary turns"
                    )
                for key, ls in [
                    ("who", who),
                    ("x", x),
                    ("needX", tx),
                    ("ten", ten),
                    ("tagLogits", logits),
                ]:
                    ls.append(d[key])
        if next(roster, None) is not None:
            raise ValueError("Ordinary turns are missing from Q62")
    who, x, tx, ten, logits = map(np.concatenate, (who, x, tx, ten, logits))
    roles = who[:, 0] * 2 + who[:, 1]
    people = int(done["participants"])
    if people != 2060 or len(roles) != done["rows"] or set(roles) != set(range(people)):
        raise ValueError("Incomplete negotiation role roster")
    mean = sparse.csr_matrix(
        (1 / np.bincount(roles)[roles], (roles, np.arange(len(roles)))),
        shape=(people, len(roles)),
    )
    root = week.parent / "week-20261122/TP58-candidate-b/payload/models"
    for name, pin in [("channels", CHANNEL), ("pride", PRIDE), ("tags", HEAD)]:
        require_pin(root / (name + ".npz"), pin)
    with (
        np.load(root / "channels.npz", allow_pickle=False) as h,
        np.load(root / "pride.npz", allow_pickle=False) as p,
        np.load(root / "tags.npz", allow_pickle=False) as t,
    ):
        active = np.arange(9)[h["active"]].tolist() + [9]
        cw = np.vstack((h["parameters"][:-1].T, p["theta"].ravel()[:-1]))
        cb = np.r_[h["parameters"][-1], p["theta"].ravel()[-1]]
        tw, tb = t["weights"], t["bias"]
    diffs = [
        float(np.max(np.abs(expit(x @ cw.T + cb) - ten[:, active]))),
        float(np.max(np.abs(tx @ tw.T + tb - logits))),
    ]
    if len(active) != 10 or not np.isfinite(diffs).all() or max(diffs) > 1e-5:
        raise ValueError(
            "Original ten channels and nineteen tag logits do not reproduce"
        )
    y, xpoints, likes = [], [], []
    for d in json.loads(source.read_bytes()):
        outcomes = [
            d["participant_info"][r]["outcomes"]
            for r in ("mturk_agent_1", "mturk_agent_2")
        ]
        xpoints.append([v["points_scored"] for v in outcomes])
        likes.append([LIKING.index(v["opponent_likeness"]) + 1 for v in outcomes])
    y, slope = partner_outcome(xpoints, likes)
    if len(y) != people:
        raise ValueError("Outcome roster differs from the participant means")
    readings = mean @ np.column_stack((ten, group_scores(logits)))
    rotations = []
    for i in range(200):
        if i % 10 == 0:
            check()
        joint = heads(np.vstack((cw, tw)), "TP129", "rot", i)
        chan = expit(x @ joint[: len(cw)].T + cb)
        tags = group_scores(tx @ joint[len(cw) :].T + tb)
        rotations.append(mean @ np.column_stack((chan, tags)))
    rotations = np.stack(rotations)
    if shuffle:
        parent = week / "cards/TP129-partner/result.json"
        record = lane.read(parent)
        if (
            record["q62Pin"] != lane.pin(folder / "done.json")
            or record["sourcePin"] != lane.pin(source)
            or record["operatorPin"] != lane.pin(Path(op.__file__))
        ):
            raise ValueError("The shuffle inputs must match the primary comparison")
        return shuffled_partners(
            week / "cards/TP132-partner", parent, readings, rotations, y, check
        )
    rows = {}
    for j, name in enumerate(CHANNELS + GROUPS):
        check()
        # People are already averaged. A dialogue draw keeps both reciprocal perspectives together.
        result = op.run(
            readings[:, j : j + 1],
            y[:, None],
            [(0, 0)],
            np.arange(people) // 2,
            R_rot=rotations[:, :, j : j + 1],
            B=2000,
            seed=23,
        )
        v = result["pairs"][0]
        rows[name] = {
            k: v[k] for k in ("n", "own", "own_lo", "own_hi", "band_lo", "band_hi")
        }
        rows[name]["call"] = single_call(v)
    write(
        week / "cards/TP129-partner/result.json",
        {
            "card": "TP129-partner",
            "dialogues": done["dialogues"],
            "participants": people,
            "turns": len(roles),
            "pointsSlope": slope,
            "likingScale": [1, 5],
            "maxChannelError": diffs[0],
            "maxTagLogitError": diffs[1],
            "rows": rows,
            "rotations": 200,
            "dialogueDraws": 2000,
            "q62Pin": lane.pin(folder / "done.json"),
            "bindingPin": lane.pin(binding),
            "sourcePin": lane.pin(source),
            "operatorPin": lane.pin(Path(op.__file__)),
            "modelPins": {"channels": CHANNEL, "pride": PRIDE, "tags": HEAD},
            "limit": "A single negotiation with a stranger gives one rating. Released roles link people within a dialogue only; repeated people across dialogues cannot be clustered.",
        },
    )
    return 0
