"""Confirm the Community forecast and remove the largest component without refitting."""

import numpy as np
import word_table_lane as lane
from r48_lock import seed


def contrast(losses, group, label, check):
    keys, index, n = np.unique(group, return_inverse=True, return_counts=True)
    assert len(keys) >= 11 and len(losses) == len(group)
    diff = losses[:, :2] - losses[:, 2:]
    means = np.column_stack([np.bincount(index, weights=x) / n for x in diff.T])
    random = np.random.default_rng(seed("TP285-cluster:" + label))
    draws = []
    for _ in range(20):
        check()
        draws.extend(means[random.integers(len(keys), size=(100, len(keys)))].mean(1))
    low, high = np.percentile(draws, [2.5, 97.5], axis=0)
    return {
        "clusters": len(keys),
        "n": len(group),
        "gain": means.mean(0).tolist(),
        "lower": low.tolist(),
        "upper": high.tolist(),
        "loss": losses.mean(0).tolist(),
    }


def check_saved(x, parent, check):
    keep = x["included"]
    y = x["target"]
    f = x["fold"]
    g = x["component"]
    order = x["order"]
    assert len(order) == parent["needed"] == len(np.unique(order))
    assert len(g) == len(keep) == 24000 and np.issubdtype(keep.dtype, np.bool_)
    assert (
        len(np.unique(g)) == 135
        and len(np.unique(np.column_stack([g, f]), axis=0)) == 135
    )
    assert np.array_equal(x["donor"] >= 0, keep)
    ids = x["donor"][keep]
    assert np.array_equal(x["length"][ids], x["length"][keep])
    assert (g[ids] != g[keep]).all() and (f[ids] == f[keep]).all()
    assert int((~keep).sum()) == parent["excluded"]
    z = x["logits"]
    assert z.shape == (sum(keep), 4, 3) and np.isfinite(z).all()
    # Compute the natural-log losses independently, using pairwise reduction.
    loss = np.logaddexp.reduce(z, axis=1) - z[np.arange(len(z)), y[keep]]
    np.testing.assert_allclose(loss, x["loss"], rtol=0, atol=1e-10)
    original = contrast(loss, g[keep], "community", check)
    for name, val in original.items():
        np.testing.assert_allclose(val, parent["panel"][name], rtol=0, atol=1e-10)
    keys, counts = np.unique(g, return_counts=True)
    # Use the signed menu counts before donor exclusions. Break ties without outcomes.
    top = min(keys[counts == counts.max()], key=lambda j: seed("TP285-omit:" + str(j)))
    included = g[keep] != top
    result = contrast(loss[included], g[keep][included], "community-omit", check)
    return {
        "primaryReplay": original,
        "sensitivity": result,
        "excluded": int(sum(~included)),
        "rosterExcluded": int(counts.max()),
        "largestTies": int(sum(counts == counts.max())),
        "frozenTraining": True,
        "donorsFixed": True,
    }


def run(root, plan, unit, check):
    assert unit == "TP285-ext-largest" and plan["step"] in (
        "community-omit",
        "room-supplements",
    )
    src = root / plan["historyBlock"]
    rec = src / "components/TP285-reactions.json"
    assert lane.pin(rec) == plan["historyReceipt"]
    row = lane.read(rec)
    assert (
        row["owner"]
        == lane.read(src / "done.json")["owner"]
        == lane.read(src / "released.json")["owner"]
    )
    frozen = root / "glass/capped/forecast.npz"
    parent = row["result"]
    assert lane.pin(frozen) == parent["pin"]
    assert lane.pin(root / "history48.npz") == parent["ng"]
    with np.load(frozen, allow_pickle=False) as x:
        analysis = check_saved(x, parent, check)
    return {
        **analysis,
        "parentPin": plan["historyReceipt"],
        "forecastPin": parent["pin"],
    }
