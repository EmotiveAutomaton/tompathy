import numpy as np
from w39_leg40_standing import reading
from w39_standing_observed import centered_speakers


def test_tag_rotation_after_speaker_adjustment_matches_message_level_calculation():
    rng = np.random.default_rng(23)
    x, w = rng.normal(size=(80, 7)), rng.normal(size=(4, 7))
    who, group = np.tile(np.arange(8), 10), np.repeat(np.arange(10), 8)
    logits = x @ w.T
    standardized = ((logits - logits.mean(0)) / logits.std(0)).mean(1)
    direct, counts = centered_speakers(standardized[:, None], who, group)
    vectors, same_counts = centered_speakers(x, who, group)
    np.testing.assert_array_equal(counts, same_counts)
    expected = vectors @ reading(np.cov(x, rowvar=False, bias=True), w)
    np.testing.assert_allclose(expected, direct[:, 0], atol=1e-12, rtol=1e-12)
