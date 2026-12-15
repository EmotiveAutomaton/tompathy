"""Synthetic checks for the December 15 handoffs. No study source or model is opened."""

import json
from itertools import product

import numpy as np
import pytest
from w39_rate import prefix
from w39_week42_chat_transfer import replace_plain
from w39_week42_content_audit import decision
from w39_week42_masked_keys import channel_call
from w39_week42_reader_coverage import coverage, lengths
from w39_week42_rosters import prioritize_blogs
from w39_week42_second_votes import classify, contrast, share_bounds


def test_priority_keeps_only_the_actual_prefix():
    rows = [{"id": k} for k in "abcdefgh"]
    priority = {"b", "e", "h"}
    assert [x["id"] for x in prioritize_blogs(rows, priority, ["a", "b"])] == list(
        "abehcdfg"
    )
    with pytest.raises(ValueError):
        prioritize_blogs(rows, priority, ["b", "a"])


def test_protocol_cannot_cross_the_park_boundary(tmp_path):
    items = [{"id": str(i)} for i in range(3)]
    data = [
        dict(x, index=i, binding="old" if i < 2 else "new", seconds=1, values=None)
        for i, x in enumerate(items)
    ]
    f = tmp_path / "rows.jsonl"
    f.write_text("".join(json.dumps(x) + "\n" for x in data), encoding="utf8")
    assert prefix(f, items, "new", archived={"rows": 2, "protocolPin": "old"}) == (
        [1, 1, 1],
        0,
    )
    for size in (0, 1, 3):
        with pytest.raises(ValueError):
            prefix(f, items, "new", archived={"rows": size, "protocolPin": "old"})


def test_missing_side_bounds_match_every_binary_completion():
    marks = np.array(list(product([0.0, 1.0, np.nan], repeat=2)))
    selected = np.ones(len(marks), bool)
    for votes in (np.zeros(9), np.ones(9), np.arange(9) % 2):
        votes[1] = votes[3] = 1
        values = []
        for bits in product([0, 1], repeat=np.isnan(marks).sum()):
            filled = marks.copy()
            filled[np.isnan(filled)] = bits
            keep = filled[:, 0] != filled[:, 1]
            values.append(np.mean(filled[keep, 0] == votes[keep]))
        result = share_bounds(marks, votes, selected)
        assert (result["minimum"], result["maximum"]) == (min(values), max(values))


def test_contrast_uses_exclusive_marks_and_excludes_ties():
    finish = np.array([[1, 0], [0, 1], [1, 1], [1, 0], [1, 0]])
    votes = np.array([1, 0, 1, 0, np.nan])
    assert contrast(finish, 1 - finish, votes, np.isfinite(votes)) == {
        "pairs": 3,
        "finishWins": 2,
        "share": 2 / 3,
    }
    assert classify("met", 0.19, 0.413258) == "could not say"
    assert classify("met", 0.42, 0.413258) == "met"
    assert classify("void", 0.42, 0.413258) == "void"


def test_masked_agreement_veto_and_missing_head():
    cells = [
        {
            "source": s,
            "reader": r,
            "word": "met" if s == "stories" else "undecided",
            "call": "several",
        }
        for r in ("B", "W", "agreed")
        for s in ("events", "stories")
    ]
    assert channel_call(cells) == "several"
    cells[-1]["word"] = "missed"
    assert channel_call(cells) == "could not say"
    for cell in cells:
        cell.update(word="undecided", call="one as well")
    assert channel_call(cells) == "one key"
    assert channel_call(cells[1::2]) == "could not say"


def test_exchange_changes_only_training_pleasantness():
    original = np.array([[1, 2], [3, 4]])
    keys = {role: {"plain": original} for role in ("B", "W", "agreed")}
    replace_plain(keys, original[:, 1], np.array([11, 12]))
    assert all(p["plain"].tolist() == [[1, 11], [3, 12]] for p in keys.values())
    assert original.tolist() == [[1, 2], [3, 4]]
    with pytest.raises(ValueError):
        replace_plain(keys, original[:, 1], original[:, 0])


def test_length_coverage_and_direction_boundaries():
    sample = [
        {
            "text": "ASKER:\nquestion about this\nANSWER:\nword one\n\nASKER:\nwhy\nANSWER:\nword"
        }
    ]
    assert lengths(sample, True).tolist() == [3]
    data = coverage(
        np.array([True, False, False, True, True, True, False, False]),
        np.array([2, 4, 3, 4, 2, 2, 2, 2]),
        True,
    )
    assert [
        data[x] for x in ("longerMissing", "shorterMissing", "both", "neither")
    ] == [1] * 4
    assert decision(0.3, 0.05, 0.28, 0.06)["kept"]
    assert not decision(0.3, 0.05, 0.3, 0.06)["kept"]
    assert not decision(0.3, 0.05, 0.29, 0.05)["kept"]
