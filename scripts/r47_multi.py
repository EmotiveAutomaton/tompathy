"""W-only TP275 comparison. A person by menu split precedes every fitted transform."""

from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_bind import key
from r46_features import batchwrite
from r46_panels import multi
from r46_text import multi as texts
from r47_consistency import normalized, partition
from r47_lock import seed
from r47_rooms import cache
from scipy.sparse import csr_matrix
from scipy.special import expit

HISTORIES = (0, 8, 16)
ARMS = (
    "probabilistic-scalar-btl",
    "unimodal-eb-shrunk-scalar",
    "rater-conditioned-lowrank-scalar",
    "multi-need-consistency-cluster",
)
CAL = "462e24057baadde152035bcf8f89e215ed8fe37b650987fd74722bfb892296e1"
NAMES = ((5,), (1, 8, 15), (0, 3, 18), (2, 4, 7, 12, 14))


def orient(a, b):
    return 1 if a < b else -1 if a > b else 0


def load(root, check):
    old = root.parents[1] / "r46/dec26a"
    parent = lane.read(root / "results/TP275-bind.json")
    receipt = parent["result"]["panels"]
    assert parent["identity"] == "r47/dec28a" and parent["result"]["staticOnly"]
    rows, _, groups, _ = texts(check)
    glass, _, proof = cache(old, "multi", rows)
    assert (
        proof == receipt["features"] and len(set(groups)) == receipt["distinctGroups"]
    )
    check()
    people = {}
    keys = {}
    records = []
    used = 0
    for (pid, a, b, t), v in multi(check, with_row=True):
        if not (a and b and a.strip() and b.strip()):
            continue
        assert (t, a, b) == rows[used]
        ka, kb = key(a), key(b)
        direction = orient(ka, kb)
        prompt = key(t) if t else pid
        for field in (("id", pid), ("prompt", prompt), ("set", *sorted([ka, kb]))):
            assert keys.setdefault(field, groups[used]) == groups[used]
        if direction:
            for r, val in sorted(v.items()):
                records.append(
                    (
                        people.setdefault(r, len(people)),
                        used,
                        direction,
                        float(np.sign(val)) * direction,
                        prompt,
                        min(ka, kb),
                        max(ka, kb),
                    )
                )
        used += 1
    assert used == len(rows)
    assert len(records) <= receipt["ratings"] and len(people) <= receipt["people"]
    # Everything below uses machine-local integers. Strings never enter a receipt.
    order = list(people)
    ids = {k: j for j, k in enumerate(sorted({s for z in records for s in z[4:]}))}
    values = np.array(
        [[*z[:4], *(ids[k] for k in z[4:])] for z in records], dtype=np.int64
    )
    author, item, order_sign, y, *_ = values.T
    assignment = np.array([seed(f"TP275-panels:multi:judge:{p}") % 5 for p in order])
    menus = np.array([seed(f"TP275-panels:multi:menu:{g}") % 5 for g in groups])
    rank = np.array(
        [seed(f"TP275-panels:multi:history:{i}") for i in range(len(rows))],
        dtype=np.uint64,
    )
    x = (glass[item, 1] - glass[item, 2]) * order_sign[:, None]
    assert np.isfinite(x).all()
    return (
        x,
        y.astype(float),
        author,
        groups[item],
        assignment[author],
        menus[item],
        rank[item],
        values[:, [2, 4, 5, 6]],
    ), proof


def fit(x, y, offset, penalty, iterations=10):
    """Penalized binary logit. Ties contribute a half vote."""
    w = np.zeros(x.shape[1])
    for _ in range(iterations):
        p = expit(x @ w + offset)
        curvature = x.T @ ((p * (1 - p))[:, None] * x) + np.eye(len(w)) * penalty
        delta = np.linalg.solve(curvature, x.T @ (p - y) + penalty * w)
        w -= delta
        if np.max(abs(delta)) < 1e-7:
            break
    return w


def evidence(codes, votes):
    """Repeated presentations must have opposite display order. Never count copied rows."""
    edges = defaultdict(dict)
    for (side, context, a, b), sign in zip(codes, votes, strict=True):
        if sign:
            edges[context, a, b].setdefault(side, sign)
    repeats = [v[-1] == v[1] for v in edges.values() if -1 in v and 1 in v]
    menus = defaultdict(dict)
    for (context, a, b), directions in edges.items():
        if len(set(directions.values())) == 1:
            menus[context][a, b] = next(iter(directions.values()))
    cycles = []
    for pairs in menus.values():
        if len(pairs) < 3:
            continue
        for a, b, c in combinations(sorted({k for e in pairs for k in e}), 3):
            if (a, b) in pairs and (a, c) in pairs and (b, c) in pairs:
                cycles.append(not (pairs[a, b] == pairs[b, c] == -pairs[a, c]))
    return len(repeats), len(cycles), sum(repeats) + sum(cycles)


def profile(x, y, groups, codes):
    """Only disjoint menus can support out-of-sample consistency."""
    active = y != 0
    x, y, groups, codes = (z[active] for z in (x, y, groups, codes))
    beta = np.linalg.solve(x.T @ x + 6 * np.eye(5), x.T @ y)
    count, triangles, ok = evidence(codes, y)
    if count + triangles == 0 or not np.any(beta):
        return normalized(beta), False, count, triangles
    oof = np.zeros(len(y))
    for group in np.unique(groups):
        tr = groups != group
        coef = np.linalg.solve(x[tr].T @ x[tr] + 6 * np.eye(5), x[tr].T @ y[tr])
        oof[~tr] = x[~tr] @ coef
    consistent = (
        ok / (count + triangles) >= 0.6 and np.mean(0.5 + 0.5 * np.sign(oof) * y) > 0.55
    )
    return normalized(beta), bool(consistent), count, triangles


def design(x, train):
    def scale(v):
        return v / np.maximum(np.sqrt((v[train] ** 2).mean(axis=0)), 1e-7)

    x = scale(x)
    need = np.column_stack(
        [x[:, np.array(cols) + 10].mean(axis=1) for cols in NAMES] + [x[:, 29]]
    )
    return x, scale(need)


def individual(order, person, idx):
    keys = idx[np.lexsort((order[idx], person[idx]))]
    if not len(keys):
        return {}
    return {
        int(person[g[0]]): g
        for g in np.split(keys, np.flatnonzero(np.diff(person[keys])) + 1)
    }


def family(x, personal, y, tr, groups, code, people, ix, check):
    # Temperature is absorbed into the learned utility vector.
    theta = fit(x[tr], (y[tr] + 1) / 2, 0.0, 12)
    z = x @ theta
    profiles = []
    latent = []
    for i, ids in enumerate(ix.values()):
        if i % 50 == 0:
            check()
        a, good, _, _ = profile(personal[ids], y[ids], groups[ids], code[ids])
        if good:
            profiles.append(a)
        latent.append(fit(x[ids], (y[ids] + 1) / 2, z[ids], 12))
    modes = np.empty((0, 5))
    counts = np.array([], int)
    minimum = max(3, int(np.ceil(0.02 * people)))
    if len(profiles) >= minimum:
        modes, labels = partition(np.stack(profiles), minimum)
        counts = np.bincount(labels, minlength=len(modes))
    _, _, vt = np.linalg.svd(np.stack(latent), full_matrices=False)
    assert vt.shape[0] >= 4
    return z, x @ vt[:4].T, modes, counts


def evaluate(data, check):
    x, y, who, group, rf, mf, rank, code = data
    out = np.full((len(HISTORIES), len(y), 4), np.nan)
    evidence_count = np.zeros((len(HISTORIES), len(y), 4), int)
    assigned = np.zeros(len(y), int)
    mode_counts = []
    assert set(rf) == set(mf) == set(range(5))
    for f in range(5):
        for h in range(5):
            check()
            train = (rf != f) & (mf != h)
            test = (rf == f) & (mf == h)
            history = (rf == f) & (mf != h)
            assert not set(who[train]) & set(who[test])
            assert not set(group[train | history]) & set(group[test])
            assert test.any() and train.any()
            assigned[test] += 1
            X, q = design(x, train)
            table = individual(rank, who, np.where(train)[0])
            z, rank4, modes, counts = family(
                X, q, y, train, group, code, len(set(who)), table, check
            )
            mode_counts.append(counts.tolist())
            prior = individual(rank, who, np.where(history)[0])
            for person, ix in individual(rank, who, np.where(test)[0]).items():
                for j, m in enumerate(HISTORIES):
                    hist = prior.get(person, np.empty(0, int))[:m]
                    if len(hist) < m:
                        continue
                    scores = np.tile(z[ix, None], (1, 4))
                    if m:
                        # Gaussian prior centred on intercept 0, slope 1.
                        intercept = np.column_stack((np.ones(len(hist)), z[hist]))
                        pars = fit(intercept, (y[hist] + 1) / 2, z[hist], 4)
                        scores[:, 1] += pars[0] + pars[1] * z[ix]
                        b = fit(rank4[hist], (y[hist] + 1) / 2, z[hist], 4)
                        scores[:, 2] += rank4[ix] @ b
                        direction, reliable, repeated, triangles = profile(
                            q[hist], y[hist], group[hist], code[hist]
                        )
                        minority = False
                        if reliable and len(modes):
                            best = (modes @ direction).argmax()
                            d = normalized(direction + 4 * modes[best])
                            pred = q[hist] @ d
                            beta = max(
                                0.0,
                                float(fit(pred[:, None], (y[hist] + 1) / 2, 0.0, 1)[0]),
                            )
                            scores[:, 3] = beta * (q[ix] @ d)
                            minority = len(modes) > 1 and counts[best] < counts.max()
                        evidence_count[j, ix] = [
                            repeated,
                            triangles,
                            int(reliable),
                            int(minority),
                        ]
                    assert np.isfinite(scores).all()
                    out[j, ix] = np.clip(scores, -12, 12)
    assert np.all(assigned == 1)
    return out, evidence_count, mode_counts


def summarize(data, out, support, check):
    _, y, who, group, *_ = data
    results = []
    for j, m in enumerate(HISTORIES):
        ok = np.isfinite(out[j]).all(1)
        assert ok.any() and np.array_equal(
            np.isfinite(out[j]), np.broadcast_to(ok[:, None], out[j].shape)
        )
        assert not np.any(support[j, ~ok])
        logits = out[j, ok]
        loss = np.logaddexp(0.0, logits) - (y[ok, None] + 1) * logits / 2
        rater, r = np.unique(who[ok], return_inverse=True)
        items, g = np.unique(group[ok], return_inverse=True)
        assert len(rater) >= 11 and len(items) >= 11
        delta = loss[:, :3] - loss[:, [3]]
        draws = []
        rng = np.random.default_rng(seed(f"TP275-panels:multi:bootstrap:{m}"))
        n, k = len(rater), len(items)
        cells = [
            csr_matrix((v, (r, g)), shape=(n, k)) for v in [np.ones(len(r)), *delta.T]
        ]
        for _ in range(40):
            check()
            a = rng.multinomial(n, np.full(n, 1 / n), 50)
            b = rng.multinomial(k, np.full(k, 1 / k), 50)
            total = np.column_stack([np.sum((c @ b.T).T * a, axis=1) for c in cells])
            assert np.all(total[:, 0] > 0)
            draws.append(total[:, 1:] / total[:, [0]])
        minority = support[j, ok, 3].astype(bool)
        tail = None
        if minority.any():
            # Same people and test cases for the four forecasts.
            tail = {
                "people": len(set(rater[r[minority]])),
                "loss": loss[minority].mean(0).tolist(),
                "recall": (
                    0.5 + 0.5 * np.sign(logits[minority]) * y[ok][minority, None]
                )
                .mean(0)
                .tolist(),
            }
            nr = np.bincount(r[minority], minlength=n)
            recall = 0.5 + 0.5 * np.sign(logits[minority]) * y[ok][minority, None]
            size = int(np.ceil(0.1 * tail["people"]))

            def decile(values, sign, r=r, minority=minority, n=n, nr=nr, size=size):
                avg = np.column_stack(
                    [np.bincount(r[minority], weights=v, minlength=n) for v in values.T]
                )
                avg = avg[nr > 0] / nr[nr > 0, None]
                return (np.sort(sign * avg, axis=0)[:size].mean(0) * sign).tolist()

            tail["worstDecileLoss"] = decile(loss[minority], -1)
            tail["worstDecileRecall"] = decile(recall, 1)
            tail["tailSize"] = size
        results.append(
            {
                "history": m,
                "rows": int(ok.sum()),
                "people": n,
                "groups": k,
                "loss": loss.mean(0).tolist(),
                "gain": delta.mean(0).tolist(),
                "interval": np.quantile(
                    np.vstack(draws), [0.025, 0.975], axis=0
                ).tolist(),
                "repeatSupport": int((support[j, ok, 0] > 0).sum()),
                "cycleSupport": int((support[j, ok, 1] > 0).sum()),
                "reliable": int(support[j, ok, 2].sum()),
                "minority": tail,
            }
        )
    return results


def run(root, check):
    paper = Path("docs/exchange/r47/dec28a")
    gate = paper / "results/TP275-cal.json"
    assert lane.pin(gate) == CAL
    assert (
        lane.pin(paper / "PANEL_W.md")
        == "1cefb429daa2f4decdd8cb1eac1de3f4d8f3138cbe3e55f0aed3e36d0f0f7a23"
    )
    assert (
        lane.pin(root / "results/TP275-bind.json")
        == "5ec4c85bd264482013d12931800c445dd4ef1155bca0db8f16667b4e67f00f78"
    )
    assert (
        lane.read(gate)["sourceReceiptPin"]
        == lane.read(root / "dec28a-b03-bank-audit.json")["source"]
    )
    assert lane.read(root / "dec28a-b03-bank-audit.json")["passed"]
    data, bank = load(root, check)
    check()
    dest = root / "multi-forecast.npz"
    _, y, r, g, rf, mf, order, _ = data
    if not dest.exists():
        preds, support, counts = evaluate(data, check)
        batchwrite(
            dest,
            answer=y,
            person=r,
            group=g,
            rf=rf,
            mf=mf,
            rank=order,
            logits=preds,
            support=support,
            modeSizes=np.array([row + [0] * (8 - len(row)) for row in counts]),
            inputs=bank,
            protocol=lane.pin(paper / "PANEL_W.md"),
        )
    with np.load(dest, allow_pickle=False) as v:
        assert v["inputs"].item() == bank and v["protocol"].item() == lane.pin(
            paper / "PANEL_W.md"
        )
        assert all(
            np.array_equal(u, v[k])
            for u, k in zip(
                (y, r, g, rf, mf, order),
                ("answer", "person", "group", "rf", "mf", "rank"),
                strict=True,
            )
        )
        preds, support, counts = v["logits"], v["support"], v["modeSizes"]
    result = summarize(data, preds, support, check)
    return {
        "host": "W",
        "componentOnly": True,
        "source": "MultiPref",
        "arms": list(ARMS),
        "counts": [len(y), len(set(r)), len(set(g))],
        "rows": result,
        "base": bank,
        "modeCount": [int((v > 0).sum()) for v in counts],
        "protocol": lane.pin(paper / "PANEL_W.md"),
        "predictions": lane.pin(dest),
    }
