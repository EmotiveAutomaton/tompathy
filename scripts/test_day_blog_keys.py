import numpy as np
from day_blog_keys import calculate
from day_blog_keys_check import independent
from day_cpu import differences
from scipy.special import expit
from tompathy_engine.packs.trigger import TAGS


def test_within_author_association_reverses_between_author_signal():
    rng = np.random.default_rng(47)
    who = np.repeat(np.arange(22), 5)
    raw = rng.normal(0, 0.15, (len(who), 19))
    within = raw[:, TAGS.index("curiosity")].copy()
    between = who / 5
    raw[:, TAGS.index("curiosity")] += between
    channel = (between - within) / 6
    assert np.corrcoef(raw[:, TAGS.index("curiosity")], channel)[0, 1] > 0.9
    occ = np.r_[np.arange(len(who)), 0, len(who) - 1]
    people = np.r_[who, 0, 21]
    d = {
        "writer": people,
        "occurrences": occ,
        "probabilities": expit(raw),
        "channel": channel[:, None],
        "draws": rng.integers(0, 22, (59, 22)),
    }
    a = calculate(d, ["channel"], lambda: None)
    b = independent(d, ["channel"], lambda: None)
    assert differences(a, b) == []
    assert a["channel/N1"]["r"] < -0.99999
    assert a["channel/N1"]["validDraws"] == 59
