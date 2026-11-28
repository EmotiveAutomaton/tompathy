import day_topic_verify as second
import numpy as np
from day_topic_results import decide, observed_slope
from rapid_highest_need import leaders, statistic
from rapid_worry_repeat import distribution, moments, repeats


def test_topic_verdict_controls_and_tied_groups():
    r = np.random.default_rng(47)
    left = r.normal(size=(25, 6))
    right = 0.7 * left + r.normal(size=left.shape)
    w = r.normal(size=(4, 6))
    np.testing.assert_allclose(
        repeats(moments(left, right), w), second.repeats((left, right), w), atol=1e-12
    )
    x = np.arange(10.0)
    for slope in (0.7, 0.9, 1.2):
        np.testing.assert_allclose(
            observed_slope(x, 2 + slope * x), second.slope(x, 2 + slope * x)
        )
    for target in (-1.0, 2.0, 4.0):
        raw = np.array([0.0, 1.0, 2.0, 2.0, 3.0])
        a = distribution(raw, target)
        b = second.rank_rows(raw, target)
        assert a["position"] == b["position"]
        for name in ("low", "median", "high", "trainedPercentile"):
            np.testing.assert_allclose(a[name], b[name], atol=1e-12, rtol=0)
        for slope in (0.89, 0.90, 1.0):
            for frac in (0.4, 0.5):
                assert decide(slope, a["position"], frac) == second.decision(
                    slope, b, frac
                )
    halves = np.stack([left, right])
    halves[:, 0] = 0
    cov = np.diag(np.arange(1.0, 7.0))
    groups = [np.array([0, 1]), np.array([2, 3])]
    a, b = leaders(halves, cov, w, groups), second.winners(halves, cov, w, groups)
    np.testing.assert_allclose(a, b)
    np.testing.assert_allclose(a[:, 0], 0.5)
    weights = r.integers(1, 4, size=(3, 25))
    np.testing.assert_allclose(statistic(a, weights), second.highest(b, weights))


def test_independent_topic_tables_with_known_slope(tmp_path):
    from day_cpu import differences
    from day_topic_results import first
    from rapid_highest_need import TAGS

    gen = np.random.default_rng(173)
    n, dim = 23, 12
    weight = gen.normal(size=(len(TAGS), dim))
    offsets = gen.normal(size=n)
    x = gen.normal(size=(n, dim))
    y = x + gen.normal(size=x.shape)
    openings = np.vstack([x, y])
    scores = openings @ weight.T
    p = {
        "datedCount": 2 * n,
        "datedSum": openings.sum(0),
        "datedGram": openings.T @ openings,
        "date0": x,
        "date1": y,
        "worry0": x,
        "worry1": y,
        "tagSum": scores.sum(0),
        "tagSumSquares": np.square(scores).sum(0),
        "projection": 1.2 * offsets + 2,
    }
    panels = {k: p for k in ("100", "30", "300")}
    args = (
        tmp_path,
        lambda: None,
        {"openingOccurrences": 2 * n},
        panels,
        dict.fromkeys(panels, None),
        offsets,
        weight,
        0.05,
        7,
    )
    a = first(*args)
    b = second.rebuild(*args)
    assert differences(a, b) == []
    assert abs(a["settings"]["100"]["survivorSlope"] - 1.2) < 1e-10
    with np.load(tmp_path / "rot-b-0000.npz", allow_pickle=False) as saved:
        restored = second.rebuild(*args, saved_blocks={0: saved["rows"]})
    assert restored == b


def test_streaming_writer_draws_preserve_registered_order():
    n = 37
    p = np.full(n, 1 / n)
    original = np.random.default_rng(23).multinomial(n, p, size=2000)
    rng = np.random.default_rng(23)
    streamed = np.concatenate([rng.multinomial(n, p, size=50) for _ in range(40)])
    np.testing.assert_array_equal(original, streamed)
