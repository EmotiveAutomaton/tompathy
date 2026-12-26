"""Synthetic checks for the human outcome models. No corpus or generator access."""

import json
from collections import Counter

import numpy as np
import pytest
import word_table_lane as lane
from r46_lock import seed
from r46_natural import CURRENT, PRODUCER, design, signature
from r46_naturalproof import features, verify_target
from r46_targets import cohort, first_response, transitions
from r46_utility import description, fit_targets, fixture, nested, predict


def check():
    pass


def test_signatures_are_producer_and_order_specific():
    texts = ["first", "second"]
    assert signature(texts, CURRENT) != signature(texts, PRODUCER)
    assert signature(texts, PRODUCER) != signature(texts[::-1], PRODUCER)


def test_reused_and_incremental_inputs_match_and_targets_remain_blind(tmp_path):
    import hashlib

    folder = tmp_path / "natural" / "test"
    folder.mkdir(parents=True)
    old = tmp_path / "glass" / "test"
    old.mkdir(parents=True)
    rng = np.random.default_rng(320)
    base = rng.normal(size=(32, 384))
    base /= np.linalg.norm(base, axis=1, keepdims=True)
    doc = folder / "inputs.npz"
    np.savez(old / "inputs.npz", base=base[:14])
    np.savez(
        doc,
        base=base,
        origin=np.r_[np.arange(14), np.full(18, -1)],
        lengths=np.ones((50, 2)),
        indices=rng.integers(32, size=(50, 2)),
    )
    fresh = folder / "base-000000.npz"
    np.savez(fresh, signature="test", x=base[14:])
    meta = {
        "inputs": lane.pin(doc),
        "previous": lane.pin(old / "inputs.npz"),
        "chunks": hashlib.sha256(lane.pin(fresh).encode()).hexdigest(),
        "fresh": 18,
        "unique": 32,
        "signature": "test",
    }
    x = features(tmp_path, "test", meta)
    y = rng.normal(size=(len(x), 2))
    y[:3, 0] = np.nan
    y[:, 1] = np.nan
    rows = fit_targets(
        x,
        y,
        np.arange(len(x)),
        ["test", "absent"],
        "test",
        {"0" * 64: 0, "1" * 64: 20},
        folder,
        check,
    )
    assert "held" in rows["absent"]
    verify_target(x, folder / "test.npz", rows["test"], "test/test")
    with np.load(folder / "test.npz", allow_pickle=False) as z:
        assert z["ids"].tolist() == ["1" * 64] and z["weights"].shape == (5, 771, 2)
    with pytest.raises(AssertionError):
        features(tmp_path, "test", {**meta, "chunks": "0" * 64})


def test_controls_and_protected_validation():
    guards = fixture(check)
    assert guards["equalForecasts"] and guards["heldTargetInvariant"]
    rng = np.random.default_rng(173)
    x = rng.normal(size=(100, 12))
    y = rng.normal(size=100)
    groups = np.arange(100) // 2
    fold = groups % 5
    a = nested(x, y, groups, fold, 6, check)
    for i in range(5):
        np.testing.assert_allclose(
            predict(x[fold == i], a["weights"][i]), a["predictions"][fold == i]
        )
        assert not a["weights"][i, 7:, 0].any()
    with pytest.raises(AssertionError):
        nested(x, y, groups, np.arange(100) % 5, 6, check)


def test_first_eligible_answer_only_and_no_followup_input():
    log = json.dumps(
        [
            {"type": t, "content": s}
            for t, s in [
                ("assistant_response", "preamble"),
                ("user_submit", "prompt"),
                ("assistant_response", "answer"),
                ("user_submit", "reaction"),
                ("assistant_response", "future"),
            ]
        ]
    )
    assert first_response(log) == ("prompt", "answer")
    assert first_response("[]") == ("", "")
    turns = {
        2: ("client", "opening", Counter(change=1)),
        3: ("therapist", "reply", Counter()),
        4: ("client", "later", Counter(change=1, sustain=2, neutral=1)),
    }
    rows = list(transitions("sample", turns))
    assert len(rows) == 1 and rows[0][:3] == ("opening", "reply", (-0.25,))
    turns[3] = ("client", "no reply", Counter(change=1))
    assert not list(transitions("sample", turns))


def test_connected_components_and_unseen_roster_cases():
    rows = [
        (p, "sentence", (float(i),), (("author", a),))
        for i, (p, a) in enumerate(
            [("full", "x"), ("same", "x"), (" Same ", "y"), ("other", "z")]
        )
    ]
    _, y, groups, links = cohort(
        rows,
        "prism",
        [
            {"source": "factual", "id": "a", "text": "full"},
            {"source": "values guided", "id": "b", "text": "same"},
            {"source": "community", "id": "c", "text": "full"},
            {"source": "factual", "id": "d", "text": "unknown"},
        ],
    )
    assert set(links) == {"a", "b"} and links["a"] == links["b"]
    assert groups[0] == groups[1] == groups[2] != groups[3] and y.shape == (4, 1)


def test_lengths_are_part_of_both_arms():
    a = design(np.eye(4), np.array([[0, 2], [1, 3]]), np.array([[3, 5], [5, 7]]))
    assert a.shape == (2, 10)
    np.testing.assert_allclose(a[:, 0:2], np.log1p([[3, 5], [5, 7]]))
    np.testing.assert_array_equal(a[:, 2:6], np.eye(4)[:2])
    np.testing.assert_array_equal(a[:, 6:], np.eye(4)[2:])


def test_verifier_reconstructs_folds_and_centered_predictions(tmp_path):
    rng = np.random.default_rng(9822)
    x = rng.normal(size=(80, 10))
    y = rng.normal(size=80)
    groups = np.arange(len(y)) // 2
    order = sorted(set(groups), key=lambda v: seed("natural/fixture/" + str(v)))
    fold = np.array([order.index(v) % 5 for v in groups])
    model = nested(x, y, groups, fold, 4, check)
    path = tmp_path / "pred.npz"
    np.savez(
        path,
        **model,
        y=y,
        groups=groups,
        fold=fold,
        valid=np.ones(len(y), bool),
        ids=["a"],
        target_groups=[1],
    )
    row = description(
        y, groups, fold, model["scaling"], model["predictions"], "fixture/y"
    )
    row["pin"] = lane.pin(path)
    verify_target(x, path, row, "fixture/y")
    wrong = x.copy()
    wrong[6] += 1.0
    with pytest.raises(AssertionError):
        verify_target(wrong, path, row, "fixture/y")
