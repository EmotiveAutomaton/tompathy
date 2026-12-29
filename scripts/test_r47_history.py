"""Small invented paths only."""

import numpy as np
import pytest
import r47_history as study


def row(i, who, prefix, a="b", b="a"):
    def turn(p, c):
        return [p, p + "x", p + "y", p + "z", p + "u", "response_" + c]

    return [i, who] + turn(prefix, a) + turn(i + "next", b) + [""] * 12


def build(rows):
    return study.roster(rows, lambda: None)


def test_causal_preference():
    fields, z, _ = build([row("id", "who", "p")])
    assert z[0, 9] == -1 and fields[z[1, 9]] == "py"
    same, w, _ = build([row("id", "who", "p", b="c")])
    np.testing.assert_array_equal(np.delete(z, 8, axis=1), np.delete(w, 8, axis=1))
    assert fields == same
    _, w, _ = build([row("id", "who", "p", a="d")])
    assert fields[w[1, 9]] == "pu"
    assert w[0, 9] == -1


def test_shared_and_disjoint():
    _, z, n = build(
        [
            row("A", "s1", "topic"),
            row("B", "s2", "TOPIC"),
            row("C", "s2", "other"),
            row("D", "s3", "distinct"),
        ]
    )
    assert n["groups"] == 2 and n["largest"] == 3
    assert len(set(z[:6, 10])) == 1 and z[0, 10] != z[-1, 10]
    assert (z[1::2, 0] == z[::2, 0]).all()


def test_truncated_history():
    r = row("C", "s3", "three")
    r[10] = r[9]
    _, z, n = build([row("a", "s1", "one"), r, row("b", "s2", "two", a="")])
    assert n["paths"] == [2, 1, 0, 0] and z[-1, 10] == -1
    with pytest.raises(AssertionError):
        build([r, r])


def test_part_order(monkeypatch):
    monkeypatch.setattr(study, "PART", 3)
    x = ["xx", "y", "z", "q"]
    parts = list(study.chunks(x))
    assert parts == [(0, [1, 2, 0], ["y", "z", "xx"]), (1, [3], ["q"])]
