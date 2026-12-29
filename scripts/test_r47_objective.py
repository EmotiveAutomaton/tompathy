import numpy as np
import r47_objective as o
from r47_inquiry import ROWS, Problem


def test_prompt_hides_options():
    a = Problem(
        ("earlier sentence", "known clue"),
        ("secret answer",),
        (("A", "first"), ("B", "")),
    )
    b = Problem(a.context, ("different",), a.definitions)
    assert o.render(a) == o.render(b) == "earlier sentence\nknown clue\nA = first\nB = "


def test_group_offsets_and_exclusion():
    names = list(ROWS) + [
        "math",
        "code",
        "actions",
        "data2text",
        "data2text",
        "database",
    ]
    groups = [0, 1, 2, 3, 0, 0, 1, 2, 3, 4]
    ref = np.array([-1.0, -2.0, -1.0])
    r = o.samples(np.arange(len(names)), names, groups, ref, np.array([0, 1, 0]))
    assert len(r) == 7
    for k in [*ROWS, "Lost"]:
        x, y, g = r[k]
        assert not set(g[y == 1]) & set(g[y == 0])
        assert np.array_equal(x[y == 0], ref)
        assert g[-3] == g[-1]
    assert r["Lost"][2][0] == r["Lost"][2][1]
    assert r["Lost-internal"][0].tolist() == [4, 5, 7, 8, 9]
    assert r["Lost-actions"][0].tolist() == [6, 7, 8]
