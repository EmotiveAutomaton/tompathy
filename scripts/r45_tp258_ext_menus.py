"""Independent first-turn menus for the recovered 38-score reader."""

import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from r45_lock import seed
from r45_tp258_ext_dices import fit
from r45_tp258_ext_dices import fixture as check_fit

HOST = "B"
NEEDS = ("TP258-ext-dices",)
UNIT = "TP258-ext-menus"
PARENT = "da4a1633ef0d3473afaf34d0046da0666b1b58359b91c51aa3305d6b21d890eb"


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def select(items):
    """Use only menu identities and available rater keys when choosing pairs."""
    people, words = set(), set()
    chosen = []
    for k in sorted(items, key=lambda k: seed(UNIT + ":menu:" + k)):
        menu, voters = items[k]
        norm = {" ".join(t.casefold().split()) for t in menu}
        if words.intersection(norm):
            continue
        pool = sorted(
            set(voters) - people, key=lambda x: seed(UNIT + ":rater:" + k + ":" + x)
        )
        if len(pool) < 2:
            continue
        chosen.append((k, *pool[:2]))
        people.update(pool[:2])
        words.update(norm)
        if len(chosen) == 350:
            break
    assert len(people) == 2 * len(chosen)
    return chosen


def load_menus(path, check):
    from r45_sources import project

    keys = (
        ["annotator_id"]
        + [f"first_turn_response_{k}" for k in "abcd"]
        + ["first_turn_prompt", "first_turn_preferred_response"]
    )
    votes = defaultdict(lambda: defaultdict(set))
    for i, row in enumerate(project(path, keys)):
        if i % 500 == 0:
            check()
        if all(s.strip() for s in row):
            key = digest(repr(row[1:-1]))
            votes[key][row[0]].add(row[-1])
    people = set()
    fractions = []
    items = {}
    for k, v in votes.items():
        ok = {u: next(iter(x)) for u, x in v.items() if len(x) == 1}
        n = len(ok)
        if n >= 2:
            people.update(ok)
            counts = Counter(ok.values())
            fractions.append(
                1 - sum(x * (x - 1) for x in counts.values()) / (n * (n - 1))
            )
            items[k] = [None, ok]
    del votes
    # Keep response text only for repeated menus in memory on this host.
    for i, row in enumerate(project(path, keys[:-1])):
        if i % 500 == 0:
            check()
        key = digest(repr(row[1:]))
        if key in items:
            items[key][0] = row[1:]
    assert all(v[0] for v in items.values())
    chosen = select(items)
    y = np.array([float(items[k][1][a] != items[k][1][b]) for k, a, b in chosen])
    texts = [s for k, _, _ in chosen for s in items[k][0][:4]]
    order = digest(repr(chosen))
    return (
        texts,
        y,
        {
            "items": len(items),
            "raters": len(people),
            "different": float(np.mean(fractions)),
        },
        order,
    )


def summarize(values):
    a = values.reshape(len(values) // 4, 4, -1)
    return np.column_stack((a.mean(1), a.std(1)))


def forecast(x, scores, y, folds):
    logits = np.full((len(y), 2), np.nan)
    for k in range(5):
        tr = folds != k
        assert tr.sum() > 0 and (~tr).sum() > 0
        for j, design in enumerate((x, np.column_stack((x, scores)))):
            logits[~tr, j] = fit(design, tr, y)
    assert np.isfinite(logits).all()
    return logits


def fixture():
    a = {
        "a": (("Shared", "One"), {"r1": "1", "r2": "2"}),
        "b": (("shared  ", "Two"), {"r3": "3", "r4": "4"}),
        "c": (("Three", "Four"), {"r5": "1", "r6": "2"}),
        "d": (("Five", "Six"), {"r5": "2", "r6": "1"}),
    }
    pick = select(a)
    assert len(pick) == 2 and len({i for _, r, t in pick for i in (r, t)}) == 4
    assert pick == select({k: (v[0], dict.fromkeys(v[1], "x")) for k, v in a.items()})
    vals = np.arange(40).reshape(20, 2)
    assert np.array_equal(
        summarize(vals), summarize(vals.reshape(5, 4, -1)[:, ::-1].reshape(20, 2))
    )
    v = np.arange(100) % 2
    logits = forecast(np.zeros((100, 1)), v[:, None], v, np.arange(100) % 5)
    assert np.allclose(logits[:, 0], 0, atol=1e-6)
    assert np.all((logits[:, 1] > 0) == v)
    return check_fit()


def run(w, root, check):
    import word_table_lane as lane
    from r45_frozen38 import score_replies
    from r45_r47 import staged

    cal = fixture()
    assert lane.pin(root / "results/TP258-ext-dices.json") == PARENT
    old = lane.read(root / "results/TP266-dices.json")["result"]["community"]
    slug = "community-alignment"
    texts, y, pre, order = load_menus(staged(slug)["source.csv"], check)
    assert pre["items"] == old["items"] and pre["raters"] == old["raters"]
    assert abs(pre["different"] - old["different"]) < 1e-12
    n = len(y)
    assert len(texts) == 4 * n
    if n < 100:
        return {
            "eligible": False,
            "reason": "insufficient disjoint pairs",
            "n": n,
            "pre": pre,
        }
    proof, plain, full = score_replies(
        root,
        UNIT,
        (texts, n, 2 * n, slug, float(y.mean())),
        lane.pin(Path(__file__)),
        check,
    )
    proof.update(parent=PARENT, menuPin=order, controls=cal, pre=pre)
    if min(proof["varying"], proof["distinct"]) < 38:
        proof["reason"] = "Incomplete width"
        return proof
    folds = np.array([seed(UNIT + ":fold:" + str(k)) % 5 for k in range(n)])
    logits = forecast(summarize(plain), summarize(full), y, folds)
    losses = np.logaddexp(0, logits) - y[:, None] * logits
    diff = losses[:, 0] - losses[:, 1]
    rng = np.random.default_rng(seed(UNIT + ":paired"))
    draws = diff[rng.integers(0, n, size=(2000, n))].mean(axis=1)
    arrays = {"logits": logits, "targets": y, "folds": folds, "draws": draws}
    dest = root / UNIT / "held.npz"
    if not dest.exists():
        tmp = dest.with_suffix(".part")
        with tmp.open("xb") as out:
            np.savez(out, **arrays)
        tmp.replace(dest)
    with np.load(dest, allow_pickle=False) as z:
        assert all(np.array_equal(z[k], v) for k, v in arrays.items())
    perf = {
        "simple": float(losses[:, 0].mean()),
        "augmented": float(losses[:, 1].mean()),
        "gain": float(diff.mean()),
        "bounds": np.quantile(draws, [0.025, 0.975]).tolist(),
        "draws": len(draws),
    }
    return dict(proof, eligible=True, performance=perf, heldPin=lane.pin(dest))
