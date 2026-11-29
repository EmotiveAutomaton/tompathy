import numpy as np
from day_cpu import differences
from day_earned import compare
from day_earned_check import compare as independent
from day_land_standing_prefix import record


def test_own_and_seen_falls_and_earned_ordering():
    rng = np.random.default_rng(23)
    types = np.repeat(np.arange(5), 52)
    n = len(types)
    marks = np.column_stack(
        (
            np.where(types == 3, 0, 2),
            np.choose(types, [0, 0, 2, 1, 1]),
            np.where(types == 3, 0, 1),
            np.choose(types, [0, 1, 2, 2, 2]),
        )
    )
    words = np.full(n, "proud")
    writers = np.tile(np.arange(26), 10)
    desire = 2 * (types == 0) + (types == 1) + rng.normal(0, 0.02, n)
    raw = {
        "pride": desire,
        "shame": np.asarray(types == 3, float) + rng.normal(0, 0.1, n),
        "standingTags": np.tile(desire[:, None], (1, 6)),
        "competenceParts": rng.normal(size=(n, 3)),
    }
    raw["competenceParts"][0, 2] = np.nan
    cw = {
        "standing": "usable",
        "earned": "weak",
        "whose": "not used",
        "known": "usable",
    }
    data = (words, writers, marks, raw, cw, lambda: None)
    a, b = compare(*data), independent(*data)
    assert not differences(a, b)
    arm = a["all"]["unearned-minus-no-rise"]
    assert arm["CW"] == "weak" and arm["outcomes"]["PRIDE"]["difference"]["value"] > 0.9
    count = a["all"]["own-minus-others-fall"]["outcomes"]["SHAME"]
    assert count == {"left": 52, "right": 52, "writers": 26}
    assert (
        a["all"]["seen-minus-unseen-fall"]["outcomes"]["SHAME"]["difference"]["value"]
        > 0.9
    )
    assert a["proud"]["earned-minus-unearned"]["outcomes"]["Competence"]["left"] == 51
    result = record("TP74-chat-prefix", {"reports": 24850, "writers": 810}, a)
    assert result[4] == "Earned-rise evidence is descriptive."
