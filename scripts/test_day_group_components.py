import numpy as np
import pytest
from day_cpu import differences
from day_group_components import align, first
from day_group_components_check import best, independent
from scipy.stats import spearmanr


def test_three_planted_groups_survive_independent_builds():
    r = np.random.default_rng(119)
    latent = r.normal(size=(720, 3))
    scores = latent[:, np.arange(19) % 3] + r.normal(0, 0.4, (720, 19))
    half = np.arange(len(scores)) % 2
    full = spearmanr(scores).statistic
    a = first(scores, half, full, 3, lambda: None)
    b = independent(scores, half, full, 3, lambda: None)
    assert differences(a, b) == []
    assert all(x["keptForNaming"] for x in a["components"]["3"])
    assert sorted(len(x["salient"]) for x in a["components"]["3"]) == [6, 6, 7]


def test_matching_is_invariant_to_sign_and_order():
    a = np.eye(4)
    b = a[:, [2, 0, 3, 1]] * [-1, 1, -1, 1]
    i, c = align(a, b)
    j, v = best(a.T, b.T)
    assert list(i) == j == [1, 3, 0, 2]
    np.testing.assert_allclose(abs(c), v)
    np.testing.assert_allclose(v, 1)


def test_channel_means_keep_duplicate_opening_occurrences():
    from day_group_channel_inputs import means

    values = np.array([[0.0, 0.5], [1.0, 0.8]])
    a, b = means(
        values, np.array([0, 0, 0, 2]), np.array([0, 1, 0, 1]), np.array([3, 0, 1])
    )
    np.testing.assert_allclose(a, [[1 / 3, 0.6], [1.0, 0.8]])
    np.testing.assert_array_equal(a, b)


def test_exact_bootstrap_links_and_constant_output():
    from day_group_links import first
    from day_group_links_check import independent

    rng = np.random.default_rng(444)
    tags = rng.integers(0, 40, (90, 5)).astype(float)
    corr = spearmanr(tags).statistic
    ch = np.column_stack([tags[:, 0], np.ones(len(tags))])
    args = (
        tags,
        corr,
        corr[:, :2],
        {"N1": [0], "N2": [2, 3]},
        ch,
        ["varying", "constant"],
        ["a", "b"],
        lambda: None,
        50,
    )
    a = first(*args)
    b = independent(*args)
    assert differences(a, b) == []
    assert a["varying"]["components"]["highest"] == ["a"]
    assert a["varying"]["mapGroups"]["winnerShare"]["N1"] == 1.0
    assert a["constant"]["components"]["usableDraws"] == 0


def test_channel_resume_copies_and_binds_each_saved_block(tmp_path):
    import json

    import pytest
    from day_group_channel_inputs import pin, restore

    old = tmp_path / "TP87-channel-inputs-a"
    old.mkdir()
    block = old / "shards-00000.npz"
    np.savez(block, positions=np.array([2]), scores=np.full((1, 10), 0.5))
    (old / "progress.json").write_text('{"verifiedShards":100}')
    orig = tmp_path / "TP87-channel-inputs-plan.json"
    orig.write_text("{}")
    cfg = {
        "originalPlan": pin(orig),
        "preserved": {p.name: pin(p) for p in old.iterdir()},
    }
    (tmp_path / "TP87-channel-inputs-confirm-plan.json").write_text(json.dumps(cfg))
    target = tmp_path / "fresh"
    target.mkdir()
    v = np.full((3, 10), np.nan)
    assert restore(target, v, lambda: None) == 100
    assert np.isnan(v[:2]).all() and (v[2] == 0.5).all()
    assert (target / block.name).read_bytes() == block.read_bytes()
    block.write_bytes(b"changed")
    with pytest.raises(ValueError):
        restore(target, v, lambda: None)


def test_map_only_uses_linear_standardization_with_nonlinear_margins():
    from day_group_links import first
    from day_group_links_check import independent

    rng = np.random.default_rng(47)
    t = np.exp(rng.normal(size=(75, 4)) * [2, 0.1, 1, 0.4])
    z = (t - t.mean(0)) / t.std(0)
    chan = z[:, :2].mean(1)[:, None]
    args = (
        t,
        spearmanr(t).statistic,
        np.empty((4, 0)),
        {"a": [0, 1], "b": [2, 3]},
        chan,
        ["test"],
        [],
        lambda: None,
        31,
    )
    a = first(*args, linear=True)
    b = independent(*args, linear=True)
    assert differences(a, b) == []
    assert a["test"]["mapGroups"]["correlations"]["a"] == pytest.approx(1.0)
    assert first(*args)["test"]["mapGroups"]["correlations"]["a"] < 0.99
