"""Small synthetic checks only. No bank or source input."""

import numpy as np
import r47_cone as cone
from r47_voice import white


def test_dual_projection():
    r = np.random.default_rng(1001)
    a = r.normal(size=(90, 12))
    b = r.normal(size=(90, 7))
    train = np.arange(90) < 60
    x, h = a[train], b[train]
    penalty = 12 * np.mean(np.square(h).sum(1)) / 6912
    residual = a - b @ np.linalg.solve(h.T @ h + penalty * np.eye(h.shape[1]), h.T @ x)
    a0, a1 = white(residual[train], residual[~train])
    expect = np.vstack([a0, a1])
    got, _ = cone.project(a @ a.T, b @ b.T, train, limit=12)
    np.testing.assert_allclose(got @ got.T, expect @ expect.T, atol=1e-8)
    a[~train] *= 10
    changed, _ = cone.project(a @ a.T, b @ b.T, train, limit=12)
    np.testing.assert_allclose(
        got[train] @ got[train].T, changed[train] @ changed[train].T, atol=1e-8
    )


def test_angular_density():
    # The uniform directional reference must integrate to one for all radii.
    theta = np.arange(20000) * (2 * np.pi / 20000)
    x = np.column_stack((np.cos(theta), np.sin(theta)))
    model = cone.fit(x[:8000:4], 8, 19)
    for radius in (0.3, 1.0, 1.8):
        out = cone.score(x * radius, model)
        np.testing.assert_allclose(np.mean(np.exp(out), axis=0), 1.0, atol=1e-7)
