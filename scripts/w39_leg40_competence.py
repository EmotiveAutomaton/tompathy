"""TP121 fits one training-only direction and transfers it unchanged across sources."""

import hashlib
import os
import time

import numpy as np
import word_table_lane as lane
from rapid_nulls import heads
from scipy.stats import spearmanr
from w39_cards import event_inputs
from w39_episodes import number
from w39_event import RATINGS
from w39_leg40 import write
from w39_source import SUPPORT
from w39_waves import frozen


def evaluate(x, y, who, mu, sd, direction, check):
    import op_own_cross as own

    z = (x - mu) / sd
    raw = z @ direction
    rotated = np.empty((200, len(z), 1))
    for i in range(200):
        check()
        rotated[i, :, 0] = z @ heads(direction[None, :], "TP121", "rot", i)[0]
    result = own.run(
        raw[:, None], y[:, None], [(0, 0)], who, R_rot=rotated, B=2000, seed=23
    )
    cell = result["pairs"][0]
    return {"cell": cell, "counts": len(y), "verdict": single_call(cell)}


def single_call(cell):
    required = [cell[k] for k in ("own_lo", "own_hi", "own", "band_hi")]
    if None in required:
        return "void"
    if cell["own_lo"] > 0 and cell["own"] > cell["band_hi"]:
        return "met"
    if cell["own_hi"] < cell["band_hi"]:
        return "missed"
    return "undecided"


def measure(week, check):
    import op_taught as op
    from w39_taught import measure as old

    out = week / "cards/TP121"
    out.mkdir(exist_ok=True, parents=True)
    control = out / "positive-control.json"
    if not control.exists():
        prior = old(week, "TP107b", check)
        c = prior["tables"]["columns"][prior["ratings"].index("balance/competence")]
        vals = [c[k] for k in ("r_taught", "r_taught_lo", "r_taught_hi")]
        write(
            control,
            {
                "observed": vals,
                "expected": [0.441, 0.392, 0.488],
                "matched": [round(v, 3) for v in vals] == [0.441, 0.392, 0.488],
            },
        )
    rows, d = frozen(week, SUPPORT, ("x",), check)
    ids = [r["writer"] for r in rows]
    if len(set(ids)) != len(rows):
        raise ValueError("Need-support unit is not one episode per writer")
    order = sorted(
        range(len(rows)),
        key=lambda i: hashlib.sha256(("TP121:23:" + ids[i]).encode()).digest(),
    )
    n = len(order) * 7 // 10
    train, test = np.array(order[:n]), np.array(order[n:])
    x = d["x"].astype(float)
    y = np.asarray(
        [
            np.mean([number(r["measures"].get("cs" + str(i))) for i in (1, 2, 3)])
            - np.mean([number(r["measures"].get("cf" + str(i))) for i in (1, 2, 3)])
            for r in rows
        ]
    )
    strata = np.asarray([int(float(r["measures"]["study"])) for r in rows])
    who = np.unique(ids, return_inverse=True)[1]
    tr_file = out / "transfer.json"
    if not tr_file.exists():
        transfer = op.transfer(
            x[train],
            y[train],
            who[train],
            x[test],
            y[test],
            who[test],
            n_perm=200,
            B=2000,
            seed=23,
            strata_train=strata[train],
        )
        write(tr_file, transfer)
    tr = lane.read(tr_file)["columns"][0]
    valid = train[np.isfinite(y[train])]
    head = out / "competence-direction.npz"
    if not head.exists():
        mu, sd = x[valid].mean(0), x[valid].std(0)
        sd[sd <= 0] = 1
        z = (x[valid] - mu) / sd
        yy = op._prep_y(y[valid, None], strata[valid])[:, 0]
        gram = z.T @ z
        penalty = tr["alpha"] * np.trace(gram) / len(z)
        direction = np.linalg.solve(gram + penalty * np.eye(len(mu)), z.T @ yy)
        tmp = head.with_name("competence-" + str(time.time_ns()) + ".partial")
        with tmp.open("xb") as f:
            np.savez_compressed(
                f,
                mu=mu,
                sd=sd,
                direction=direction,
                alpha=tr["alpha"],
                train=who[train],
            )
        os.replace(tmp, head)
    with np.load(head, allow_pickle=False) as h:
        mu, sd, vec = h["mu"], h["sd"], h["direction"]
        if not np.array_equal(h["train"], who[train]) or h["alpha"] != tr["alpha"]:
            raise ValueError("Saved training split or penalty differs")
    actual = float(
        spearmanr(((x[test] - mu) / sd) @ vec, y[test], nan_policy="omit").statistic
    )
    tests = {
        "original": lane.read(control),
        "reapplied": actual,
        "expectedTransfer": tr["r_transfer"],
        "directionReproduces": round(actual, 4) == round(tr["r_transfer"], 4),
    }
    tables = {
        "support/competence": evaluate(x[test], y[test], who[test], mu, sd, vec, check)
    }
    events, data, _ = event_inputs(week)
    for label in ("self_control", "effort"):
        tables["events/" + label] = evaluate(
            data["x"],
            events["Y"][:, list(RATINGS).index(label)],
            events["writer"],
            mu,
            sd,
            vec,
            check,
        )
    write(
        out / "result.json",
        {
            "card": "TP121",
            "counts": {
                "source": len(rows),
                "train": len(train),
                "test": len(test),
                "events": len(events["Y"]),
            },
            "control": tests,
            "directionPin": lane.pin(head),
            "transfer": tr,
            "tables": tables,
            "rotationSpace": "Saved direction rotated in training-standardized base coordinates.",
            "limit": "The head was taught on the source study’s prompts. Rated control over one recalled event is a proxy for competence.",
        },
    )
    return 0
