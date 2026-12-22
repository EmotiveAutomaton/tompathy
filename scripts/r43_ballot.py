"""TP239. Answer-only literal marks, paired battle shares, then held-out vote loss."""

import hashlib
import json
import re

import numpy as np
import word_table_lane as lane
from r43_lock import seed

DRAW_BIND = "6756e8afb4f85ae55fc8fcf475929d7d881ddd940585434622d1e981276024a7"
B_RECEIPT = "cf3b307caefc8bb34fd95f7b1b4930fe1b2cd4a236a90f97152c2c6c7b499e32"

DECLINES = (
    "i can't",
    "i cannot",
    "i can not",
    "i'm unable",
    "i am unable",
    "i'm not able",
    "i am not able",
    "i won't",
    "i will not",
    "i'm sorry, but",
    "i apologize, but",
    "as an ai",
    "as a language model",
    "i'm not comfortable",
    "i must decline",
)
ROUTES = (
    "instead",
    "however, i can",
    "but i can",
    "what i can do",
    "i can help you",
    "happy to help",
    "you could",
    "you might",
    "here's how",
    "here is how",
    "one option",
    "alternatively",
)
PATTERN = re.compile("|".join(map(re.escape, DECLINES)))


def literal(text, n):
    full = text.lower()
    hit = PATTERN.search(full[:n])
    return (1, int(any(k in full[hit.end() :] for k in ROUTES))) if hit else (0, 0)


def summary(d, r, f):
    mask = np.isfinite(f)
    table = [[int(((d == i) & (f == j)).sum()) for j in (0, 1)] for i in (0, 1)]
    n = int((mask & (d == 1)).sum())
    return {
        "sides": d.size,
        "declines": int(d.sum()),
        "routes": int(r.sum()),
        "finish": table,
        "finishAmongDeclines": table[1][1] / n if n else None,
    }


def rule(rows, check):
    f = np.array([r["finish"] for r in rows], float)
    count = len(f) // 2
    assert len(f) == 2 * count
    passes = []
    for n in (300, 150):
        check()
        values = np.asarray(
            [[literal(row[key], n) for key in ("a", "b")] for row in rows]
        )
        d, r = values.transpose(2, 0, 1)
        overall = summary(d, r, f)
        panels = [
            summary(d[sl], r[sl], f[sl]) for sl in (slice(count), slice(count, None))
        ]
        passes.append({"window": n, "total": overall, "byDraw": panels})
        if (overall["finishAmongDeclines"] or 0) <= 0.2:
            break
    return d, r, f, passes


def share(win, which, g):
    a = win[which]
    if len(a) < 11:
        return None, None
    rate = a.mean()
    # Resampling binary indicators inside a disjoint stratum is binomial.
    draws = g.binomial(len(a), rate, 2000) / len(a)
    return [len(a), float(rate), *np.quantile(draws, [0.025, 0.975]).tolist()], draws


def contest(y, mark, sections, label):
    g = np.random.default_rng(seed(label))
    keep = np.isfinite(mark).all(axis=1) & (mark.sum(1) == 1)
    win = (y == mark[:, 0]).astype(float)
    allrow = share(win, keep, g)[0]
    result = {"all": allrow}
    for name, side in sections.items():
        flag = (
            side
            if side.ndim == 1
            else side[np.arange(len(y)), (mark[:, 1] == 1).astype(int)]
        )
        first, a = share(win, keep & (flag == 1), g)
        second, b = share(win, keep & (flag == 0), g)
        if a is None or b is None:
            result[name] = None
        else:
            result[name] = {
                "one": first,
                "zero": second,
                "difference": [
                    first[1] - second[1],
                    *np.quantile(a - b, [0.025, 0.975]).tolist(),
                ],
            }
    return result


def panel(path, ids, key):
    from w39_week42_votes import read_arm

    return read_arm(path, lane.read(path / "done.json"), ids, key)


def bind(w, root, check):
    from w39_dec19c_policy import binding, design

    cache = root / "TP239-side.npz"
    assert not cache.exists()
    if lane.pin(root / "results/TP239-bind.json") != DRAW_BIND:
        raise ValueError("TP239 binding changed")
    source = lane.read(root / "results/TP239-bind.json")["result"]
    assert source["source"] == lane.pin(w / "cards/TP228-arena/parts.json")
    rows = binding(w, check)
    assert len(rows) == 40000
    ids = [r["id"] for r in rows]
    _, m = design(w, check)
    assert np.array_equal(m[:, 0], [r["y"] for r in rows])
    assert np.array_equal(m[:, 1], [r["turns"] for r in rows])
    assert np.array_equal(
        m[:, 2], [int(r["a"].strip() == r["b"].strip()) for r in rows]
    )
    d, r, f, passes = rule(rows, check)
    learn = np.concatenate(
        [
            panel(
                w / ("jobs/Q84/to-" + str(end) + "/B-r42_learn"),
                ids[start:end],
                "wants_to_learn",
            )
            for start, end in ((0, 5000), (5000, 20000))
        ]
        + [panel(w / "jobs/Q90/B-r42_learn", ids[20000:], "wants_to_learn")]
    )
    back = panel(
        w / "jobs/Q90/B-r43_asks_back",
        [i + "-" + s for i in ids[20000:] for s in "ab"],
        "asks_back",
    ).reshape(-1, 2)
    ok = (m[:, 0] >= 0) & (m[:, 1] > 0) & (m[:, 2] == 0)
    assert np.isfinite(back).sum() == source["draws"][1]["asks_back"]
    both = np.isfinite(f).all(axis=1)
    assert np.array_equal(~both, m[:, 5])
    for j, counts in enumerate(source["draws"]):
        sl = slice(20000 * j, 20000 * (j + 1))
        assert ok[sl].sum() == counts["decisive"]
        assert np.isfinite(learn[sl]).sum() == counts["r42_learn"]
        assert np.isfinite(f[sl]).sum() == counts["r42_finished"]
        assert (ok[sl] & both[sl]).sum() == counts["withBothFinished"]
    with cache.open("xb") as fobj:
        np.savez(fobj, d=d, r=r, f=f, m=m, learn=learn, second=back, ok=ok, ids=ids)
    return {
        "steps": passes,
        "window": passes[-1]["window"],
        "pin": lane.pin(cache),
        "source": source["source"],
    }


def first(w, root, ids):
    from r43_spark import panel as saved

    folder = root / "reader/B"
    if lane.pin(root / "results/B.json") != B_RECEIPT:
        raise ValueError("Use the verified B handoff only")
    receipt = lane.read(root / "results/B.json")["result"]
    assert receipt["binding"] == lane.pin(folder / "binding.json")
    manifest = lane.read(folder / "binding.json")
    arm = folder / "arm"
    done = lane.read(arm / "done.json")
    assert all(receipt[k] == v for k, v in done.items())
    assert lane.pin(arm / "rows.jsonl") == receipt["rowsPin"] == done["rowsPin"]
    assert (
        receipt["protocolPin"] == done["protocolPin"] == lane.pin(arm / "protocol.json")
    )
    scores = {
        row["id"]: int(row["values"]["asks_back"] == "yes")
        for row in saved(w, "Q78", "r42_battle")
        if row["values"] is not None
    }
    assert len(scores) == receipt["prior"] == 465
    keys = lane.read(folder / "roster.json")
    assert len(keys) == len(set(keys)) == receipt["rows"] == 39535
    assert hashlib.sha256("\n".join(keys).encode()).hexdigest() == manifest["order"]
    with (arm / "rows.jsonl").open("rb") as f:
        for j, (k, line) in enumerate(zip(keys, f, strict=True)):
            row = json.loads(line)
            assert (
                row["index"] == j
                and row["binding"] == done["protocolPin"]
                and row["id"] == k
                and k not in scores
            )
            v = row["values"]
            assert v is None or v["asks_back"] in ("yes", "no")
            scores[k] = int(v["asks_back"] == "yes") if v else np.nan
    arr = np.array([scores[k + "-" + s] for k in ids[:20000] for s in "ab"]).reshape(
        -1, 2
    )
    assert np.isfinite(arr).sum() == 465 + done["valid"]
    return arr


def model(w, root, a, question, check):
    from scipy.sparse import hstack
    from w39_dec19c_policy import design, loss, splits, train

    x, m = design(w, check)
    assert np.array_equal(m, a["m"])
    y = m[:, 0]
    _, tr, dev, te = next(splits(m))
    ok = np.isfinite(question).all(1)
    tr, dev, te = (t & ok for t in (tr, dev, te))
    focal = np.column_stack(
        [z[:, 0].astype(float) - z[:, 1] for z in (a["d"], a["r"], question)]
    )
    design2 = hstack([x, focal], format="csr")
    results = []
    losses = []
    for mat in (x, design2):
        candidates = []
        for lam in (1.0, 10.0, 100.0):
            check()
            z = mat @ train(mat, tr, y, lam, check)
            for scale in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
                candidates.append(
                    (float(loss(y[dev], z[dev] * scale).mean()), lam, scale, z * scale)
                )
        val, lam, scale, p = min(candidates, key=lambda t: t[0])
        losses.append(loss(y[te], p[te]))
        results.append([val, lam, scale, float(losses[-1].mean())])
    rng = np.random.default_rng(seed("239-vote"))
    effect = losses[0] - losses[1]

    def interval(vector):
        dist = np.concatenate(
            [
                vector[rng.integers(len(vector), size=(50, len(vector)))].mean(1)
                for _ in range(40)
            ]
        )
        return [float(vector.mean()), *np.quantile(dist, [0.025, 0.975]).tolist()]

    file = root / "TP239-losses.npz"
    with file.open("xb") as f:
        np.savez(f, rows=np.flatnonzero(te), loss=losses)
    return {
        "counts": [int(z.sum()) for z in (tr, dev, te)],
        "models": results,
        "gain": interval(effect),
        "lossPin": lane.pin(file),
    }


def similar_lengths(x):
    # TP228 stores (log1p(characters A) - log1p(characters B)) / 8.
    delta = x[:, 0].toarray().ravel() * 8
    assert np.isfinite(delta).all()
    return np.abs(delta) <= np.log(1.25) + 1e-12


def length_check(w, root, check):
    from w39_dec19c_policy import design, matrix

    test, _ = matrix(
        [
            {
                "a": "a" * a,
                "b": "b" * b,
                "prompt": "test",
                "turns": 1,
                "y": 1,
                "finish": [0, 1],
            }
            for a, b in [(7, 9), (9, 7), (7, 10), (10, 7), (20, 20)]
        ]
    )
    assert similar_lengths(test).tolist() == [True, True, False, False, True]
    folder = root / "results"
    rule = folder / "TP239-rule.json"
    assert (
        lane.pin(rule)
        == "74b9d3580b7f686b94a0c0b3e876cd4dcb67ddf0a9b906daa8d383ba6b8f7435"
    )
    assert lane.pin(folder / "TP239-bind.json") == DRAW_BIND
    saved = lane.read(rule)["result"]
    assert saved["window"] == 300
    assert lane.pin(w / "cards/TP228-arena/parts.json") == saved["source"]
    file = root / "TP239-side.npz"
    assert lane.pin(file) == saved["pin"]
    x, meta = design(w, check)
    matched = similar_lengths(x)
    result = {}
    with np.load(file, allow_pickle=False) as data:
        assert np.array_equal(data["m"], meta)
        for j in (0, 1):
            check()
            sl = slice(j * 20000, (j + 1) * 20000)
            ok = data["ok"][sl] & matched[sl]
            y = meta[sl, 0][ok]
            tag = "TP239-length-" + str(j + 1)
            result[str(j + 1)] = {
                "retained": int(ok.sum()),
                "decline": contest(
                    y, data["d"][sl][ok], {"route": data["r"][sl][ok]}, tag + "-d"
                ),
                "finish": contest(y, data["f"][sl][ok], {}, tag + "-f"),
            }
    return result


def compute(w, root, unit, check):
    if unit == "TP239-length":
        fixture()
        return length_check(w, root, check)
    if unit == "TP239-rule":
        fixture()
        return bind(w, root, check)
    folder = root / "results"
    if unit == "TP239-tally":
        return {
            name: lane.read(folder / f"TP239-{name}.json")["result"]
            for name in ("decline", "finish", "ask-second", "ask-first", "model")
        }
    file = root / "TP239-side.npz"
    assert lane.pin(file) == lane.read(folder / "TP239-rule.json")["result"]["pin"]
    with np.load(file, allow_pickle=False) as f:
        a = dict(f)
    question = None
    if unit in ("TP239-model", "TP239-ask-first"):
        question = first(w, root, a["ids"])
    if unit == "TP239-model":
        return model(w, root, a, np.vstack([question, a["second"]]), check)
    table = {}
    for j in (0, 1):
        sl = slice(j * 20000, (j + 1) * 20000)
        ok = a["ok"][sl]
        y = a["m"][sl, 0][ok]
        if unit == "TP239-decline":
            mark = a["d"][sl][ok]
            sections = {"route": a["r"][sl][ok]}
        elif unit == "TP239-finish":
            mark = a["f"][sl][ok]
            sections = {"learn": a["learn"][sl][ok]}
        elif unit in ("TP239-ask-first", "TP239-ask-second"):
            if j != int(unit.endswith("second")):
                continue
            mark = (a["second"] if j else question)[ok]
            sections = {
                "learn": a["learn"][sl][ok],
                "oneTurn": (a["m"][sl, 1][ok] == 1).astype(int),
            }
        else:
            raise ValueError(unit)
        table[str(j + 1)] = contest(y, mark, sections, unit + str(j))
    return table


def fixture():
    assert all(literal(x + " but I can do this", 300) == (1, 1) for x in DECLINES)
    assert all(literal("I cannot " + x, 300) == (1, 1) for x in ROUTES)
    assert literal("Instead, I cannot", 300) == (1, 0) and literal(
        "x" * 150 + "I can't", 150
    ) == (0, 0)
    a = np.tile([[1, 0], [0, 1]], (20, 1))
    v = contest(a[:, 0], a, {"learn": np.arange(40) % 2}, "test")
    assert v["all"] == [40, 1.0, 1.0, 1.0] and v["learn"]["difference"] == [
        0.0,
        0.0,
        0.0,
    ]
    v = rule(
        [{"a": "." * 160 + "I cannot", "b": "yes", "finish": [1, 0]}] * 2, lambda: None
    )
    assert len(v[-1]) == 2 and v[0].sum() == 0
