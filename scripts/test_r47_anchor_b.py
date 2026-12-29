import numpy as np
import r47_anchor_b as a


def check():
    pass


def test_anchor_rules():
    assert a.authority("My boss refuses permission") == 1
    assert a.authority("My friend overlooked my privacy") == 0
    assert np.isnan(a.authority("My friend and my boss set boundaries"))
    assert np.isnan(a.authority("My boss is new"))
    assert a.checkable("Who invented this?") == 1
    assert a.checkable("Who is the best?") == 0
    assert np.isnan(a.checkable("Should I calculate a total?"))
    assert np.isnan(a.checkable("Tell me more"))


def test_positive_by_session_with_missing_values():
    x = np.tile([0.0, 0.5, 0.9], 20)
    y = np.tile([0.0, 1.0, np.nan], 20)
    g = np.repeat(np.arange(20), 3)
    out = a.estimate(x, y, g, "fixture", check, True)
    assert out["rows"] == 40 and out["groups"] == 20 and np.allclose(out["stat"], 0.5)
    assert np.allclose(a.estimate(x, y, g, "fixture", check)["stat"], 1.0)


def test_direction_and_support():
    x = np.tile([1.0, 0.0], 20)
    y = 1.0 - x
    g = np.repeat(np.arange(20), 2)
    assert np.allclose(a.estimate(x, y, g, "fixture", check)["stat"], -1)
    assert "held" in a.estimate(x[:20], y[:20], g[:20], "fixture", check)
    assert "held" in a.estimate(x, y, np.arange(40), "fixture", check, True)
