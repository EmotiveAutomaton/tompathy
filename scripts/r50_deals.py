"""Paired CaSiNo allocation arm only. Never choose a satisfaction roster by its outcome."""

import itertools
import json
import sqlite3

import numpy as np
import word_table_lane as lane
from r46_anchor import ISSUES, inputs
from r46_features import batchwrite
from r47_rooms import cache
from r50_approval import apply
from r50_c1 import RIVALS, approval_x, geometry, joint_x, lexical, regress, summary
from r50_forum import approval
from r50_lock import seed

SAT = (
    "Extremely dissatisfied",
    "Slightly dissatisfied",
    "Undecided",
    "Slightly satisfied",
    "Extremely satisfied",
)
LIKE = (
    "Extremely dislike",
    "Slightly dislike",
    "Undecided",
    "Slightly like",
    "Extremely like",
)
IDS = ("mturk_agent_1", "mturk_agent_2")
CODES = {"proself": 0, "prosocial": 1, "unclassified": np.nan}
ALL = np.array(list(itertools.product(range(4), repeat=3)))


def project(s):
    # Match the cached opening roster by original position, selecting only authorized fields.
    fields = [
        "chat_logs[0].id",
        "chat_logs[1].id",
        "chat_logs[#-1].text",
        "chat_logs[#-1].id",
        "chat_logs[#-2].text",
        "chat_logs[#-2].id",
        "chat_logs[#-2].task_data",
    ]
    for seat in IDS:
        fields.extend(
            "participant_info." + seat + "." + field
            for field in (
                "value2issue",
                "outcomes.points_scored",
                "personality.svo",
                "outcomes.satisfaction",
                "outcomes.opponent_likeness",
            )
        )
    cols = ",".join("json_extract(value,'$." + f + "')" for f in fields)
    with sqlite3.connect(":memory:") as db:
        return list(
            db.execute(
                "select "
                + cols
                + " from json_each(?) where json_array_length(value,'$.annotations')>0 order by key",
                (s,),
            )
        )


def allocation(row):
    first, second, end, recipient, offer, sender, detail, *sides = row
    assert {first, second} == set(IDS) and end == "Accept-Deal"
    if offer != "Submit-Deal" or {recipient, sender} != set(IDS):
        return None
    payload = json.loads(detail)
    order = [json.loads(sides[i]) for i in (0, 5)]
    ranks = np.array(
        [
            [
                5
                - ["High", "Medium", "Low"].index(
                    next(k for k in ("High", "Medium", "Low") if v[k] == item)
                )
                for item in ISSUES
            ]
            for v in order
        ]
    )
    assert (np.sort(ranks, axis=1) == [3, 4, 5]).all()
    values = np.array(
        [
            [
                int(payload["issue2youget" if who == sender else "issue2theyget"][k])
                for k in ISSUES
            ]
            for who in IDS
        ]
    )
    points = (values * ranks).sum(1)
    if (
        (values < 0).any()
        or (values.sum(0) != 3).any()
        or not np.array_equal(points, [sides[1], sides[6]])
    ):
        return None
    possible = np.column_stack([ALL @ ranks[0], (3 - ALL) @ ranks[1]])
    efficient = not ((possible >= points).all(1) & (possible > points).any(1)).any()
    breach = values[np.arange(2), ranks.argmax(1)] == 0
    answers = np.array(
        [
            [
                SAT.index(sides[i + 3]) + 1,
                LIKE.index(sides[i + 4]) + 1,
                points.sum(),
                points[i // 5],
                CODES[sides[i + 2]],
                breach[1 - i // 5],
            ]
            for i in (0, 5)
        ]
    )
    return answers, efficient


def coefficient(matrix, satisfaction, rng, check):
    k = matrix.shape[-1]
    counts = np.isfinite(matrix).all(2)
    y = np.where(counts, satisfaction, 0.0)
    x = np.where(counts[:, :, None], matrix, 0.0)
    gram = np.einsum("nsi,nsj->nij", x, x)
    rhs = np.einsum("nsi,ns->ni", x, y)

    def solve(index):
        a = gram[index].sum(0)
        if np.linalg.matrix_rank(a) < k:
            return None
        return np.linalg.solve(a, rhs[index].sum(0))[-1]

    point = solve(np.arange(len(x)))
    out = {
        "identifiable": point is not None,
        "sides": int(counts.sum()),
        "dialogues": int(counts.any(1).sum()),
    }
    if point is None:
        return out, np.empty(0)
    samples = []
    for j in range(2000):
        if j % 100 == 0:
            check()
        theta = solve(rng.integers(0, len(x), len(x)))
        if theta is not None:
            samples.append(theta)
    b = np.asarray(samples)
    out.update(beta=float(point), validDraws=len(samples))
    if len(samples) == 2000:
        out.update(
            ci=np.quantile(b, [0.025, 0.975]).tolist(),
            p=float((1 + ((b - point) <= point).sum()) / 2001),
        )
    return out, b


def association(answers, x, check):
    y, _, total, own, care, breach = answers.T
    warm = x[:, 3]
    other = warm.reshape(-1, 2)[:, ::-1].ravel()
    interaction = care * breach
    base = [np.ones(len(y)), care, breach, own, warm, other]
    results = {"unclassified": int(np.isnan(care).sum()), "breaches": int(breach.sum())}
    draws = {}
    for label, features in (("own", base), ("sum", [*base, total])):
        design = np.column_stack([*features, interaction]).reshape(len(y) // 2, 2, -1)
        rng = np.random.default_rng(seed("TP296:deal-association"))
        results[label], draws[label] = coefficient(design, y.reshape(-1, 2), rng, check)
    return results, draws


def forecasts(pairs, x, answers, head, groups, check):
    folds = sorted(np.unique(groups), key=lambda k: seed(f"TP296:deal:{k}"))
    mapping = {k: i % 5 for i, k in enumerate(folds)}
    fold = np.array([mapping[k] for k in groups])
    proxy = apply(head, approval_x(x))
    design = np.column_stack((x[:, :4], proxy))
    estimates = np.full((len(groups), 3, 4), np.nan)
    scale = np.zeros((len(groups), 3))
    for j in range(5):
        check()
        te = fold == j
        tr = ~te
        z = joint_x(x, tr)
        words = lexical(pairs, tr, z.shape[1], f"TP296:deal:{j}")
        features = (
            x[:, :4],
            design,
            np.column_stack((design, words)),
            np.column_stack((design, z)),
        )
        scale[te] = answers[tr, :3].std(0)
        for i in range(3):
            for idx, a in enumerate(features):
                estimates[te, i, idx] = regress(a, answers[:, i], tr, te)
    assert np.isfinite(estimates).all() and (scale > 0).all()
    for i, label in enumerate(("satisfaction", "liking", "jointPoints")):
        pred = estimates[:, i]
        unit = scale[:, i]
        y = answers[:, i]
        loss = 0.5 * ((pred - y[:, None]) / unit[:, None]) ** 2
        rec = {
            "y": y,
            "loss": loss,
            "fold": fold,
            "pred": pred,
            "scale": unit,
            "proxy": proxy,
        }
        result, draw = summary(rec, groups, "deal:" + label, check)
        yield label, result, rec, draw


def run(root, out, check):
    from r50_cheng import save

    check()
    src = root.parents[1] / "readers/data/casino/data/casino.json"
    assert (
        lane.pin(src)
        == lane.read(root / "results/TP296-bind-W.json")["result"]["casino"]
    )
    s = src.read_text("utf8")
    rows = project(s)
    n, openings, _, _ = inputs(s)
    assert n == len(rows) == len(openings) == 396
    glass, _, pin = cache(
        root.parents[1] / "r46/dec26a", "casino-opening-D3-v1", openings
    )
    check()
    accepted = [j for j, row in enumerate(rows) if row[2] == "Accept-Deal"]
    assert len(accepted) == 389
    pairs, bank, results = [], [], []
    efficient = 0
    for j in accepted:
        row = rows[j]
        value = allocation(row)
        if value is None:
            continue
        answers, ok = value
        efficient += int(ok)
        results.append(answers)
        for who in IDS:
            seat = row[:2].index(who)
            pairs.append((openings[j][seat], openings[j][1 - seat]))
            bank.append(glass[j, [seat, 1 - seat]])
    count = len(results)
    assert count > 10
    x = geometry(pairs, np.stack(bank))
    a = np.vstack(results)
    groups = np.repeat(np.arange(count), 2)
    assoc, draws = association(a, x, check)
    path = out / "allocation.npz"
    assert not path.exists()
    batchwrite(path, answers=a, warmth=x[:, 3], groups=groups, **draws)
    panels = {}
    for label, score, rec, draw in forecasts(
        pairs, x, a, approval(root), groups, check
    ):
        score["pin"] = save(out, label, rec, groups, draw)
        panels[label] = score
    return {
        "features": pin,
        "checked": len(accepted),
        "inconsistent": len(accepted) - count,
        "deals": count,
        "efficient": efficient,
        "columns": list(RIVALS),
        "association": assoc,
        "allocation": lane.pin(path),
        "forecasts": panels,
        "fullRoster": False,
    }
