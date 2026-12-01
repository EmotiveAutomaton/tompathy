import numpy as np
from scipy.special import expit
from w39_anxiety_loss import outside_tags
from w39_key_events import intercept
from w39_key_timing import unanimous
from w39_pride_skill import fit_both
from w39_standing_observed import centered_speakers


def test_timing():
    assert unanimous(
        np.repeat(np.arange(4), 2), np.array([2, 3, 0, 1, 0, -1, 1, 1]), np.full(4, 2)
    ).tolist() == [2, -1, -1, 1]


def test_projection():
    rng = np.random.default_rng(13)
    w, tags, x = (
        rng.normal(size=(3, 7)),
        rng.normal(size=(2, 7)),
        rng.normal(size=(25, 7)),
    )
    q = np.linalg.qr(rng.normal(size=(7, 7)))[0]
    assert np.allclose(outside_tags(w, tags) @ q, outside_tags(w @ q, tags @ q))
    assert np.isclose(intercept(x, w[0], expit(x @ w[0] + 0.3)), 0.3)


def test_other_speakers_only():
    s = np.array([0, 0, 1, 2, 2, 1, 0])
    c = np.array([0, 0, 0, 1, 1, 1, 2])
    y = np.arange(7.0)[:, None]
    out, n = centered_speakers(y, s, c)
    assert n.tolist() == [2, 2, 2]
    for k in range(3):
        vals = []
        for i in np.flatnonzero(s == k):
            others = (c == c[i]) & (s != k)
            if others.any():
                vals.append(y[i] - y[others].mean(axis=0))
        assert np.allclose(out[k], np.mean(vals, axis=0))


def test_item_clusters():
    rng = np.random.default_rng(23)
    item = np.repeat(np.arange(8), 4)
    x = np.column_stack(
        (
            np.ones(len(item)),
            rng.normal(size=len(item)),
            np.repeat(rng.normal(size=8), 4),
        )
    )
    coef = np.array([1.5, -0.8, 0.4])
    out = fit_both(x, x @ coef, item, rng.integers(8, size=(50, 8)), lambda: None)
    assert out["usableDraws"] == 50
    for k in ("coefficients", "lower", "upper"):
        assert np.allclose(out[k], coef)
