import numpy as np
from r47_laugh import clocks, control
from r47_switch import predictive


def test_state_reset():
    ll = np.array([[10.0, 0.0], [10.0, 0.0], [10.0, 0.0]])
    v = predictive(ll, np.array([True, False, True]), 0.9)
    assert v[1] > v[0] and v[0] == v[2]
    assert np.ptp(predictive(ll, [True, False, False], 0)) == 0


def test_intervals():
    def events(x):
        return list(clocks(b'{"start":1,"end":2,"transcript":"haha, why?"}', x))

    assert events([(2.75, 4.0)])[0][-3:] == [0.75, 0.0, 1.0]
    assert events([(1.5, 3.0)])[0][-3:] == [-0.5, 1.0, 0.0]
    assert events([(1.0, 2.0)]) == [None]
    assert events([(2.0, 3.0)])[0][0] == 1
    assert events([]) == [None]


def test_fixture():
    # Unregistered fixture index outside the scientific seed bank.
    assert all(np.isfinite(control(9001, b)).all() for b in [True, False])
