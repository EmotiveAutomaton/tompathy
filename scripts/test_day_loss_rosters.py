import numpy as np
import pytest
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
