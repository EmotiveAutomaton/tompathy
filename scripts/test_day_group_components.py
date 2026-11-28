import numpy as np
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
