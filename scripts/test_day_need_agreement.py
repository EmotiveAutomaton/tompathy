import numpy as np
from day_need_agreement import calculate
from day_need_agreement_check import verify


def test_nominal_kappa_with_writer_clusters_and_constant_field():
    a = np.array([0, 0, 0, 1, 1, 1, 1, 0] * 3)
    b = np.array([0, 0, 1, 1, 1, 1, 1, 0] * 3)
    who = np.repeat(np.arange(12), 2)
    for left, right, kappa in ((a, b, 0.75), (a, a, 1.0), (a * 0, b * 0, None)):
        x = calculate(left, right, who, 2, lambda: None)
        y = verify(left, right, who, 2, lambda: None)
        assert x["confusion"] == y["confusion"] and x["tier"] == y["tier"]
        if kappa is None:
            assert (
                x["kappa"]
                == y["kappa"]
                == {"value": None, "interval": None, "validDraws": 0}
            )
        else:
            np.testing.assert_allclose(
                [x["kappa"]["value"], y["kappa"]["value"]], kappa
            )
            np.testing.assert_allclose(x["kappa"]["interval"], y["kappa"]["interval"])
