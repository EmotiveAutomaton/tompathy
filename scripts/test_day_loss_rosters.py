import numpy as np
import pytest
from day_cpu import differences
from day_loss_marks import subset, verdict
from day_loss_need import table as first
from day_loss_need_check import table as second
from day_loss_rosters import align, sentence_state


def test_invalid_mixed_and_missing_reports_stay_distinct():
    state = sentence_state(
        np.array([2, 0, 1, 2, 0]), np.array([2, -1, -1, -1, 0]), np.array([2, 1, 2])
    )
    np.testing.assert_array_equal(state, [0, -1, 1])
    np.testing.assert_array_equal(
        align(
            ["c", "absent", "a", "b"],
            np.array(["sad", "x", "joy", "fear"]),
            ["a", "b", "c"],
            ["joy", "fear", "sad"],
            state,
        ),
        [1, -2, 0, -1],
    )


def test_bad_counts_words_or_duplicate_id_rejected():
    with pytest.raises(ValueError, match="counts"):
        sentence_state(np.array([0]), np.array([2]), np.array([2]))
    with pytest.raises(ValueError, match="words"):
        align(["a"], np.array(["sad"]), ["a"], ["joy"], [1])
    with pytest.raises(ValueError, match="key"):
        align(["a", "a"], np.array(["sad", "joy"]), ["a"], ["sad"], [1])


def test_marked_group_comparison_keeps_writers_and_zero_span_control():
    rng = np.random.default_rng(23)
    leaders = np.tile(np.arange(7), 40)
    x = rng.normal(size=(280, 22))
    x[leaders == 2, -1] += 2
    head = np.eye(22)[-1]
    d = {
        "x": x,
        "tags": np.eye(22)[:19],
        "sad": head,
        "plain": x[:, -1],
        "intensity": np.rint(np.clip(2 + x[:, -1], 1, 5)),
        "who": np.arange(280) // 2,
        "word": np.arange(280) % 2,
    }
    args, _ = subset(d, np.ones(280, dtype=bool), leaders, "known")
    args["draws"] = args["draws"][:100]
    a, b = (fn(args, lambda: None) for fn in (first, second))
    assert not differences(a, b)
    assert verdict(a["outcomes"]["perpendicular"]["groups"]) == "Belonging leads."
    args["sad"] = np.eye(22)[0]
    for fn in (first, second):
        cells = fn(args, lambda: None)["outcomes"]["perpendicular"]["groups"]
        assert all(cell["difference"] is None for cell in cells.values())
        assert verdict(cells).startswith("Undecided")
