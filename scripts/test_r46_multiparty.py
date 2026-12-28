import numpy as np
import pytest
import r46_multiparty as m


def test_switch_and_no_future_text():
    xy = [("a", "hello"), ("b", "you?")]
    assert list(m.triples(xy + [("a", "")])) == [(("hello", "you?"), 0)]
    assert (
        list(m.triples(xy + [("c", None)]))
        == list(m.triples(xy + [("c", "later")]))
        == [(("hello", "you?"), 1)]
    )
    assert not list(m.triples(xy + [(None, ""), ("c", "later")]))
    assert not list(m.triples(xy + [("b", "more")]))
    assert not list(m.triples([("x", "one"), ("x", "two"), ("y", "three")]))
    assert (
        m.clean("@" + "person https://example.com " + "a" * 32)
        == "[reference] [reference] [reference]"
    )


def test_link_and_identity():
    g = {
        "player_tokens": ["X", "x", "Y", "Y", "Z"],
        "Dialogue": [
            {"speaker": u, "roster_link": u != "Z", "utterance": "text"} for u in "XxYZ"
        ],
    }
    assert [k for k, _ in m.game_turns(g)] == ["X", "x", None, None]
    e = [
        {"turn_no": i, "speaker": u, "text": t}
        for i, u, t in [
            (1, "A", "go"),
            (1, "A", "on"),
            (2, "A", "which"),
            (2, "B", "way"),
            (3, "C", "now"),
        ]
    ]
    assert m.stac_turns({"edus": e}) == [
        ("A", "go on"),
        (None, "which way"),
        ("C", "now"),
    ]
    with pytest.raises(AssertionError):
        m.stac_turns({"edus": e[::-1]})


def test_game_boundary():
    turns = [("x", "x"), ("y", "y"), ("z", "z")]
    d = [
        ("a", None, turns),
        ("b", None, turns[:2]),
        ("b", None, turns[2:]),
        ("a", None, turns),
    ]
    rows, _, g, f, n, total = m.collect("C4", d)
    assert total == 2 and n == 2 and len(rows) == 2 and g[0] == g[1] and f[0] == f[1]
    with pytest.raises(ValueError):
        m.admissible("B5", np.arange(2), g, np.arange(2))
    assert not m.admissible("C4", np.ones(2), g, f)


@pytest.mark.parametrize("key", ["B5", "C4"])
def test_held_labels_and_signal(key):
    g = np.repeat(np.arange(60), 4)
    f = g % (3 if key == "B5" else 5)
    y = np.tile([0, 0, 1, 1], 60)
    flat = np.zeros((len(y), 1))
    x = [flat, flat, np.column_stack([flat, y])]
    held = f == 2
    target = held if key == "B5" else np.ones_like(held)
    p = m.fit(key, x, y, g, f, lambda: None)
    z = m.fit(key, x, y ^ held, g, f, lambda: None)
    assert np.array_equal(p[held[target]], z[held[target]])
    r = m.summarize(key, y[target], g[target], p)
    assert r["gain"][1] > 0.5 and r["loss"][0] == r["loss"][1]


def test_game_weighting():
    g = np.repeat(np.arange(11), [90] + [1] * 10)
    pred = np.zeros((len(g), 3))
    pred[g == 0, 2] = 2
    obj = m.summarize("C4", np.ones(len(g)), g, pred)
    assert obj["gain"][0] == pytest.approx((np.log(2) - np.log1p(np.exp(-2))) / 11)
    assert len(m.required("B5")) == 6
    assert m.required("C4") == {"linguistic_dialogues.jsonl.gz"}
