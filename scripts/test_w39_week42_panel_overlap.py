import pytest
from w39_week42_panel_overlap import overlap


def test_equal_valid_totals_can_mask_different_positions():
    a = dict(a=[None], b=[1], c=[3], d=[2], e=[None])
    b = dict(a=[2], b=[None], c=[3], d=[1], e=[None])
    assert overlap(a, b) == dict(both=2, firstOnly=1, secondOnly=1, neither=1, equalVectors=1)
    with pytest.raises(ValueError):
        overlap(a, dict(reversed(b.items())))
