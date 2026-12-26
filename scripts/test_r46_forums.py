"""Synthetic pairs only. No public or restricted archives are used."""

import numpy as np
import pytest
from r46_dials import ARMS, INTERACT, inputs, paired, path, reverse_pair
from r46_dials import fixture as unpaired_check
from r46_forums import fixture, select_source, summary, verify_transfer
from word_table_lane import pin


def sample(n=180):
    r = np.random.default_rng(6703)
    feats = [r.normal(size=(n * 2, d)) for d in (8, 76, 5, 52)]
    return feats, r.integers(2, size=n).astype(float)


def test_full_exchange_product_and_pair_order():
    parts, _ = sample()
    p, s, d, h = paired(parts)
    exact = inputs(*parts[:3])
    np.testing.assert_allclose(inputs(p, s, d), exact[::2] - exact[1::2])
    np.testing.assert_allclose(
        inputs(*reverse_pair((p, s, d, h))[:3]), -inputs(p, s, d)
    )
    np.testing.assert_allclose(h, parts[3][::2] - parts[3][1::2])
    assert not np.allclose(
        inputs(p, s, d)[:, -5:],
        (d[:, 0] - d[:, 1]) * (s[:, 0] - s[:, 1])[:, 38 + INTERACT],
    )


def test_held_labels_cannot_move_scores_or_clamp_signs():
    feats, y = sample(260)
    f = paired(feats)
    te = np.arange(len(y)) % 5 == 0
    a = path(f, y, ~te, te, True)
    y[te] = np.nan
    b = path(f, y, ~te, te, True)
    for first, second in zip(a[0], b[0], strict=True):
        np.testing.assert_array_equal(first, second)
    assert a[2](0) == b[2](0)
    assert len(a[2](0)[0]) == 4
    with pytest.raises(AssertionError):
        path(f, np.zeros(len(te)), te, te)


def test_frozen_source_validation_and_unswapped_bootstrap():
    feats, y = sample(360)
    f = paired(feats)
    source = tuple(x[:300] for x in f)
    target = tuple(x[300:] for x in f)
    v = np.arange(300) % 5 == 0
    a, meta = select_source(source, y[:300], v, target, lambda: None)
    other, second = select_source(
        source, y[:300], v, reverse_pair(target), lambda: None
    )
    assert meta["choices"] == second["choices"]
    np.testing.assert_allclose(a, -other, rtol=0, atol=1.0e-7)
    assert a.shape == (60, 7)
    z = summary(a, y[300:], np.arange(60) % 3, "test", lambda: None)
    assert z["pairs"] == 60 and z["gain"][ARMS.index("room")] == [0, 0, 0]
    with pytest.raises(ValueError):
        summary(a, y[300:-1], np.arange(60) % 3, "test", lambda: None)


def test_constructed_room_interaction_and_original_unpaired_fixtures():
    result = fixture(lambda: None)
    assert result["small"]["correct"] == 102 and not result["small"]["above80"]
    assert result["full"]["correct"] == 2257 and result["full"]["above80"]
    assert result["transfer"]["hybridAccuracy"] > 0.80
    assert unpaired_check()


def test_private_verifier_rejects_changed_boundaries_and_artifacts(tmp_path):
    f, y = sample(60)
    path = tmp_path / "rows.npz"
    logits, strata = f[0][:60, :7], np.arange(60) % 3
    np.savez(path, logits=logits, strata=strata, y=y)
    table = summary(logits, y, strata, "fixture", lambda: None)
    row = {"table": table, "pin": pin(path)}
    args = (path, "fixture", row, 60, [0, 1, 2], lambda: None)
    verify_transfer(*args)
    table["gain"][1][2] += 0.01
    with pytest.raises(AssertionError):
        verify_transfer(*args)
    table["gain"][1][2] -= 0.01
    row["pin"] = "0" * 64
    with pytest.raises(AssertionError):
        verify_transfer(*args)
