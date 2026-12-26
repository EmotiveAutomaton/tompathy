"""Constructed held-out inputs only. No corpus access."""

import numpy as np
import pytest
import word_table_lane as lane
from r46_dials import ARMS, fit
from r46_glass import loss
from r46_swap import donors, fixture, summarize, swap_loss, verify_output


def check():
    pass


def test_known_direction_and_identity():
    assert fixture(check)["knownIncrease"] > 0.10


def test_bins_do_not_leak_or_split_connected_groups():
    rows = np.arange(5 * 220)
    g = rows // 2
    f = rows // 220
    seq = rows % 220
    draw, changed = donors(seq, g, f, "paired", check)
    assert changed.all()
    assert np.all(f[draw] == f) and np.all(g[draw] != g)
    assert np.all(seq[draw] // 22 == seq // 22)
    crowded = g.copy()
    crowded[:22] = -1
    _, mask = donors(seq, crowded, f, "paired", check)
    assert not mask[:22].any() and mask[22:].all()
    with pytest.raises(AssertionError):
        donors(seq, np.zeros_like(g), f, "split", check)


def test_real_operator_replay_and_guard_on_changed_logit():
    rng = np.random.default_rng(665)
    n = 250
    features = [rng.normal(size=(n, w)) for w in (12, 76, 5, 50)]
    groups = np.arange(n) // 2
    fold = groups % 5
    y = rng.uniform(0, 1, n)
    table, saved = fit(features, y, fold, groups, "generated", check)
    draw, _ = donors(rng.integers(200, size=n), groups, fold, "generated", check)
    original = saved[:, ARMS.index("room")]
    args = (features[:3], y, fold, table["selection"], original, draw, check)
    swapped, error = swap_loss(*args)
    assert error < 1e-7 and np.isfinite(swapped).all()
    original[0] += 0.01
    with pytest.raises(AssertionError):
        swap_loss(*args)


def test_terminal_proof_checks_parent_and_intervals(tmp_path):
    rng = np.random.default_rng(772)
    n = 100
    groups = np.arange(n) // 2
    saved = rng.normal(size=(n, 7))
    y = rng.uniform(0, 1, n)
    base = tmp_path / "parent.npz"
    np.savez(base, y=y, groups=groups, logits=saved)
    fixed = loss(y[:, None], saved[:, [1, 3]])
    matrix = np.column_stack((fixed, fixed[:, 1]))
    mask = np.zeros(n, bool)
    file = tmp_path / "swap.npz"
    np.savez(
        file, groups=groups, moved=mask, losses=matrix, parent=lane.pin(base), error=0.0
    )
    row = dict(
        summarize(matrix, groups, mask, "made"),
        pin=lane.pin(file),
        reproductionError=0.0,
    )
    args = (file, "made", row, base, lane.pin(base))
    verify_output(*args)
    assert row["contrasts"][2] == [0, 0, 0]
    row["contrasts"][2][0] = 0.3
    with pytest.raises(AssertionError):
        verify_output(*args)
    with pytest.raises(AssertionError):
        verify_output(*args[:-1], "0" * 64)
