import numpy as np
from scipy.stats import rankdata
from w39_week42_pleasantness import correlations
from w39_week42_pleasantness_within import contrasts


def test_within_weights_resampled_counts():
    x={str(i):np.full(4,i/10) for i in range(7)}
    x["all"]=np.full(4,.6)
    w={str(i):np.array([1,1,1,1]) for i in range(7)}
    w["0"][0]=8
    w["all"]=sum(w.values())
    got=contrasts(x,w)
    np.testing.assert_allclose([got["within"]["est"],got["within"]["lo"],got["difference"]["est"]],[.15,.3,.45])


def test_partial_ranks_match_explicit_repeated_rows():
    rng = np.random.default_rng(13)
    g = np.repeat(np.arange(20), 4)
    x = rng.integers(1, 6, (len(g), 4))
    draws = np.vstack([np.ones(20), rng.multinomial(20, np.full(20, 0.05), size=35)])
    raw, partial = correlations(x, g, draws, lambda: None)
    a = []
    b = []
    for d in draws.astype(int):
        z = rankdata(np.repeat(x, d[g], axis=0), axis=0)
        cov = np.column_stack([np.ones(len(z)), z[:, 2:]])
        residual = z[:, :2] - cov @ np.linalg.lstsq(cov, z[:, :2], rcond=None)[0]
        a.append(np.corrcoef(z[:, :2].T)[0, 1])
        b.append(np.corrcoef(residual.T)[0, 1])
    for observed, expected in ((raw, a), (partial, b)):
        np.testing.assert_allclose(
            [observed["est"], observed["lo"], observed["hi"]],
            np.r_[expected[0], np.quantile(expected[1:], [0.025, 0.975])],
        )
    x[:, 2] = x[:, 0]
    assert correlations(x, g, draws, lambda: None)[1]["est"] is None
