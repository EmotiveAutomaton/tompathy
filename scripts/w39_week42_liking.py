"""Audit TP129's sole positive correlation, using the now complete appraisal panel."""

import importlib.util
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy import sparse
from scipy.special import expit
from w39_week42_topup_lag import operator


def resid_held(values, plain, fold):
    """Out-of-fold residuals, keeping both partners in each held dialogue."""
    out = np.empty_like(values, dtype=float)
    for k in range(5):
        te = fold == k
        tr = ~te
        x = np.column_stack([np.ones(len(plain)), plain])
        coef, _, rank, _ = np.linalg.lstsq(x[tr], values[tr], rcond=None)
        if rank != x.shape[1]:
            raise ValueError("Dependent plain controls")
        out[te] = values[te] - x[te] @ coef
    return out


def module(path, pin, name):
    require_pin(path, pin)
    loader = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(m)
    return m


def measure(week, check):
    from rapid_nulls import heads
    from w39_cards import CHANNELS
    from w39_leg40_competence import single_call
    from w39_leg40_negotiation import LIKING
    from w39_leg40_partner import CHANNEL, HEAD, PRIDE, partner_outcome
    from w39_week41_dyads import turn_roles
    from w39_week41_plain import negotiation_lengths
    from w39_week42_lead import answer_panel, margins
    from w39_week42_parent_pairs import signed
    from w39_week42_rosters import all_turns
    from w39_week42_second import second_answers

    initial = week / "cards/TP129-partner/result.json"
    require_pin(
        initial, "f7d1c8fd43903948c498983fc8fa5d4d3e799386055fd9e3997466988468902f"
    )
    orig = lane.read(initial)
    base = week / "cards/TP156-TP129-partner/result.json"
    require_pin(
        base, "987a678b2d05ac968899dd4f08c5b7769912920923f4fd6f5f15e6655d98cfda"
    )
    before = lane.read(base)
    census = week / "cards/TP181-class/result.json"
    cls = next(
        r for r in lane.read(census)["rows"] if r["study"] == "R40-TP129-partner"
    )
    require_pin(week.parents[1] / cls["originalReport"], cls["originalReportPin"])
    if [k for k, v in orig["rows"].items() if v["call"] == "met"] != ["PLAY"]:
        raise ValueError("Original positive comparison changed")
    roster, who = turn_roles(week)
    root = week / "leg40/inputs/Q62-source"
    require_pin(root / "done.json", orig["q62Pin"])
    x = []
    scores = []
    pos = 0
    idx = CHANNELS.index("PLAY")
    for name, pin in sorted(lane.read(root / "done.json")["batches"].items()):
        check()
        require_pin(root / name, pin)
        with np.load(root / name, allow_pickle=False) as a:
            end = pos + len(a["who"])
            if not np.array_equal(a["who"], roster[pos:end]):
                raise ValueError("Q62 order changed")
            x.append(a["x"])
            scores.extend(a["ten"][:, idx])
            pos = end
    x = np.concatenate(x)
    means = sparse.csr_matrix(
        (1 / np.bincount(who)[who], (who, np.arange(len(who)))), shape=(2060, len(who))
    )
    if pos != 11919:
        raise ValueError("Q62 coverage differs")
    play = means @ np.asarray(scores)
    length, _ = negotiation_lengths(week, who)
    roster42 = all_turns(week)
    ids = [r["id"] for r in roster42]
    first, pins = answer_panel(week, "G51", 11919)
    if list(first) != ids or not np.array_equal(
        [int(r["writer"]) for r in roster42], who
    ):
        raise ValueError("Wrong T1 join")
    second, more = second_answers(week, "negotiation", ids)
    val, other = (
        means @ signed(second),
        means @ signed(np.asarray(list(first.values()), float)),
    )
    if not np.isfinite(np.r_[val, other]).all():
        raise ValueError("Incomplete rating")
    agreement = float(np.corrcoef(val, other)[0, 1])
    if not 0 < agreement <= 1:
        raise ValueError("No role-level agreement")
    plain = np.column_stack([length, val])
    roles = np.arange(2060) // 2
    raw = week.parent / "readers/data/casino/data/casino.json"
    require_pin(raw, orig["sourcePin"])
    outs = [
        [
            d["participant_info"][r]["outcomes"]
            for r in ("mturk_agent_1", "mturk_agent_2")
        ]
        for d in lane.read(raw)
    ]
    points = np.array([[o["points_scored"] for o in pair] for pair in outs], float)
    liking = np.array(
        [[1 + LIKING.index(o["opponent_likeness"]) for o in pair] for pair in outs],
        float,
    )
    y, pslope = partner_outcome(points, liking)
    if not np.isclose(pslope, orig["pointsSlope"]):
        raise ValueError("Point adjustment differs")
    fold = np.empty(1030, int)
    fold[np.random.default_rng(41).permutation(1030)] = np.arange(1030) % 5
    fold = fold[roles]
    model = week.parent / "week-20261122/TP58-candidate-b/payload/models"
    for name, h in [("channels", CHANNEL), ("pride", PRIDE), ("tags", HEAD)]:
        require_pin(model / (name + ".npz"), h)
    with (
        np.load(model / "channels.npz") as ch,
        np.load(model / "pride.npz") as pr,
        np.load(model / "tags.npz") as tg,
    ):
        weights = np.vstack(
            [ch["parameters"][:-1].T, pr["theta"].ravel()[:-1], tg["weights"]]
        )
        bias = ch["parameters"][-1, idx]
    if np.max(np.abs(expit(x @ weights[idx] + bias) - scores)) > 1e-5:
        raise ValueError("PLAY head does not reproduce")
    rot = []
    for i in range(200):
        if i % 5 == 0:
            check()
        rot.append(means @ expit(x @ heads(weights, "TP129", "rot", i)[idx] + bias))
    own = module(
        week / "bundle40/ops/op_own_cross.py", orig["operatorPin"], "fixed_tp129"
    )
    adj = resid_held(np.column_stack([y, play, *rot]), plain, fold)
    assoc = own.run(
        adj[:, 1:2],
        adj[:, :1],
        [(0, 0)],
        roles,
        R_rot=adj[:, 2:].T[:, :, None],
        B=2000,
        seed=23,
    )["pairs"][0]
    result = {
        k: assoc[k] for k in ("n", "own", "own_lo", "own_hi", "band_lo", "band_hi")
    }
    # Independent prediction check removes the rater's points on training dialogues only.
    extra = module(
        week / "bundle41/ops/op_topics_extra.py",
        before["baselineOperatorPin"],
        "fixed_tp156",
    )
    predictions = np.zeros((len(y), 4))
    target = np.zeros_like(y)
    for k in range(5):
        te = fold == k
        tr = ~te
        dialogues = tr[::2]
        coeff = np.linalg.lstsq(
            np.column_stack([np.ones(tr.sum()), points[dialogues].ravel()]),
            liking[dialogues].ravel(),
            rcond=None,
        )[0]
        yy = (liking - coeff[0] - coeff[1] * points)[:, ::-1].ravel()
        target[te] = yy[te]
        for j, xx in enumerate(
            (play[:, None], length, plain, np.column_stack([plain, play]))
        ):
            predictions[te, j] = extra._fit_predict(
                [xx[tr]], [[xx[te]]], yy[tr, None], 1.0
            )[0].ravel()

    def corr(a, b):
        return np.corrcoef(a, b)[0, 1]

    check()
    rng = np.random.default_rng(23)
    effects = []
    for i in range(2001):
        d = np.arange(1030) if i == 0 else rng.integers(1030, size=1030)
        rr = np.column_stack([2 * d, 2 * d + 1]).ravel()
        z = [corr(target[rr], a[rr]) for a in predictions.T]
        effects.append([*z, z[0] - z[2], z[3] - z[2]])
    evals = {}
    for j, k in enumerate(["play", "length", "plain", "combined", "lead", "adds"]):
        est, *bounds = np.r_[
            effects[0][j], np.quantile(np.asarray(effects)[1:, j], [0.025, 0.975])
        ]
        evals[k] = {"est": est, "lo": bounds[0], "hi": bounds[1]}
    # Preserve the original registered points-adjusted outcome for the packet's op_lead arm.
    op = operator(week)
    cal = week.parents[1] / "docs/exchange/r42/block-09/results/TP160-negotiation.json"
    m, mc, _ = margins(lane.read(cal)["aggregate"]["calibration"])
    fit = op.run(
        y,
        play[:, None],
        plain,
        folds=fold,
        group=roles,
        n_folds=5,
        B=2000,
        n_shuffle=200,
        seed=0,
        rel_b=[1.0, agreement],
        score_names=["partnerLiking"],
    )
    return {
        "association": result,
        "word": single_call(assoc),
        "replay": float(corr(y, play)),
        "original": orig["rows"]["PLAY"]["own"],
        "honest": evals,
        "priorForecasts": next(r for r in before["rows"] if r["reading"] == "PLAY"),
        "sharedAgreement": agreement,
        "predictive": fit,
        "margins": [m, mc],
        "predictiveWord": op.word(fit, m, mc),
        "dialogues": 1030,
        "roles": 2060,
        "turns": pos,
        "pins": {
            "parent": lane.pin(initial),
            "baseline": lane.pin(base),
            "rotation": orig["operatorPin"],
            "operator": lane.pin(Path(op.__file__)),
            "calibration": lane.pin(cal),
            "class": lane.pin(census),
            "G51": pins,
            "Q82": more,
        },
    }
