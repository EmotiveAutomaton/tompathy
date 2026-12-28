"""Constructed checks for the four matched comparisons."""

import numpy as np
import pytest
import r46_training as t


def panel():
    y = np.ones((10, 3))
    ids = np.array([0, 2, 4, 6, 8])
    return y, ids, t.draws(len(y), ids, 80)


def test_fit_and_identical_predictions():
    y, i, w = panel()
    r = t.compare(y, y, 0 * y[i], i, y, y[i], w)
    assert r["fit"] == [1, 1, 1] and r["roster"] == r["scale"] == [0] * 3
    r = t.compare(y, y, y[i], i, y, y[i], w)
    assert all(r[k] == [0] * 3 for k in ("roster", "fit", "scale", "total"))


def test_roster_and_strata():
    y, i, w = panel()
    p = y.copy()
    p[i] = 0
    r = t.compare(y, p, p[i], i, y, y[i], w)
    assert r["roster"] == [0.5] * 3 and r["fit"] == r["scale"] == [0] * 3
    assert (w[0].sum(1) == 10).all() and (w[1].sum(1) == 5).all()
    assert np.array_equal(w[1], w[0][:, i])


def test_change_of_scale():
    y, i, w = panel()
    p = y.copy()
    p[:, 0] = 0
    s = y[i].copy()
    s[:, 0] = 2
    r = t.compare(y, p, p[i], i, y, s, w)
    assert r["scale"][0] == pytest.approx(2 / 3 - 8 / 9)
    assert r["scale"] == r["total"] and r["fit"] == [0] * 3


def test_parent_alignment():
    y, i, _ = panel()
    f = np.arange(10) % 5
    v = {"main": (np.arange(10), y, f), "isolated": (i, y[i], f[i])}
    assert np.array_equal(t.match(v), i)
    for triple in ((i[::-1], y[i], f[i]), (i, 2 * y[i], f[i]), (i, y[i], f[i] + 1)):
        with pytest.raises(ValueError):
            t.match(dict(v, isolated=triple))


def test_no_denominator():
    y, i, w = panel()
    assert t.compare(y * 0, y, y[i], i, y, y[i], w) is None
