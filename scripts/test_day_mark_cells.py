import numpy as np
from day_cpu import differences
from day_mark_cells import measure, samples
from day_mark_cells_check import compare
from day_mark_cells_check import measure as independent


def fixture():
    rng = np.random.default_rng(57)
    n = 240
    tags = np.eye(6)[:2]
    x = rng.normal(size=(n, 6))
    marks = np.resize(np.arange(8), n)
    x[:, 2] += (marks == 0) * 2
    d = {
        "x": x,
        "tags": tags,
        "channels": np.eye(6)[[2, 3, 0]],
        "names": ["PRIDE", "SADNESS", "FEAR"],
        "writer": np.arange(n) % 15,
        "word": np.arange(n) % 7,
        "mark": np.column_stack((marks, np.arange(n) % 3)),
        "draws": rng.integers(0, 15, (199, 15)),
    }
    d["mark"][0, :] = -1
    return d


def test_planted_key_and_span_removed_control():
    d = fixture()
    mask = d["mark"][:, 0] >= 0
    a = samples(d, mask, False, lambda: None)
    b = compare(d, mask, False, lambda: None)
    np.testing.assert_allclose(a, b, atol=1e-11, equal_nan=True)
    assert a[0, 0, 0] > 1
    assert np.isnan(a[:, :, 2]).all()
    y = d["x"][mask, 2].copy()
    for w in np.unique(d["word"]):
        which = d["word"][mask] == w
        y[which] -= y[which].mean()
    first = d["mark"][mask, 0] == 0
    np.testing.assert_allclose(
        a[0, 0, 0], (y[first].mean() - y[~first].mean()) / y.std()
    )


def test_full_tables_reliability_and_loss_condition():
    d = fixture()
    for view, tier, loss in (
        (True, "usable", "usable"),
        (False, "descriptive", "unused"),
    ):
        a, b = [fn(d, view, tier, loss, lambda: None) for fn in (measure, independent)]
        assert differences(a, b) == []
        assert a["valid"] == 239
        assert ("SADNESS/belonging-minus-others-on-loss" in a["contrasts"]) == (
            loss == "usable"
        )
        if tier == "descriptive":
            assert not any(v["keyed"] for v in a["cells"].values())
