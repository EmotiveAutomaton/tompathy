import numpy as np
from day_cpu import differences
from day_loss_need import leading, table
from day_loss_need_check import table as independent


def test_tie_boundary_and_two_loss_comparisons():
    assert list(leading(np.array([[0.25, 0.0], [0.249, 0.0], [0.0, 0.0]]))) == [0, 2, 2]
    r = np.random.default_rng(2)
    who = np.repeat(np.arange(60), 8)
    x = r.normal(size=(len(who), 23))
    d = {
        "x": x,
        "who": who,
        "word": np.tile([0, 1], len(who) // 2),
        "tags": np.eye(23)[:19],
        "sad": np.eye(23)[-1],
        "plain": 1 / (1 + np.exp(-x[:, -1])),
        "intensity": np.where(x[:, 0] > 1, np.nan, 3.0 + np.sign(x[:, 1])),
        "draws": r.integers(0, 60, size=(40, 60)),
    }
    a = table(d, lambda: None)
    assert differences(a, independent(d, lambda: None)) == []
    assert sum(a["leaders"].values()) == len(who)
    assert (
        a["outcomes"]["intensity"]["validReports"] == np.isfinite(d["intensity"]).sum()
    )
    d["sad"] = d["tags"][0]
    for fn in (table, independent):
        assert all(
            v["difference"] is None
            for v in fn(d, lambda: None)["outcomes"]["perpendicular"]["groups"].values()
        )
