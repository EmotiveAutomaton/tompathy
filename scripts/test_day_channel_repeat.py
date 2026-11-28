import numpy as np
from day_channel_repeat import first, summarize
from day_channel_repeat_check import describe, rebuild
from day_cpu import differences
from rapid_worry_repeat import distribution


def test_repeat_rebuild_and_orientation(tmp_path):
    rng = np.random.default_rng(47)
    x = rng.normal(size=(58, 9))
    y = x * np.array([3, 1, 1, 0, 0, 0, 0, 0, 0]) + rng.normal(size=x.shape)
    w = np.eye(9)[:4]
    args = (tmp_path, lambda: None, x, y, w, 31, 39)
    a = summarize(*first(*args), list("ABCD"), distribution)
    b = describe(*rebuild(*args), list("ABCD"))
    assert differences(a, b) == []
    assert a["readings"]["A"]["r"] > 0.9
    assert a["readings"]["D"]["r"] < 0.4
