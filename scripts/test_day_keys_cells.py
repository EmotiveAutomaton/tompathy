import numpy as np
from day_cpu import differences
from day_keys_cells import calculate, summarize
from day_keys_cells_check import independent, table


def test_rotated_span_removed_and_paired_savings_interval(tmp_path):
    rng = np.random.default_rng(116)
    who = np.repeat(np.arange(24), 8)
    word = rng.integers(0, 6, len(who))
    x = rng.normal(size=(len(who), 24)) + np.eye(24)[word] * 7
    tags = np.eye(24)[:19]
    channels = np.stack((tags[5], np.eye(24)[20]))
    d = {
        "x": x,
        "word": word,
        "writer": who,
        "draws": rng.integers(0, 24, (55, 24)),
        "tagHeads": tags,
        "channelHeads": channels,
        "channelOutputs": 1.0 / (1.0 + np.exp(-(x @ channels.T))),
    }
    args = (tmp_path, "fixture", d, lambda: None, 9)
    a = calculate(*args)
    b = independent(*args)
    out = summarize(a, ["same", "other"])
    assert differences(out, table(b, ["same", "other"])) == []
    assert out["perpendicular/same/N1"]["r"] is None
    # This tag is collinear on the linear scale; its probability saturates.
    scores = d["channelOutputs"][:, 0].copy()
    tag = x @ tags[5]
    for label in np.unique(word):
        take = word == label
        scores[take] -= scores[take].mean()
        tag[take] -= tag[take].mean()
    np.testing.assert_allclose(
        out["plain/same/N1"]["r"], np.corrcoef(scores, tag)[0, 1]
    )
    np.testing.assert_allclose(a[1][:, -1], a[1][:, -3] - a[1][:, -2])
