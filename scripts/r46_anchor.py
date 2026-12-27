"""First, private TP271 anchor component. No voice labels, deal results or future turns."""

import hashlib
import itertools
import json
import sqlite3
from pathlib import Path

import numpy as np
import r46_features as features
import word_table_lane as lane
from r46_bind import key
from r46_glass import GRID, norm
from r46_lock import seed
from r46_panels import ci
from r46_text import plain

UNIT = "TP271-anchors"
PART = "casino-opening-D3-v1"
BIND = "61c37112df879c0c18d36a607e720a5633089568d5eccf7538615d7887fa74a2"
CAL = "9534a419bd543929de8a194307fe91febab3696fb42565466574f87489de0aa1"
SOURCE = "4f2c4560a0070906ed018c3f0766e35f8f8f31b36274ebf35b608621915744ab"
ISSUES = ("Food", "Water", "Firewood")


def tightness(a, b):
    """How little joint surplus is available from the assigned value orders?"""

    def weights(d):
        order = [d[k] for k in ("High", "Medium", "Low")]
        if set(order) != set(ISSUES):
            raise ValueError("Invalid assigned ranking")
        return np.array([5 - order.index(k) for k in ISSUES])

    best = 3 * np.maximum(weights(a), weights(b)).sum()
    assert best in (36, 39, 42)
    return (42 - int(best)) / 6


def inputs(source):
    """Exactly two log positions. Never advance to find a usable outcome."""
    query = """
      with eligible as materialized (
       select key,value from json_each(?) where json_array_length(value,'$.annotations')>0
      )
      select json_extract(value,'$.participant_info.mturk_agent_1.value2issue'),
             json_extract(value,'$.participant_info.mturk_agent_2.value2issue'),
             json_extract(value,'$.chat_logs[0].id'),
             json_extract(value,'$.chat_logs[1].id'),
             coalesce(json_extract(value,'$.chat_logs[0].task_data'),'') in ('','[]','{}',0),
             coalesce(json_extract(value,'$.chat_logs[1].task_data'),'') in ('','[]','{}',0),
             json_extract(value,'$.chat_logs[0].text'),
             json_extract(value,'$.chat_logs[1].text')
      from eligible order by key
    """
    rows, targets, lookup, groups = [], [], {}, []
    with sqlite3.connect(":memory:") as db:
        roster = list(db.execute(query, (source,)))
    for a, b, x, y, first, second, prompt, reply in roster:
        if not (first and second and {x, y} == {"mturk_agent_1", "mturk_agent_2"}):
            continue
        if not all(isinstance(t, str) and t.strip() for t in (prompt, reply)):
            continue
        pair = (prompt.strip(), reply.strip())
        rows.append(pair)
        targets.append(tightness(json.loads(a), json.loads(b)))
        groups.append(lookup.setdefault(tuple(map(key, pair)), len(lookup)))
    return len(roster), rows, np.asarray(targets), np.asarray(groups)


def partition(groups):
    unique = sorted(set(groups), key=lambda v: seed(f"{PART}/{v}"))
    if len(unique) < 11:
        raise ValueError("Insufficient independent opening pairs")
    fold = {v: i % 5 for i, v in enumerate(unique)}
    return np.array([fold[v] for v in groups])


def predict(x, y, train, test):
    """Paired ridge paths. Use the same penalty for either model at a given step."""
    x = norm(x, train)
    center = y[train].mean()

    def path(a):
        t = a[train]
        gram = t.T @ t
        rhs = t.T @ (y[train] - center)
        eye = np.eye(len(rhs))
        w = np.column_stack([np.linalg.solve(gram + lam * eye, rhs) for lam in GRID])
        return a[test] @ w + center, w

    null, _ = path(x[:, :-1])
    augmented, coef = path(x)
    # The new column is last. A negative unconstrained weight places the
    # constrained optimum at the boundary, where the nuisance fit is re-solved.
    supported = coef[-1] > 0
    return np.stack([null, np.where(supported, augmented, null)], axis=1).clip(
        0, 1
    ), supported


def crossfit(plain_rows, d3, y, groups, check):
    f = partition(groups)
    x = np.column_stack([plain_rows, d3])
    assert x.shape[0] == len(f) == len(y) and np.isfinite(x).all()
    assert np.isin(y, [0, 0.5, 1]).all()
    forecast = np.full((len(y), 2), np.nan)
    selected = np.empty((5, 2), int)
    interior = np.zeros(5, bool)
    for outer in range(5):
        check()
        train = f != outer
        loss = np.zeros((2, len(GRID)))
        for inner in range(5):
            if inner == outer:
                continue
            valid = f == inner
            p, _ = predict(x, y, train & ~valid, valid)
            loss += ((p - y[valid, None, None]) ** 2).sum(axis=0)
        # Break exact ties in favor of more shrinkage.
        choice = len(GRID) - 1 - np.argmin(loss[:, ::-1], axis=1)
        selected[outer] = choice
        p, positive = predict(x, y, train, ~train)
        interior[outer] = positive[choice[1]]
        forecast[~train] = p[:, np.arange(2), choice]
    assert np.isfinite(forecast).all()
    return {
        "fold": f,
        "penalty": selected,
        "positive": interior,
        "prediction": forecast,
    }


def summarize(arrays):
    y, g = arrays["target"], arrays["group"]
    p = arrays["prediction"]
    assert len(y) == len(g) and p.shape == (len(g), 2)
    assert np.array_equal(partition(g), arrays["fold"])
    assert arrays["penalty"].shape == (5, 2)
    assert np.isin(arrays["penalty"], np.arange(len(GRID))).all()
    assert arrays["positive"].dtype == bool and arrays["positive"].shape == (5,)
    assert np.all((p >= 0) & (p <= 1))
    loss = (p - y[:, None]) ** 2
    return {
        "pairs": len(g),
        "groups": len(set(g)),
        "mse": loss.mean(0).tolist(),
        "gain": ci(loss[:, 0] - loss[:, 1], g, PART)[0],
        "positiveFolds": int(arrays["positive"].sum()),
    }


def signature(rows):
    stamp = hashlib.sha256(
        (
            lane.pin(Path(features.__file__))
            + features.REG
            + features.Q21
            + features.APP
        ).encode()
    )
    texts = sorted(
        dict.fromkeys([*features.ANCHORS, *itertools.chain.from_iterable(rows)]),
        key=len,
    )
    for t in texts:
        stamp.update(hashlib.sha256(t.encode()).digest())
    index = {s: i for i, s in enumerate(texts)}
    return stamp.hexdigest(), index


def component(w, root, check, *, audit=False):
    check()
    cal = lane.read(root / "TP271-proof.json")
    assert cal["eligible"] and cal["pin"] == CAL
    src = w.parent / "readers/data/casino/data/casino.json"
    receipt = root / "results/TP267-bind.json"
    assert lane.pin(receipt) == BIND and lane.pin(src) == SOURCE
    binding = lane.read(receipt)["result"]
    assert binding["eligible"] and binding["casinoPin"] == SOURCE
    total, rows, y, g = inputs(src.read_text("utf8"))
    assert total == binding["opened"] == 396
    result = {
        "component": PART,
        "eligible": False,
        "primary": False,
        "source": SOURCE,
        "opened": total,
        "binding": BIND,
        "calibration": CAL,
    }
    if len(set(g)) < 11 or len(set(y)) < 2:
        return dict(result, held="Insufficient grouping or independent variation")
    folder = root / "glass" / PART
    if not audit:
        features.encode(w, root, "W", PART, rows, check)
    from r46_textproof import bank

    meta = lane.read(folder / "features.json")
    batches = bank(folder, meta)
    sig, idx = signature(rows)
    assert meta["signature"] == sig
    with np.load(folder / "inputs.npz", allow_pickle=False) as cached:
        index = cached["indices"]
        assert np.array_equal(index, [[idx[a], idx[b]] for a, b in rows])
        base = cached["base"].astype(float)
        a = base[[idx[t] for t in features.ANCHORS]]
        d = a[::2] - a[1::2]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        np.testing.assert_allclose(d, cached["directions"], atol=1e-10, rtol=0)
        d3 = base[index].mean(1) @ d[2]
    simple = np.array([plain(a) + plain(b) for a, b in rows])
    arrays = {"target": y, "group": g, "d3": d3, "plain": simple}
    f = folder / "opening.npz"
    if not audit and not f.exists():
        arrays.update(crossfit(simple, d3, y, g, check))
        features.batchwrite(f, **arrays)
    with np.load(f, allow_pickle=False) as z:
        assert set(z.files) == set(arrays) | {
            "fold",
            "penalty",
            "positive",
            "prediction",
        }
        for k, v in arrays.items():
            assert np.array_equal(z[k], v)
        arrays = dict(z)
    check()
    return dict(
        result,
        features=meta,
        batches=batches,
        forecast=lane.pin(f),
        excluded=total - len(rows),
        summary=summarize(arrays),
    )
