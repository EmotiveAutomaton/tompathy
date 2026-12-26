"""W-only cross-forum comparison for TP271. All paired forecasts and summaries stay on W."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
import r46_features as v
import word_table_lane as lane
from r46_dials import ARMS, inputs, paired, path, reverse_pair
from r46_glass import calibration_error, loss
from r46_lock import seed
from r46_text import build, wiki
from r46_textproof import bank
from scipy.special import expit


def select_source(source, y, validation, target, check):
    """Fit on the source panel alone. The target's outcomes never enter this function."""
    n = len(y)
    assert validation.dtype == bool and validation.shape == (n,)
    assert 0 < validation.sum() < n
    assert all(len(z) == n for z in source)
    assert set(np.unique(y)) == {0, 1}
    check()
    trial = path(source, y, ~validation, validation)
    picks = [int(loss(y[validation, None], t).mean(0).argmin()) for t in trial]
    del trial
    check()
    m = len(target[0])
    assert all(len(z) == m for z in target)
    combined = tuple(
        np.concatenate((a, b)) for a, b in zip(source, target, strict=True)
    )
    train = np.arange(n + m) < n
    pred, cov, intervention = path(
        combined, np.r_[y, np.full(m, np.nan)], train, ~train, True
    )
    scores = np.column_stack([t[:, k] for t, k in zip(pred, picks, strict=True)])
    assert scores.shape == (m, len(ARMS)) and np.isfinite(scores).all()
    audit, penalty = intervention(picks[-1])
    return scores, {
        "choices": picks,
        "residualIndex": int(penalty),
        "trainingCov": float(cov),
        "interventions": (np.array(audit) / m).tolist(),
        "allSameSign": all(row[2] == m for row in audit),
    }


def summary(logits, y, strata, tag, check):
    if y.shape != (len(logits),) or strata.shape != y.shape:
        raise ValueError("Roster lengths changed")
    assert set(np.unique(y)) == {0, 1}
    ll = loss(y[:, None], logits)
    delta = ll - ll[:, [ARMS.index("room")]]
    rng = np.random.default_rng(seed("TP271-private-" + tag))
    draws = np.zeros((2000, len(ARMS)))
    for split in np.unique(strata):
        a = delta[strata == split]
        assert len(a) >= 11
        for i in range(0, len(draws), 50):
            check()
            ix = rng.integers(len(a), size=(50, len(a)))
            draws[i : i + 50] += a[ix].sum(1) / len(y)
    return {
        "pairs": len(y),
        "nats": ll.mean(0).tolist(),
        "gain": np.column_stack(
            (delta.mean(0), np.quantile(draws, [0.025, 0.975], axis=0).T)
        ).tolist(),
        "ece": [float(calibration_error(y, t)) for t in expit(logits).T],
    }


def verify_transfer(path, tag, row, n, partitions, check):
    """Recreate every reported loss, interval and calibration error without fitting."""
    assert path.is_file() and lane.pin(path) == row["pin"]
    with np.load(path, allow_pickle=False) as z:
        assert set(z.files) == {"logits", "y", "strata"}
        logits, y, strata = z["logits"], z["y"], z["strata"]
    assert logits.shape == (n, len(ARMS)) and np.isfinite(logits).all()
    assert set(np.unique(strata)) == set(partitions)
    actual = summary(logits, y, strata, tag, check)
    table = row["table"]
    assert actual["pairs"] == n == table["pairs"]
    for key in ("nats", "gain", "ece"):
        np.testing.assert_allclose(actual[key], table[key], atol=1e-10, rtol=0)


def planted_pairs(n, m, check):
    rng = np.random.default_rng(seed("TP271:forum:exchange"))

    # Only a within-exchange interaction separates the two synthetic alternatives.
    def sample(n):
        parts = [rng.normal(size=(2 * n, width)) for width in (8, 76, 5, 64)]
        y = (parts[1][:, 41] * parts[2][:, 0]).reshape(n, 2)
        return paired(parts), (y[:, 0] > y[:, 1]).astype(float)

    source, y = sample(n)
    target, test = sample(m)
    valid = np.arange(len(y)) % 5 == 0
    both = tuple(
        np.concatenate((a, b))
        for a, b in zip(target, reverse_pair(target), strict=True)
    )
    pred, audit = select_source(source, y, valid, both, check)
    positive, negative = np.split(pred, 2)
    assert np.max(np.abs(positive + negative)) < 1e-7
    assert audit["trainingCov"] < 1e-7
    a = inputs(*target[:3])
    assert np.allclose(a, -inputs(*reverse_pair(target)[:3]))
    assert np.array_equal(a[:, -5] > 0, test)
    recovered = int(((positive[:, ARMS.index("room")] > 0) == test).sum())
    return {
        "train": n,
        "test": m,
        "correct": recovered,
        "above80": recovered / m > 0.80,
        "swapError": float(np.max(np.abs(positive + negative))),
        "trainingCov": audit["trainingCov"],
    }


def transfer_controls(check):
    """Use the previous protocol's joint plant, with no synthetic room signal."""
    from r45_lock import seed as original_seed

    rng = np.random.default_rng(original_seed("TP258-ext-awry:recovery"))
    g = rng.normal(size=(480, 38))
    x = rng.normal(size=(480, 55))
    m = rng.normal(size=(480, 5))
    y = (x[:, 0] + g[:, 5] + rng.normal(0, 0.3, 480) > 0).astype(float)
    solo = np.zeros((480, 2, 76))
    solo[:, 0, 38:] = g / 2
    solo[:, 1, 38:] = -g / 2
    all_parts = (m, solo, np.zeros((480, 2, 5)), x)
    source = tuple(v[:320] for v in all_parts)
    target = tuple(v[320:] for v in all_parts)
    valid = np.arange(320) % 5 == 0
    logits, audit = select_source(source, y[:320], valid, target, check)
    changed = tuple(np.concatenate((v[:80], 1000 * v[80:])) for v in target)
    changed_logits, alt = select_source(source, y[:320], valid, changed, check)
    assert audit["choices"] == alt["choices"]
    np.testing.assert_allclose(logits[:80], changed_logits[:80], atol=1e-7)
    accuracy = float(((logits[:, ARMS.index("hybrid")] > 0) == y[320:]).mean())
    assert accuracy > 0.80
    null = summary(np.zeros_like(logits), y[320:], np.zeros(160, int), "flat", check)
    assert not np.any(null["gain"])
    return {"hybridAccuracy": accuracy, "equalForecastGain": 0, "invariant": True}


def fixture(check):
    # Preserve the initial small-sample miss explicitly. Do not infer recovery
    # in small subsets from the separate full-roster engineering check.
    small = planted_pairs(480, 130, check)
    full = planted_pairs(1714, 2568, check)
    assert full["above80"]
    return {"small": small, "full": full, "transfer": transfer_controls(check)}


def verified_wiki(root, meta, check):
    folder = root / "glass/wiki"
    check()
    bank(folder, meta)
    rows, labels, _, (fold, _) = wiki(root, check)
    # Reconstruct the exact ordered vocabulary, without re-running the Wikipedia models.
    vocab = dict.fromkeys([*v.ANCHORS, *[s for row in rows for s in row]])
    ordered = sorted(vocab, key=len)
    stamp = hashlib.sha256(
        (lane.pin(Path(v.__file__)) + v.REG + v.Q21 + v.APP).encode()
    )
    for t in ordered:
        stamp.update(hashlib.sha256(t.encode()).digest())
    assert stamp.hexdigest() == meta["signature"]
    lookup = {t: i for i, t in enumerate(ordered)}
    with np.load(folder / "inputs.npz", allow_pickle=False) as z:
        ix = z["indices"]
        assert np.array_equal(ix, [[lookup[t] for t in row] for row in rows])
        parts = build(
            rows,
            z["base"][ix].astype(float),
            z["glass"][ix],
            z["directions"],
            False,
            None,
        )
    return paired(parts), labels["attack"], fold


def compare(w, root, check, prior):
    if os.name != "nt" or root.resolve() != Path(".local/r46/dec26a").resolve(
        strict=True
    ):
        raise ValueError("Workstation only")
    from r45_archive25 import CHECKSUMS, CMV, projection
    from r45_tp258_ext_awry import convert

    gate = lane.read(root / "TP271-proof.json")
    assert gate == {
        "eligible": True,
        "bank": "a770cfe6dfdc372fb576927f6c99544f23f89c0674f668f4043dc450cdd89d44",
        "pin": "9534a419bd543929de8a194307fe91febab3696fb42565466574f87489de0aa1",
    }
    wiki_meta = prior("TP271-wiki")["panels"]["wiki"]["models"]
    controls = prior("TP271-wiki")["pairedFixture"]
    assert controls["full"]["above80"] and controls["transfer"]["hybridAccuracy"] > 0.80
    src = projection(CMV, check)
    clock = lane.read(src.parent / "CLOCK_CHECKS.json")
    assert clock["matched_labels_and_splits"] and clock["retention"] == {
        "held_pairs": 853,
        "kept_pairs": 2568,
    }
    assert clock["cross_partition_account_labels"] >= 11
    x, wy, fold = verified_wiki(root, wiki_meta, check)
    with (src / "opening_pairs.jsonl").open("rb") as stream:
        texts, _, cy, split = convert(map(json.loads, stream), check)
    assert (
        len(texts) == 10272
        and len(cy) == 2568
        and set(split) == {"train", "val", "test"}
    )
    rows = list(zip(texts[::2], texts[1::2], strict=True))
    hidden, glass, d, meta = v.encode(w, root, "W", "private-forum", rows, check)
    local = paired(build(rows, hidden, glass, d, False, None))
    train = split != "test"
    directions = {}
    for tag, source, y, validation, target, ty, strata in (
        ("wikiToCmv", x, wy, fold == 0, local, cy, split),
        (
            "cmvToWiki",
            tuple(z[train] for z in local),
            cy[train],
            split[train] == "val",
            x,
            wy,
            np.zeros(len(wy), int),
        ),
    ):
        check()
        scores, audit = select_source(source, y, validation, target, check)
        table = summary(scores, ty, strata, tag, check)
        dst = root / "glass/private-forum" / (tag + ".npz")
        if not dst.exists():
            v.batchwrite(dst, logits=scores, y=ty, strata=strata)
        with np.load(dst, allow_pickle=False) as f:
            assert np.array_equal(f["logits"], scores) and np.array_equal(f["y"], ty)
            assert np.array_equal(f["strata"], strata)
        directions[tag] = {"selection": audit, "table": table, "pin": lane.pin(dst)}
    return {
        "localOnly": True,
        "primary": False,
        "fixture": controls,
        "draws": 2000,
        "source": CHECKSUMS[CMV][1],
        "wiki": wiki_meta["features"],
        "bank": meta,
        "arms": list(ARMS),
        "directions": directions,
    }
