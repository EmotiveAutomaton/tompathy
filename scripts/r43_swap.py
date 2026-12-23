"""Keep the existing deal as the starting point for a reciprocal exchange."""

import itertools
from pathlib import Path

import numpy as np
import r43_extensions as first
import r43_sensitivity as sens
import r43_trade as trade
import r43_veto as veto
import word_table_lane as lane

RULE = "96ad932884ee11738eba7ea44fc8ea01b4c6eed78b6d1cfcb13158583a3c2b34"
PARENT = "ba524a4aa6c5791a39573d491c2778931de60847423fc3cc7c3a93c41ecd49d6"
SAVED = "f7f0e6d5304bb0867e130058af58761f3ab208c39a6427ec9f99c9f5fbd88da0"


def swap(x, i, j):
    # First person holds x. They want i and can offer j.
    y = x.copy()
    if i != j:
        size = np.minimum(3 - x[:, i], x[:, j])
        y[:, i] += size
        y[:, j] -= size
    return y


def fixture():
    x = trade.SPLITS
    for u, v in itertools.product(range(6), repeat=2):
        i, j = first.TOP[[u, v]]
        after = swap(x, i, j)
        np.testing.assert_array_equal(after, 3 - swap(3 - x, j, i))
        np.testing.assert_array_equal(after.sum(1), x.sum(1))
        assert np.all((after >= 0) & (after <= 3))
        assert np.array_equal(swap(after, i, j), after)
        change = (after - x) @ trade.WEIGHTS[[u, v]].T * [1, -1]
        assert np.all(change >= 0)
        assert np.array_equal((change > 0).all(1), (after != x).any(1))
    given = np.array([[0, 3, 0], [3, 0, 0], [0, 0, 1]])
    np.testing.assert_array_equal(swap(given, 0, 1), given[[1, 1, 2]])
    np.testing.assert_array_equal(swap(given, 1, 1), given)
    # Naming 1 while preferring 0 can cost the first party points.
    assert (swap(given, 1, 0) - given)[1] @ trade.WEIGHTS[0] == -3


def endpoints(values, starts, by, binary=False):
    lo = np.minimum.reduceat(values, starts)
    hi = np.maximum.reduceat(values, starts)
    assert np.all(lo <= hi)
    if binary:
        if np.any(lo < -1e-10) or np.any(hi > 1 + 1e-10):
            raise ValueError("Invalid probability")
        # Require support in both directions under every compatible start.
        if min((lo > 1e-10).sum(), (hi < 1 - 1e-10).sum()) < 11:
            return None
    return [trade.stats(t, by) for t in (lo, hi)]


def run_swap(root, check):
    assert lane.pin(Path("docs/exchange/r43/dec21a/SWAP_2026-12-22.md")) == RULE
    parent = root / "results/TP241-veto.json"
    assert lane.pin(parent) == PARENT
    previous = lane.read(parent)["result"]
    path = root / "TP241-forecasts.npz"
    assert lane.pin(path) == SAVED
    fixture()
    with np.load(path, allow_pickle=False) as z:
        mask = (z["actual"] >= 0).all(1)
        assert mask.sum() == 389 and len(mask) == 396
        p, y, a = z["p"][-1, mask], z["y"][mask], z["actual"][mask]
    by = trade.draws(len(y), "TP241-swap")
    actual_top = first.TOP[y]
    text_top = (p @ np.eye(3)[first.TOP]).argmax(-1)
    base = np.stack([sens.allocation(p, y, actual_top, rev)[0] for rev in (False, True)])
    old = veto.outcomes(base, a)[2].mean(0)
    np.testing.assert_allclose(old.mean(), previous["rows"]["answers"]["retained"][0])

    scores = np.stack([first.pay(x, y) for x in trade.SPLITS], axis=1)
    match = (scores == a[:, None, :]).all(2)
    assert np.all(match.any(1))
    owner, idx = np.where(match)
    starts = np.flatnonzero(np.r_[True, np.diff(owner) != 0])
    assert np.array_equal(owner[starts], np.arange(len(y)))
    x = trade.SPLITS[idx]
    limit = first.frontiers(y, a)[1] - a.sum(1)
    np.testing.assert_allclose(limit.mean(), previous["bound"][0])
    arms = {k: np.zeros((len(x), 4)) for k in ("1.0", "0.9", "0.75", "text")}
    best = np.zeros(len(x))
    mass = {k: np.zeros(len(y)) for k in arms}
    for names in itertools.product(range(3), repeat=2):
        check()
        proposal = first.pay(swap(x, *names), y[owner])
        loss, gain, kept = veto.outcomes(proposal, a[owner])
        best = np.maximum(best, kept)
        outcomes = np.column_stack((gain, loss, proposal.sum(1) - a[owner].sum(1), kept))
        for arm, sums in arms.items():
            if arm == "text":
                prob = (text_top == names).all(1).astype(float)
            else:
                h = float(arm)
                prob = np.where(actual_top == names, h, (1 - h) / 2).prod(1)
            mass[arm] += prob
            sums += outcomes * prob[owner, None]
    assert np.all(best <= limit[owner])
    assert not arms["1.0"][:, 1].any()
    result = {}
    for arm, sums in arms.items():
        np.testing.assert_allclose(mass[arm], 1)
        assert np.all(sums[:, 3] <= best + 1e-10)
        result[arm] = {
            k: endpoints(sums[:, j], starts, by, j < 2)
            for j, k in enumerate(("improve", "loss", "joint", "retained"))
        }
    return {
        "rule": RULE,
        "parent": PARENT,
        "n": len(y),
        "arms": result,
        "bestSwap": endpoints(best, starts, by),
        "limit": trade.stats(limit, by),
        "paired": endpoints(arms["1.0"][:, 3] - old[owner], starts, by),
    }


if __name__ == "__main__":
    fixture()
    print("All 2,304 order and starting split checks passed with reversal.")
