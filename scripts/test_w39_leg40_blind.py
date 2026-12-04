"""Regression checks for the supplementary G36 table transcription."""

from day_need import NEEDS
from w39_cards import CHANNELS
from w39_leg40_blind import parse


def test_separate_direction_column_applies_to_each_named_need():
    table = ["| Channel | Needs | Direction | Timing |"]
    for i, channel in enumerate(CHANNELS):
        sign = "up" if i % 2 else "down"
        table.append(f"| {channel} | competence, respect | {sign} | ahead |")
    profiles, issues = parse("\n".join(table))
    assert not issues
    for i, channel in enumerate(CHANNELS):
        sign = "up" if i % 2 else "down"
        assert {tuple(cell) for cell in profiles[channel]} == {
            ("need", list(NEEDS).index("competence"), sign),
            ("need", list(NEEDS).index("respect"), sign),
            ("timing", "ahead"),
        }


def test_ambiguous_direction_stays_unscored():
    table = ["| Channel | Up | Down | Timing |"]
    for channel in CHANNELS:
        table.append(f"| {channel} | respect | respect | neither |")
    profiles, issues = parse("\n".join(table))
    assert all(cells == [] for cells in profiles.values())
    assert len(issues) == len(CHANNELS)
