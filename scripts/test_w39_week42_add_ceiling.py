from w39_week42_add_ceiling import upper


def test_unavailable_margin_preserves_only_possible_passes():
    base = dict(call="unavailable", operatorVerdict="met", add={"est": 0.02})
    assert upper(base) == 1
    assert upper(dict(base, operatorVerdict="undecided")) == 0
    assert upper(dict(base, add={"est": -0.02})) == 0
    assert upper(dict(base, call="could not say")) == 0
    assert upper(dict(base, call="void")) == 1
