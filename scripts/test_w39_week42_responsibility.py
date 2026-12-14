import numpy as np
from w39_week42_responsibility import regression


def test_refits_feeling_intercepts_with_writer_multiplicity():
    rng = np.random.default_rng(13)
    writer = np.repeat(np.arange(20), 4)
    label = np.tile(np.arange(4), 20)
    x = rng.normal(size=(80, 3))
    y = rng.normal(size=80) + label
    draws = rng.integers(0, 20, (45, 20))
    actual = regression(x, y, label, writer, draws, lambda: None)
    mat = np.column_stack([x, np.eye(4)[label]])
    for a, draw in zip(actual, np.vstack([np.arange(20), draws]), strict=True):
        ix = np.repeat(np.arange(80), np.bincount(draw, minlength=20)[writer])
        np.testing.assert_allclose(
            a, np.linalg.lstsq(mat[ix], y[ix], rcond=None)[0][:3]
        )
