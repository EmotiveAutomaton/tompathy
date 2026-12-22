"""TP241. Dialogue-disjoint order reading, then score fixed proposals."""

import itertools

import numpy as np
import word_table_lane as lane
from r43_lock import seed
from scipy.special import softmax

ORDERS = list(itertools.permutations(range(3)))
WEIGHTS = 5 - np.argsort(ORDERS, axis=1)
SPLITS = np.asarray(list(itertools.product(range(4), repeat=3)))
CUTS = ("2", "4", "6", "pre-offer")


def draws(n, tag):
    return np.random.default_rng(seed(tag)).multinomial(n, np.full(n, 1 / n), 2000) / n


def stats(values, m):
    z = np.asarray(values, float)
    assert len(z) >= 11 and np.isfinite(z).all() and m.shape == (2000, len(z))
    return [float(z.mean()), *np.quantile(m @ z, [0.025, 0.975]).tolist()]


def predict(x, y):
    # Same holdouts for every cutoff, both players on one side of the split.
    fold = np.random.default_rng(seed("TP241-split")).permutation(len(y) // 2) % 5
    q = np.repeat(fold, 2)
    x = np.asarray(x, float)
    assert len(q) == len(y) and np.isfinite(x).all()
    out = np.zeros((len(y), 6))
    for f in range(5):
        train = q != f
        a = x - x[train].mean(axis=0)
        a /= max(1e-8, np.linalg.norm(a[train]) / np.sqrt(train.sum()))
        z = a[train]
        t = np.eye(6)[y[train]]
        mu = t.mean(axis=0)
        coef = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (t - mu))
        out[~train] = mu + a[~train] @ coef
    # Smoothing fixed before comparing any proposals. These are model weights.
    return softmax(6 * out, axis=1)


def orders(data):
    return np.array([ORDERS.index(tuple(perm)) for r in data for perm in r["order"]])


def calibration(root, name, bind, data, check):
    y = orders(data)
    top = np.array(ORDERS)[y, 0]
    n = 100 if name.endswith("-deep") else 20
    result = []
    for level in (0, 0.1, 0.2, 0.4):
        scores = []
        for j in range(n):
            check()
            tag = f"{name}/{level}/{j}"
            g = np.random.default_rng(seed(tag))
            x = g.normal(0, 0.25, (len(y), bind["width"]))
            x[np.arange(len(y)), top] += level
            hits = (predict(x, y).argmax(1) == y).reshape(-1, 2).mean(1)
            scores.append(stats(hits, draws(len(data), tag + "/pairs")))
        result.append(
            [level, n, sum(s[1] > 1 / 6 for s in scores), np.mean(scores, 0).tolist()]
        )
    counts = [row[2] for row in result]
    ok = counts[0] <= n // 10 and counts == sorted(counts) and counts[-1] > counts[1]
    return {
        "table": result,
        "passed": ok,
        "sMin": next((h for h, _, s, _ in result if h and s >= 0.8 * n), None),
        "noiseSD": 0.25,
        "dimensions": bind["width"],
        "split": seed("TP241-split"),
        "source": bind["source"],
    }


def run(w, root, name, check, loader):
    base = root / "results"
    bind = lane.read(base / "TP241-bind.json")["result"]
    assert name in (
        "TP241-cal",
        "TP241-cal-deep",
        "TP241-read",
        "TP241-mediator",
        "TP241-tally",
    )
    if name.startswith("TP241-cal"):
        again, data = loader(w, check)
        assert bind == again
        return calibration(root, name, bind, data, check)
    if not lane.read(base / "TP241-cal.json")["result"]["passed"]:
        return {"closed": "calibration"}
    if name == "TP241-read":
        again, data = loader(w, check)
        assert bind == again
        return forecasts(root, data, check)
    if name == "TP241-mediator":
        return mediator(root, check)
    return tally(base)


def _lex(patterns, text, actual):
    counts = np.array([len(p.findall(text)) for p in patterns])
    possible = np.array(ORDERS)
    scores = counts[possible[:, 0]] - counts[possible[:, 2]]
    tied = scores == scores.max()
    return float(tied[actual]) / tied.sum()


def forecasts(root, data, check):
    import re
    from collections import Counter

    patterns = [
        re.compile(pattern, re.IGNORECASE)
        for pattern in (r"\bfoods?\b", r"\bwaters?\b", r"\b(?:fire\s*)?wood\b")
    ]
    y = orders(data)
    by = draws(len(data), "TP241-hits")
    tags = []
    for row in data:
        counts = Counter(t for _, t in row["turns"])
        a = Counter(t for t, _ in row["annotations"])
        tags.append(
            {
                t
                for t, label in row["annotations"]
                if counts[t] == a[t] == 1 and "self-need" in label.split(",")
            }
        )
    table = {}
    probs = []
    for cut in CUTS:
        check()
        xs = []
        mention = []
        needs = []
        for k, r in enumerate(data):
            stop = r["first"] if cut == "pre-offer" else int(cut)
            for i in range(2):
                ids = [t for t, (j, _) in enumerate(r["turns"][:stop]) if j == i]
                texts = [r["turns"][j][1] for j in ids]
                xs.append(r["x"][ids].mean(0) if ids else np.zeros(r["x"].shape[1]))
                mention.append(_lex(patterns, " ".join(texts), y[2 * k + i]))
                needs.append(sum(t in tags[k] for t in texts))
        p = predict(xs, y)
        assert np.isfinite(p).all() and np.allclose(p.sum(1), 1)
        probs.append(p.reshape(len(data), 2, 6))
        hit = (p.argmax(1) == y).astype(float)
        top = (np.array(ORDERS)[p.argmax(1), 0] == np.array(ORDERS)[y, 0]).astype(float)
        table[cut] = {
            key: stats(np.reshape(z, (-1, 2)).mean(1), by)
            for key, z in [
                ("order", hit),
                ("top", top),
                ("mentions", mention),
                ("versusNames", hit - mention),
                ("versusChance", hit - 1 / 6),
                ("needs", needs),
            ]
        }
    dest = root / "TP241-forecasts.npz"
    with dest.open("xb") as f:
        np.savez(
            f,
            p=probs,
            y=y.reshape(-1, 2),
            actual=np.array([r["points"] if r["points"] else [-1, -1] for r in data]),
        )
    return {
        "n": len(data),
        "table": table,
        "pin": lane.pin(dest),
        "split": seed("TP241-split"),
    }


def propose(p):
    vals = (p @ WEIGHTS).astype(float)
    objective = (vals[:, 0] @ SPLITS.T) * (vals[:, 1] @ (3 - SPLITS).T)
    # Lexicographic, up to numerical noise
    return SPLITS[(objective >= objective.max(1, keepdims=True) - 1e-10).argmax(1)]


def mediator(root, check):
    pin = lane.read(root / "results/TP241-read.json")["result"]["pin"]
    f = root / "TP241-forecasts.npz"
    assert lane.pin(f) == pin
    with np.load(f, allow_pickle=False) as z:
        p, y, a = z["p"], z["y"], z["actual"]
    assert p.shape == (4, 396, 2, 6) and a.shape == (396, 2)
    mask = (a >= 0).all(axis=1)
    assert mask.sum() == 389
    allm = draws(len(a), "TP241-proposal")
    agreed = draws(mask.sum(), "TP241-agreed")
    values = WEIGHTS[y]
    actual = a[mask].sum(1)
    low = a[mask].min(1)
    table = {}
    for cut, belief in zip(CUTS, p, strict=True):
        check()
        split = propose(belief)
        pts = (np.stack((split, 3 - split), axis=1) * values).sum(2)
        joint = pts.sum(1)
        smaller = pts.min(1)
        table[cut] = {
            "sumAll": stats(joint, allm),
            "lowAll": stats(smaller, allm),
            "vs36All": stats(joint - 36, allm),
            "sum": stats(joint[mask], agreed),
            "low": stats(smaller[mask], agreed),
            "vs36": stats(joint[mask] - 36, agreed),
            "vsOwn": stats(joint[mask] - actual, agreed),
            "vsOwnLow": stats(smaller[mask] - low, agreed),
        }
    return {
        "proposals": len(a),
        "agreements": len(low),
        "own": stats(actual, agreed),
        "ownLow": stats(low, agreed),
        "table": table,
        "pin": pin,
    }


def tally(base):
    read = lane.read(base / "TP241-read.json")["result"]
    med = lane.read(base / "TP241-mediator.json")["result"]
    assert med["pin"] == read["pin"]
    # Released aggregates only, no access to the unannotated rows.
    source = (
        base.parents[3].parent
        / "SoundingLine/sounding-line/docs/exchange/r48/W15-PARETO-mediator.md"
    )
    text = source.read_text("utf8")
    import re

    other = {}
    for label in ("proposed sum", "own sum", "proposed worse off", "own worse off"):
        match = re.search(
            r"\| pre-offer " + label + r" \| ([\d.]+) \[([\d.]+), ([\d.]+)\] \| 1005 ",
            text,
        )
        assert match
        other[label] = list(map(float, match.groups()))
    return {
        "own": med["own"],
        "ownLow": med["ownLow"],
        "table": {c: {**read["table"][c], **med["table"][c]} for c in CUTS},
        "published": other,
        "publishedPin": lane.pin(source),
    }
