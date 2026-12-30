"""TP285. Six within-Spark transfer directions, using only frozen feature banks."""

from itertools import permutations

import numpy as np
import r45_sources as sources
import r46_natural as natural
import r46_targets as targets
import r46_textproof as proof
import r47_prism as prism
import r47_room_inputs as inputs
import r48_rooms as rooms
import word_table_lane as lane
from r46_bind import key
from r46_features import batchwrite
from r46_text import components
from r48_lock import seed

ARMS = ("Glass38", "rank38", "full384", "twoLayer")
SHOTS = (0, 32, 64, 128)


def differences(x, g, indices):
    assert indices.ndim == 2 and indices.shape[1] == 2 and indices.dtype.kind in "ui"
    assert x.shape == (len(g), 384) and g.shape[1] == 38
    assert indices.min() >= 0 and indices.max() < len(g)
    return tuple(a[indices[:, 1]].astype(float) - a[indices[:, 0]] for a in (x, g))


def panel(x, g, labels, groups):
    n = len(labels)
    assert (
        x.shape == (n, 384)
        and g.shape == (n, 38)
        and labels.shape == groups.shape == (n,)
    )
    assert all(np.isfinite(a).all() for a in (x, g, labels))
    assert labels.min() >= 0 and labels.max() <= 1 and labels.min() < labels.max()
    assert len(np.unique(groups)) >= 11
    return x, g, labels.astype(float), np.unique(groups, return_inverse=True)[1]


def award(root, bound, check):
    old = root.parents[1] / "r46/dec26a"
    assert (
        lane.pin(sources.AREA / "20261203-r40/winning-args-corpus/STAGED.json")
        == bound["winning"]
    )
    src = old / "results/TP271-spark.json"
    assert lane.pin(src) == prism.SOURCES["TP271-spark"]
    natural.verified_producer(old)
    item = lane.read(src)["result"]["panels"]["cmv"]
    folder = old / "glass/cmv"
    check()
    proof.bank(folder, item["models"])
    check()
    saved = folder / "award-main.npz"
    assert lane.pin(saved) == item["scores"]["award-main"]["pin"]
    with np.load(folder / "inputs.npz", allow_pickle=False) as z:
        x, g = differences(z["base"], z["glass"], z["indices"])
    with np.load(saved, allow_pickle=False) as z:
        y, groups = z["y"], z["groups"]
    assert (
        len(y) == 6369 and len(np.unique(groups)) == 1418 and np.isin(y, [0, 1]).all()
    )
    return panel(x, g, y, groups), [item["models"]["features"], lane.pin(saved)]


def connected(code, prompt):
    links = [("p", key(prompt))]
    if code.strip() and code.strip() not in {"NA", "NaN"}:
        links.append(("scenario", code.strip()))
    return links


def repair_support(links):
    """Keep all links intact when a source cannot meet the existing panel floor."""
    count = len(np.unique(components(links)))
    return {"rows": len(links), "groups": count, "minimum": 11, "eligible": count >= 11}


def exchanges(root, plan, bound, check):
    old = root.parents[1] / "r47/dec28a"
    assert lane.pin(old / "dec28a-b17/plan.json") == plan["handoff"]
    previous = lane.read(old / "dec28a-b17/plan.json")
    (path,) = sources.checked("annomi-full-transcripts")
    assert [lane.pin(path)] == bound["annomi"]
    sessions = inputs.sessions(
        sources.project(
            path, ["transcript_id", "utterance_id", "interlocutor", "utterance_text"]
        ),
        check,
    )
    (study,) = [
        p
        for p in sources.checked("cheng-sycophancy-2026")
        if "study3" in p.stem.lower()
    ]
    assert [lane.pin(study)] == lane.read(root / "results/TP281-bind.json")["result"][
        "sources"
    ]["cheng-sycophancy-2026"]
    texts, repairs, links = [], [], []
    for code, log, y in sources.project(
        study, ["scenarioNum", "LUCIDStructuredLog", "repair_score"]
    ):
        p, a = targets.first_response(log)
        assert p.strip() and a.strip()
        texts.append((p, a))
        repairs.append(float(y))
        links.append(connected(code, p))
    assert len(texts) == 800 and all(1 <= s <= 7 for s in repairs)
    pairs, meta = inputs.assemble(sessions, texts)
    lookup, g, h = rooms.bank(old, previous, "annomi", pairs, meta)
    file = old / "glass" / inputs.PANEL / "inputs.npz"
    with np.load(file, allow_pickle=False) as z:
        x = z["base"]
    assert x.shape == (len(g), 384) and np.isfinite(x).all()

    def make(rows, labels, clusters):
        idx = np.array([[lookup[p], lookup[a]] for p, a in rows])
        return panel(*differences(x, g, idx), labels, components(clusters))

    support = repair_support(links)
    s3 = make(texts, (np.array(repairs) - 1) / 6, links) if support["eligible"] else None
    turns = list(targets.annomi(check))
    assert len(turns) == 4651
    anno = make(
        [(p, t) for p, t, *_ in turns],
        np.array([(v[0] + 1) / 2 for _, _, v, _ in turns]),
        [tags for *_, tags in turns],
    )
    return s3, anno, [h, lane.pin(file), lane.pin(study), lane.pin(path)], support


def weights(groups):
    inv, n = np.unique(groups, return_inverse=True, return_counts=True)[1:]
    return 1.0 / n[inv]


def adaptation(groups, name):
    """Group ids are contiguous. Use the smallest training capacity across folds."""
    fold = rooms.assign(groups, "transfer-" + name)
    assert set(fold) == set(range(5)) and len(
        set(zip(groups, fold, strict=True))
    ) == len(set(groups))
    order = sorted(np.unique(groups), key=lambda k: seed(f"TP285-adapt:{name}:{k}"))
    assignment = dict(zip(groups, fold, strict=True))
    pools = [[k for k in order if assignment[k] != f] for f in range(5)]
    budgets = [k for k in SHOTS if k <= min(map(len, pools))]
    chosen = np.array([a[: max(budgets)] for a in pools], dtype=int)
    return fold, budgets, chosen


def geometry(source, check):
    """No target text, label, or target moment enters the source transforms."""
    x, g, _, groups = source
    w = weights(groups)
    w = w / w.sum()
    a = x - w @ x
    b = g - w @ g
    check()
    u = np.linalg.eigh(a.T @ (w[:, None] * a))[1][:, -38:]
    c = a.T @ (w[:, None] * b)
    orth = np.linalg.qr(c, mode="complete")[0][:, 38:]
    assert np.max(np.abs(orth.T @ c)) < 1e-10

    def arms(x, g):
        return g, x @ u, x, np.column_stack((g, x @ orth))

    stats = []
    for z in arms(x, g):
        mean = w @ z
        scale = np.sqrt(w @ ((z - mean) ** 2)).clip(1e-6)
        stats.append((mean, scale))

    def transform(data):
        return [
            np.column_stack((np.ones(len(z)), (z - m) / s))
            for z, (m, s) in zip(arms(*data[:2]), stats, strict=True)
        ]

    return transform


def moments(a, y, groups):
    w = weights(groups)
    return a.T @ (w[:, None] * a), a.T @ (w * (2 * y - 1))


def predict(source, target, name, check):
    """Fit once per fold, budget and arm. No label is used to select an adaptation group."""
    transform = geometry(source, check)
    train = transform(source)
    test = transform(target)
    y, groups = target[2:]
    fold, budgets, chosen = adaptation(groups, name)
    logits = np.full((len(budgets), len(y), len(ARMS)), np.nan)
    for k, (z, q) in enumerate(zip(train, test, strict=True)):
        gram, rhs = moments(z, *source[2:])
        gram[1:, 1:] += 100 * np.eye(gram.shape[0] - 1)
        for j, n in enumerate(budgets):
            check()
            if not n:
                logits[j, :, k] = 2 * q @ np.linalg.solve(gram, rhs)
                continue
            for f in range(5):
                check()
                held = fold == f
                adapt = np.isin(groups, chosen[f, :n])
                assert not np.any(adapt & held) and len(set(groups[adapt])) == n
                extra, score = moments(q[adapt], y[adapt], groups[adapt])
                logits[j, held, k] = (
                    2 * q[held] @ np.linalg.solve(gram + extra, rhs + score)
                )
    assert np.isfinite(logits).all()
    return {
        "logits": logits,
        "fold": fold,
        "adapt": chosen,
        "shots": np.array(budgets),
        "y": y,
        "groups": groups,
    }


def summarize(data, name, check):
    y, groups = data["y"], data["groups"]
    pred = data["logits"]
    loss = np.logaddexp(0, pred) - y[None, :, None] * pred
    count = np.bincount(groups)
    assert count.min() > 0 and np.isfinite(loss).all()
    by_group = np.stack(
        [
            np.column_stack([np.bincount(groups, weights=v) / count for v in arm.T])
            for arm in loss
        ],
        axis=1,
    )
    gains = by_group[:, :, [1, 2, 1, 2]] - by_group[:, :, [0, 0, 3, 3]]
    # Identical draws across both sources predicting this target.
    rng = np.random.default_rng(seed("TP285-B-bootstrap:" + name))
    draws = []
    for _ in range(40):
        check()
        w = rng.multinomial(len(count), np.full(len(count), 1 / len(count)), size=50)
        draws.append(
            (w @ gains.reshape(len(count), -1) / len(count)).reshape(
                50, *gains.shape[1:]
            )
        )
    values = np.concatenate(draws)
    mean = gains.mean(0)
    low, high = np.quantile(values, [0.025, 0.975], axis=0)
    p = (1 + (values - mean >= mean - 1e-12).sum(0)) / 2001
    return {
        "rows": len(y),
        "groups": len(count),
        "shots": data["shots"].tolist(),
        "unavailable": sorted(set(SHOTS) - set(data["shots"].tolist())),
        "means": by_group.mean(0).tolist(),
        "gain": mean.tolist(),
        "lower": low.tolist(),
        "upper": high.tolist(),
        "p": p.tolist(),
    }


def run(root, plan, check):
    assert plan["step"] == "transfer-b" and plan["lane"] == "cpu"
    bound = lane.read(root / "results/TP285-bind.json")["result"]
    assert bound["d4"] is False and bound["weight"] <= 0.15
    a, h = award(root, bound, check)
    s, t, pins, support = exchanges(root, plan, bound, check)
    banks = {"award": a, "repair": s, "annomi": t}
    held = []
    if not support["eligible"]:
        assert s is None
        held = [f"{src}-to-{dst}" for src, dst in permutations(banks, 2)
                if "repair" in (src, dst)]
        del banks["repair"]
    folder = root / "transfer-B"
    folder.mkdir(exist_ok=True)
    control = {
        "inputs": h + pins,
        "program": plan["scripts"]["r48_transfer_b.py"],
        "protocol": plan["transferProtocol"],
        "calibration": plan["calibration"],
    }
    comparisons = {}
    for src, dst in permutations(banks, 2):
        check()
        name = src + "-to-" + dst
        path = folder / (name + ".npz")
        note = folder / (name + ".json")
        if not note.exists():
            data = predict(banks[src], banks[dst], dst, check)
            if not path.exists():
                batchwrite(path, **data)
            with np.load(path, allow_pickle=False) as saved:
                assert set(data) == set(saved.files) and all(
                    np.array_equal(v, saved[k]) for k, v in data.items()
                )
            row = summarize(data, dst, check)
            lane.write(
                note, {"control": control, "forecast": lane.pin(path), "result": row}
            )
        rec = lane.read(note)
        assert rec["control"] == control and rec["forecast"] == lane.pin(path)
        comparisons[name] = {**rec["result"], "forecast": rec["forecast"]}
    return dict(
        arms=list(ARMS),
        contrasts=["rank-Glass", "full-Glass", "rank-two", "full-two"],
        directions=comparisons,
        repairSupport=support,
        held=held,
        localOnly=True,
        **control,
    )
