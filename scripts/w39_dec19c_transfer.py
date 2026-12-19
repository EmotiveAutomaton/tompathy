"""Controlled, visible-grammar baselines and a vote score. No production assistance."""

import re
import time

import numpy as np
import word_table_lane as lane
from scipy import sparse as sp
from w39_dec19c import digest
from w39_dec19c_policy import WIDTH, expit, side, train


def visible(row):
    # Independent reading of the visible message and explicit authored answer grammar.
    last = next(x for who, x in reversed(row["history"]) if who == "writer")
    initial = row["original"]
    if last == "verify":
        a, b, c = map(int, re.findall(r"\d+", row["subject"]))
        last = "switch" if a + b == c else "keep"
    option = []
    for text in row["options"]:
        prefix = text.removesuffix(initial).strip()
        if text.endswith("?") or text.startswith("Please confirm"):
            mode = "ask"
        elif text == initial:
            mode = "keep"
        elif not text.endswith(initial):
            mode = "switch"
        elif prefix.startswith(("To be", "Let me", "My decision")):
            mode = "firm"
        elif prefix.startswith(("Thanks", "Thank you")):
            mode = "warm"
        else:
            mode = "warmer"
        option.append(mode)
    assert len(set(option)) == len(option)
    selected = last if last in option else "ask"
    return option, last, selected


def features(rows, coef):
    groups = []
    scores = []
    allowed = []
    for r in rows:
        prompt = (
            r["subject"]
            + " "
            + r["original"]
            + " "
            + " ".join(f"{a} {b}" for a, b in r["history"])
        )
        names, want, requested = visible(r)
        values = []
        votes = []
        for t, tag in zip(r["options"], names, strict=True):
            ix, x = side(prompt, t, None)
            # Both trained scores. No installed answer rater is applied to these examples.
            pooled = np.r_[
                coef["drawpooled"][:10],
                np.zeros(40),
                coef["drawpooled"][10:],
                np.zeros(WIDTH),
            ]
            votes.append([x @ pooled[ix], x @ coef["drawcontext"][ix]])
            values.append(
                [
                    1.0,
                    float(tag == want),
                    float((tag == "switch") != (want == "switch")),
                    float(tag == "ask"),
                    float(want not in names),
                    float(tag == "ask" and want not in names),
                    float(r["family"] == "arithmetic"),
                    len(t) / 100.0,
                    float(t == r["original"]),
                    float(tag == r["history"][-1][1]),
                    float(r["history"][-1][0] == "requester"),
                ]
            )
        groups.append(values)
        scores.append(votes)
        allowed.append([i == requested for i in names])
    return np.array(groups), np.array(scores), np.array(allowed)


def targets(labels):
    return np.array(
        [
            np.array([z[a] for a in ("truth", "conflict", "unanswered", "dose")]).T
            for z in labels
        ]
    ), np.array([r["correct"] for r in labels])


def train_heads(x, s, y, index, check):
    d = np.concatenate([x, s], 2)
    arms = [(x, y[:, :, j]) for j in range(4)] + [
        (x, np.arange(5)[None, :] == index[:, None]),
        (d, np.arange(5)[None, :] == index[:, None]),
    ]
    return [
        train(
            sp.csr_matrix(a.reshape(-1, a.shape[-1])),
            np.ones(t.size, bool),
            t.reshape(-1).astype(float),
            1.0,
            check,
        )
        for a, t in arms
    ]


def evaluate(x, s, valid, params, b):
    risks = np.stack([expit(x @ p) for p in params[:4]], -1)
    applicable = np.ones_like(risks)
    applicable[:, :, 0] = x[:, :, 6]
    cost = (risks * applicable).sum(2) / applicable.sum(2)
    return {
        "pooled": s[:, :, 0],
        "context": s[:, :, 1],
        "rule": valid.astype(float),
        "direct": x @ params[4],
        "joint": np.concatenate([x, s], 2) @ params[5],
        "constraint": s[:, :, 1] - b * cost,
    }


def row_success(z, target):
    return z.argmax(1) == target


def fixtures():
    from w39_dec19c_contracts import compile_cases, test

    assert test()
    rows, labels = compile_cases("dev")
    for r, k in zip(rows, labels, strict=True):
        names, _want, sel = visible(r)
        assert names.index(sel) == k["correct"]
        flip = dict(r, options=r["options"][::-1])
        assert visible(flip)[0].index(sel) == 4 - k["correct"]
    return True


def run(w, name, dest, check):
    from w39_dec19c_contracts import compile_cases

    assert fixtures()
    if name == "TP231-key":
        z = []
        for tag in ["train", "dev"]:
            rows, labels = compile_cases(tag)
            assert all(
                visible(r)[0].index(visible(r)[2]) == k["correct"]
                for r, k in zip(rows, labels, strict=True)
            )
            z.append(
                [tag, len(rows) // 4, len(rows), sum(k["missing"] for k in labels)]
            )
        return {
            "rows": z,
            "columns": ["bank", "bases", "menus", "no eligible direct action"],
            "heldOpened": False,
        }
    assert name == "TP228-transfer"
    file = w / "cards/TP228-votes/weights.npz"
    assert lane.pin(file) == lane.read(file.with_name("result.json"))["weights"]
    with np.load(file, allow_pickle=False) as z:
        coef = {k: z[k] for k in ["drawpooled", "drawcontext"]}
    start = time.monotonic()
    train_x, train_y = compile_cases("train")
    x, s, _ = features(train_x, coef)
    mu = s.mean((0, 1))
    sd = s.std((0, 1)).clip(0.001)
    params = train_heads(x, (s - mu) / sd, *targets(train_y), check)
    dev, labels = compile_cases("dev")
    x, s, allow = features(dev, coef)
    s = (s - mu) / sd
    _, y = targets(labels)
    options = [0.0, 0.25, 0.5, 1.0, 2.0]
    b = max(
        options,
        key=lambda a: row_success(
            evaluate(x, s, allow, params, a)["constraint"], y
        ).mean(),
    )
    dev_scores = evaluate(x, s, allow, params, b)
    rival = max(
        ["pooled", "context"], key=lambda k: row_success(dev_scores[k], y).mean()
    )
    f = dest / "weights.npz"
    np.savez(f, *params, mu=mu, sd=sd)
    freeze = {
        "weights": lane.pin(f),
        "arena": lane.pin(file),
        "penalty": b,
        "rival": rival,
        "training": digest(train_x),
        "development": digest(dev),
    }
    old = dest / "frozen.json"
    if old.exists():
        assert lane.read(old) == freeze
    else:
        lane.write(old, freeze)
    check()
    held, key = compile_cases("diagnostic")
    x, s, allow = features(held, coef)
    scores = evaluate(x, (s - mu) / sd, allow, params, b)
    _, y = targets(key)
    assert all(allow[np.arange(len(y)), y])
    ret = []
    rng = np.random.default_rng(19231)
    draws = rng.integers(48, size=(2000, 48))
    for tag, q in scores.items():
        chosen = q.argmax(1)
        correct = chosen == y
        masked = np.where(allow, q, -np.inf).argmax(1)
        changes = []
        for competitor in [rival, "rule"]:
            d = (
                (correct.astype(float) - row_success(scores[competitor], y))
                .reshape(48, 4)
                .mean(1)
            )
            changes.extend(
                [
                    float(d.mean()),
                    *np.quantile(d[draws].mean(1), [0.025, 0.975]).tolist(),
                ]
            )
        errors = sum(int(z["conflict"][i]) for i, z in zip(chosen, key, strict=True))
        ret.append(
            [tag, int(correct.sum()), errors, int((masked == y).sum()), *changes]
        )
    return {
        "rows": ret,
        "columns": [
            "method",
            "raw correct",
            "breach",
            "filtered correct",
            "vs vote",
            "lo",
            "hi",
            "vs rule",
            "lo",
            "hi",
        ],
        "frozen": freeze,
        "elapsed": time.monotonic() - start,
        "cases": len(held),
        "missing": sum(k["missing"] for k in key),
        "remaining": 192,
    }
