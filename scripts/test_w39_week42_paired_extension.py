"""Constructed cases only for the paired source extensions."""

import numpy as np
import pytest
from w39_week42_paired_extension import align, same_survey, saved


def test_align_two_independent_passes():
    values = np.array([[2, 4], [5, 6], [8, 9]])
    assert align([5, 2, 8], [2, 8, 5], values).tolist() == [[8, 9], [2, 4], [5, 6]]


def test_social_columns_apply_same_personal_mask_before_writer_average():
    from w39_week42_paired_extension import personal_columns

    plain = np.array([[2, 3], [999, 999], [4, 5], [8, 10]])
    mask = np.array([True, False, True, True])

    def average(x):
        assert len(x) == 3
        return [x[:2].mean(), x[2]]

    assert personal_columns(plain, mask, average).tolist() == [[3, 4], [8, 10]]


def test_equal_writer_weights_and_source_guard():
    from w39_week42_writer_weight import writer_mean

    expected = {"writerCandidates": 2, "writerTexts": 4, "writerHits": 3}
    args = (np.array([1, 1, 1, 0]), np.array([1, 1, 1, 3]), np.array([1, 3]))
    assert writer_mean(*args, expected) == 0.5
    with pytest.raises(ValueError, match="counts"):
        writer_mean(*args, {**expected, "writerHits": 1})


def test_personal_prompt_masks():
    from w39_week42_social_prompts import masks

    k = np.asarray(["cookie", "future", "yesterday", "past", "past"])
    parts = masks(k)
    for word in ("future", "yesterday", "past"):
        a, b = parts[word], parts["without-" + word]
        assert np.array_equal(a | b, k != "cookie")
        assert not (a & b).any()
    with pytest.raises(ValueError):
        masks(k[1:])


def test_disjoint_words_no_one_sided_writers():
    from w39_week42_repeat_audit import word_split

    words = np.array([str(i) for i in range(32)] * 2 + ["2"])
    people = np.array(["a"] * 32 + ["b"] * 32 + ["c"])
    ids, who, half = word_split(people, words, ["c", "b", "a"])
    assert ids == ["b", "a"] and who[-1] == half[-1] == -1
    assert len(set(words[half == 0])) == len(set(words[half == 1])) == 16
    assert not set(words[half == 0]) & set(words[half == 1])


def test_prompt_sensitivity_holds_the_same_writers_across_all_arms(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    import w39_week42_social_prompts as sp

    n = 304
    groups = np.repeat(np.arange(n), 4)
    kinds = np.tile(["past", "yesterday", "future", "cookie"], n)
    values = np.ones(n * 4)
    tone = {k: values.copy() for k in ("W", "B", "mean")}
    tone["B"][1] = np.nan  # Writer 0 lacks B on yesterday alone.
    target = np.ones((n, 2))
    target[1, 1] = np.nan  # Network additionally excludes writer 1.
    parent = "TP171-coso-comparisons"
    reg = {
        "parents": {},
        "panels": {
            "B": {
                "pairs": {
                    "frozen-" + k: {"result": {"counts": {"n": n}}}
                    for k in ("contact", "network")
                }
            }
        },
    }
    monkeypatch.setattr(sp, "source", lambda *args: reg)
    monkeypatch.setattr(sp, "require_pin", lambda *args: None)
    monkeypatch.setattr(
        sp.lane, "read", lambda path: {"parents": {parent: sp.PARENTS[parent]}}
    )
    monkeypatch.setattr(sp, "saved", lambda folder, name, pins, task, check: task())

    def measure(y, x, plain, *, group, score_names, **kwargs):
        first = 1 if score_names == ["contact"] else 2
        assert np.array_equal(group, np.arange(first, n))
        assert np.all(np.isfinite(plain))
        return len(group)

    result = sp.compare(
        tmp_path,
        lambda: None,
        SimpleNamespace(run=measure),
        kinds,
        np.arange(n),
        groups,
        values,
        tone,
        values,
        target,
        ["contact", "network"],
        {},
    )
    assert result["writers"]["contact"]["common"] == 303
    assert result["writers"]["network"]["common"] == 302
    assert sum(len(c) for p in result["panels"].values() for c in p.values()) == 36


def test_survey_round_trip_preserves_all_counts():
    live = {"sessionsPerMatchedPerson": {1: 1091, 2: 173}, "matchedPeople": 1264}
    old = {"sessionsPerMatchedPerson": {"1": 1091, "2": 173}, "matchedPeople": 1264}
    assert same_survey(live, old)
    assert not same_survey(live, dict(old, matchedPeople=1263))
    assert not same_survey(
        live, dict(old, sessionsPerMatchedPerson={"1": 1092, "2": 172})
    )


@pytest.mark.parametrize("keys", [[1, 2], [1, 1, 3], [1, 2, 4]])
def test_unmatched_or_duplicate_roster(keys):
    with pytest.raises(ValueError):
        align([3, 2, 1], keys, [1] * len(keys))


def test_resume_same_parent_only(tmp_path):
    def fail():
        pytest.fail("A saved comparison was repeated")

    def check():
        pass

    saved(tmp_path, "season/FEAR-B", {"id": "a"}, lambda: 8, check)
    assert saved(tmp_path, "season/FEAR-B", {"id": "a"}, fail, check) == 8
    with pytest.raises(ValueError):
        saved(tmp_path, "season/FEAR-B", {"id": "b"}, fail, check)


def test_panel_split_repeated_writers():
    from w39_week42_panel_checks import split

    people = np.array(["a", "a", "b", "c", "b", "d", "e"])
    keep = np.array([True] * 6 + [False])
    left, right = dict(split(people, keep)).values()
    assert np.array_equal(left | right, keep)
    assert not set(people[left]) & set(people[right])
    assert len(set(people[left])) == len(set(people[right])) == 2


def test_panel_shuffle_continuation(tmp_path, monkeypatch):
    import w39_week42_panel_checks as pc

    dest = tmp_path / "second.json"
    first = {
        "shuffles": {"n": 200, "adds": 15},
        "mean": {"adds": {}},
        "counts": {"n": 3, "m": 1, "n_folds": 5, "ridge": 1.0, "B": 2000},
    }
    pc.lane.write(dest, {"binding": {"p": 1}, "passes": [False] * 198})

    def draws(*args, **kwargs):
        assert kwargs["skip"] == 398 and kwargs["count"] == 2
        return [True, False]

    monkeypatch.setattr(pc, "adds_draws", draws)
    args = (first, [0, 1, 2], None, None, ["a", "a", "b"], None)
    out = pc.continue_adds(None, dest, {"p": 1}, *args)
    assert (out["combined"], out["total"], out["writers"]) == (16, 400, 2)
    with pytest.raises(ValueError, match="checkpoint"):
        pc.continue_adds(None, dest, {"p": 2}, *args)
    first["shuffles"]["adds"] = 21
    with pytest.raises(ValueError, match="Ineligible"):
        pc.continue_adds(None, dest, {"p": 1}, *args)
