import numpy as np
from day_order_math import draws
from day_story_timing import CLASSES, NAMES, compare, moments_a, moments_b


def test_story_timing_clears_report_offsets_and_position():
    rng = np.random.default_rng(18)
    lengths = np.array([8, 9, 11, 10, 8, 12])
    parent = np.repeat(np.arange(len(lengths)), lengths)
    place = np.concatenate([np.linspace(0, 1, n) for n in lengths])
    marks = rng.integers(len(CLASSES), size=len(parent))
    output = 7 * parent + 3 * place + (marks == 1) * 0.5 + (marks == 2) * 0.2
    data = marks, np.tile(output[:, None], (1, len(NAMES))), parent, np.arange(6) // 2, place
    for method in (moments_a, moments_b):
        table = compare(method, data, draws(3), lambda: None)
        for name, expected in (("aheadMinusNeither", 0.5), ("landedMinusNeither", 0.2), ("aheadMinusLanded", 0.3)):
            estimate = table[name]["outputs"]["FEAR"]
            assert np.isclose(estimate["value"], expected)
            assert np.allclose(estimate["interval"], expected)
