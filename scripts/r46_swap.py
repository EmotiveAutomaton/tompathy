"""TP271-ext-room. Keep observed exchanges fixed and exchange only their five room values."""

import hashlib

import numpy as np
import word_table_lane as lane
from r46_dials import ARMS, INTERACT, TEMP, inputs, ridge
from r46_features import ANCHORS, batchwrite
from r46_glass import GRID, loss, norm
from r46_lock import seed
from r46_natural import signature, verified_producer
from r46_panels import ci

REPEATS = 200
PARENT = "TP271-spark"
UNIT = "TP271-ext-room"


def donors(length, groups, fold, name, check):
    """Permute whole vectors within held length bins, avoiding the recipient's group."""
    n = len(length)
    assert len(groups) == len(fold) == n and set(fold) == set(range(5))
    assert len(set(zip(groups, fold))) == len(set(groups))
    idx = np.arange(n)
    out = np.broadcast_to(idx, (REPEATS, n)).copy()
    rng = np.random.default_rng(seed(UNIT + "/donors/" + name))
    for split in range(5):
        check()
        rows = idx[fold == split]
        assert len(rows) >= 11
        order = rows[np.lexsort((rng.random(len(rows)), length[rows]))]
        for block in np.array_split(order, min(10, len(rows) // 11)):
            # Place equal group keys together on a circle, then rotate by at
            # least the longest run, in either direction. Keep infeasible bins.
            _, codes, counts = np.unique(
                groups[block], return_inverse=True, return_counts=True
            )
            largest = int(counts.max())
            if 2 * largest > len(block):
                continue
            for j in range(REPEATS):
                rank = rng.permutation(len(counts))[codes]
                circle = block[np.lexsort((rng.random(len(block)), rank))]
                k = rng.integers(largest, len(block) - largest + 1)
                out[j, circle] = np.roll(circle, k)
            assert np.all(np.sort(out[:, block], axis=1) == np.sort(block))
    moved = out[0] != idx
    assert np.all((out != idx) == moved)
    assert np.all(fold[out] == fold)
    assert np.all(groups[out[:, moved]] != groups[moved])
    return out, moved


def swap_loss(parts, y, fold, choices, original, donor, check):
    """Reconstruct only the selected room fits and require the original forecasts."""
    p, s, d = parts
    assert s.shape == (len(y), 76) and d.shape == (len(y), 5)
    x = inputs(p, s, d)
    result = np.full(len(y), np.nan)
    max_error = 0.0
    for k in range(5):
        check()
        tr = fold != k
        te = ~tr
        pick = choices[k]["indices"][ARMS.index("room")]
        penalty, temp = divmod(pick, len(TEMP))
        assert 0 <= penalty < len(GRID)
        m = y[tr].mean().clip(0.001, 0.999)
        base = np.log(m / (1 - m))
        z = norm(x, tr)
        coeff = ridge(z, (y[tr] - m) / (m * (1 - m)), tr)[:, penalty] / TEMP[temp]
        saved = original[te]
        np.testing.assert_allclose(base + z[te] @ coeff, saved, rtol=0, atol=1e-7)
        max_error = max(max_error, float(np.abs(base + z[te] @ coeff - saved).max()))
        # Only the final ten columns move. Recompute all five interactions
        # using the recipient's own channel scores. Keep standardization fixed.
        scale = np.maximum(x[tr].std(0), 1e-8)
        w = coeff / scale
        effect = w[-10:-5] + s[te][:, 38 + INTERACT] * w[-5:]
        draw = donor[:, te]
        assert np.all(fold[draw] == k)
        direct = inputs(p[te], s[te], d[draw[0]])
        reference = base + ((direct - x[tr].mean(0)) / scale) @ coeff
        acc = np.zeros(te.sum())
        for i in range(0, len(draw), 20):
            check()
            delta = np.sum((d[draw[i : i + 20]] - d[te]) * effect, axis=2)
            if not i:
                np.testing.assert_allclose(
                    saved + delta[0], reference, rtol=0, atol=1e-7
                )
            acc += loss(y[te], saved + delta).sum(0)
        result[te] = acc / len(draw)
    assert np.isfinite(result).all()
    return result, max_error


def summarize(matrix, groups, moved, tag):
    """Positive erosion means that replacing the room increased loss."""
    assert np.isfinite(matrix).all() and matrix.shape == (len(groups), 3)
    assert moved.dtype == bool and moved.shape == (len(groups),)
    solo, original, swap = matrix.T
    np.testing.assert_allclose(swap[~moved], original[~moved], rtol=0, atol=1e-10)
    differences = np.column_stack((solo - original, solo - swap, swap - original))
    return {
        "rows": len(groups),
        "clusters": len(np.unique(groups)),
        "coverage": float(moved.mean()),
        "nats": matrix.mean(0).tolist(),
        "contrasts": ci(differences, groups, UNIT + "/" + tag),
    }


def verify_output(file, tag, row, parent, parent_pin):
    """Check a closed comparison from the two saved files without inference."""
    assert lane.pin(file) == row["pin"] and lane.pin(parent) == parent_pin
    with (
        np.load(file, allow_pickle=False) as z,
        np.load(parent, allow_pickle=False) as p,
    ):
        assert z["parent"].item() == parent_pin
        assert z["error"].item() == row["reproductionError"] <= 1e-7
        assert np.array_equal(z["groups"], p["groups"])
        original = loss(
            p["y"][:, None], p["logits"][:, [ARMS.index("solo"), ARMS.index("room")]]
        )
        np.testing.assert_allclose(z["losses"][:, :2], original, rtol=0, atol=1e-10)
        recreated = summarize(z["losses"], z["groups"], z["moved"], tag)
    for k, value in recreated.items():
        np.testing.assert_allclose(value, row[k], rtol=0, atol=1e-10)


def verify_closed(root, receipt):
    record = root / "results" / (UNIT + ".json")
    assert lane.pin(record) == receipt
    job = lane.read(record)
    assert job["unit"] == UNIT and job["identity"] == "r46/dec26a"
    assert lane.read(root / job["block"] / "released.json")["owner"] == job["owner"]
    result = job["result"]
    file = root / "results" / (PARENT + ".json")
    assert lane.pin(file) == result["parent"]
    assert not result["primary"] and result["permutations"] == REPEATS
    counts = {}
    for panel, meta in lane.read(file)["result"]["panels"].items():
        for name, score in meta["scores"].items():
            tag = panel + "-" + name.removesuffix("-main")
            row = result["panels"][tag]
            verify_output(
                root / UNIT / (tag + ".npz"),
                tag,
                row,
                root / "glass" / panel / (name + ".npz"),
                score["pin"],
            )
            counts[tag] = row["rows"]
    assert set(counts) == set(result["panels"])
    return {"receipt": receipt, "parent": result["parent"], "checked": counts}


def fixture(check):
    rng = np.random.default_rng(seed(UNIT + "/known"))
    n = 640
    g = np.arange(n) // 2
    f = g % 5
    p, s, d = (rng.normal(size=(n, w)) for w in (8, 76, 5))
    y = (d[:, 0] > 0).astype(float)
    order, moved = donors(np.ones(n), g, f, "known", check)
    assert moved.all()
    choice = [{"indices": [0, 0, 0, 2 * len(TEMP) + 4]}] * 5
    original = np.zeros(n)
    x = inputs(p, s, d)
    for k in range(5):
        tr = f != k
        mu = y[tr].mean()
        z = norm(x, tr)
        b = ridge(z, (y[tr] - mu) / (mu * (1 - mu)), tr)[:, 2]
        original[~tr] = np.log(mu / (1 - mu)) + z[~tr] @ b
    result, _ = swap_loss((p, s, d), y, f, choice, original, order, check)
    equal, _ = swap_loss(
        (p, s, d),
        y,
        f,
        choice,
        original,
        np.broadcast_to(np.arange(n), order.shape),
        check,
    )
    observed = loss(y, original)
    np.testing.assert_allclose(equal, observed, atol=1e-10)
    gain = float((result - observed).mean())
    assert gain > 0.10
    return {"knownIncrease": gain, "identity": True, "groupIsolation": True}


def rebuild(rows, name, folder, turns, meta, producer):
    from r46_text import build

    file = folder / "inputs.npz"
    assert lane.pin(file) == meta["features"]
    assert lane.read(folder / "features.json") == meta
    vocab = dict.fromkeys([*ANCHORS, *[s for row in rows for s in row]])
    texts = sorted(vocab, key=len)
    assert len(texts) == meta["strings"]
    assert signature(texts, producer) == meta["signature"]
    index = {s: i for i, s in enumerate(texts)}
    with np.load(file, allow_pickle=False) as data:
        assert data["signature"].item() == meta["signature"]
        a = data["indices"]
        assert np.array_equal(a, [[index[t] for t in row] for row in rows])
        parts = build(
            rows,
            data["base"][a].astype(float),
            data["glass"][a],
            data["directions"],
            name == "prism",
            turns,
        )
    return parts[:3]


def run(w, root, check, prior):
    from r46_text import cmv_panel, community, dice, prism

    gate = lane.read(root / "room-parent.json")
    assert gate["receipt"] == lane.pin(root / "results" / (PARENT + ".json"))
    src = prior(PARENT)
    producer = verified_producer(root)
    assert src["primary"] is False and prior("TP271-cal")["eligible"]
    control = fixture(check)
    out = root / UNIT
    out.mkdir(exist_ok=True)
    tables = {}
    readers = {
        "dices": dice,
        "community": lambda: community(check),
        "cmv": lambda: cmv_panel(w, root, check),
        "prism": lambda: prism(check),
    }
    assert set(readers) == set(src["panels"]) == set(gate["checked"])
    for name, get in readers.items():
        check()
        folder = root / "glass" / name
        panel = src["panels"][name]
        meta = panel["models"]
        assert gate["checked"][name]["features"] == meta["features"]
        rows, labels, groups, turns = get()
        parts = rebuild(rows, name, folder, turns, meta, producer)
        length = np.array([sum(len(t.split()) for t in row) for row in rows])
        fold = np.array([seed("TP271/" + name + "/" + str(k)) % 5 for k in groups])
        order, moved = donors(length, groups, fold, name, check)
        assert set(panel["scores"]) == {k + "-main" for k in labels}
        for target, y in labels.items():
            check()
            tag = name + "-" + target
            score = panel["scores"][target + "-main"]
            old = folder / (target + "-main.npz")
            assert (
                score["pin"] == lane.pin(old) and score["features"] == meta["features"]
            )
            with np.load(old, allow_pickle=False) as z:
                assert np.array_equal(y, z["y"]) and np.array_equal(groups, z["groups"])
                assert np.array_equal(fold, z["folds"]) and score["arms"] == list(ARMS)
                saved = z["logits"]
            path = out / (tag + ".npz")
            if not path.exists():
                result, error = swap_loss(
                    parts,
                    y,
                    fold,
                    score["selection"],
                    saved[:, ARMS.index("room")],
                    order,
                    check,
                )
                fixed = loss(
                    y[:, None], saved[:, [ARMS.index("solo"), ARMS.index("room")]]
                )
                batchwrite(
                    path,
                    losses=np.column_stack((fixed, result)),
                    groups=groups,
                    moved=moved,
                    parent=score["pin"],
                    error=error,
                    donor=hashlib.sha256(order.tobytes()).hexdigest(),
                )
            with np.load(path, allow_pickle=False) as z:
                assert z["parent"].item() == score["pin"]
                assert z["donor"].item() == hashlib.sha256(order.tobytes()).hexdigest()
                assert np.array_equal(z["groups"], groups) and np.array_equal(
                    z["moved"], moved
                )
                table = summarize(z["losses"], groups, moved, tag)
                err = z["error"].item()
                assert err <= 1e-7
            tables[tag] = dict(table, reproductionError=err, pin=lane.pin(path))
    return {
        "parent": gate["receipt"],
        "primary": False,
        "controls": control,
        "permutations": REPEATS,
        "bootstrap": 2000,
        "panels": tables,
    }
