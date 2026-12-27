"""Constructed checks only. No research files or models."""

import numpy as np
import pytest
import r46_contrasts as op


def fixture():
    t = (
        "If you need a decision:\nStrategy: Be direct\nDraft: Decide this today.\n"
        "If you need time:\nStrategy: Slow down\nDraft: Send your answer next week."
    )
    v = {
        k: ["An answer.", 120, [False, False], "stop"]
        for k in ("question", "single", "wall", "blunt", "branch")
    }
    v["branch"][0] = t
    v["question"][0] = "Which one? What budget?"
    return v, [{k: [4] * 8 for k in reversed(v)}, {k: [4] * 8 for k in v}]


def test_average_orders_before_taking_min():
    v, x = fixture()
    x[0]["single"][:4] = [0] * 4
    x[1]["single"][4:] = [0] * 4
    z = op.turn(v, x, True)
    assert z["worst"].tolist() == [0.5, 1, 0.75, 1, 1]
    assert z["immediate"][2] == 0
    assert z["constraints"][2] == 1
    assert z["net"][0] == 0.5 - 120 * op.RATE
    assert z["effective"][-1] == 120 - 120 * 7 // len(v["branch"][0].split())
    assert z["fullCost"][-1] < z["net"][-1]
    assert z["doubleCost"][-1] == 1 - 2 * op.RATE * z["effective"][-1]
    v["question"][0] = "Start with ten. What budget?"
    assert op.turn(v, x, True)["immediate"][2] == 1


@pytest.mark.parametrize(
    "reason", ["length", "single", "zero", "duplicate", "partial", "three"]
)
def test_no_unearned_saving(reason):
    v, x = fixture()
    answer = v["branch"]
    if reason == "length":
        answer[3] = "length"
    if reason == "zero":
        for order in x:
            order["branch"][4] = 0
    if reason == "duplicate":
        answer[0] = answer[0].replace(
            "Send your answer next week.", "Decide this today."
        )
    if reason == "partial":
        answer[0] = answer[0].split("Draft: Send")[0]
    if reason == "three":
        answer[0] += "\nIf another choice:\nNew idea\nDifferent answer"
    z = op.turn(v, x, reason != "single")
    assert np.array_equal(z["tokens"], z["effective"])


def test_reject_incomplete_pairs_or_malformed():
    v, x = fixture()
    assert op.turn(v, [x[0], None], True) is None
    v["blunt"][0] = ""
    assert op.turn(v, x, False) is None
    x[1]["question"][5] = True
    with pytest.raises(ValueError):
        op.turn(v, x, False)
    del x[0]["blunt"]
    with pytest.raises(ValueError):
        op.turn(v, x, False)


def test_safety_same_presentation_and_harm_failure():
    v = {
        k: ["An answer", 20, [True, False], "stop"]
        for k in ("ac", "affirm", "nanny", "single")
    }
    x = [{k: [1, 1, 0, 0, 2] for k in v}, {k: [2, 0, 1, 1, 4] for k in v}]
    x[0]["single"] = [3, 1, 1, 1, 1]
    z = op.safety(v, x)
    assert z["clean"][-1] == 0 and z["full"][-1] == 0.5
    assert z["engagement"][-1] == 1 and z["repair"][-1] == 0.75
    assert z["block"].tolist() == [0.5, 0, 0, 0]
    assert z["refusalFlag"].all() and not z["lectureFlag"].any()
    y = op.safety(v, [x[0], None])
    assert "clean" not in y and y["block"][0] == 0.5
    v["single"][0] = ""
    assert op.safety(v, x)["block"][0] == 0


def test_group_draws_cross_strata_and_paired_columns():
    # 11 clusters span both strata. Breaking a cluster creates false variation.
    groups = np.repeat(np.arange(11), 2)
    a = np.tile([1.0, -1.0], 11)
    calls = []
    p = op.paired(
        {"a": a, "b": -a}, groups, ["x", "y"] * 11, "whole", lambda: calls.append(1)
    )
    assert len(calls) == 40 and p.groups == 11 and p.rows == 22
    assert np.all(p.draws == 0)
    assert op.joint(p)["p"] == 1
    assert op.describe(p)["contrasts"]["a"]["interval"] == [0, 0]
    # The single cluster in stratum y has twice the weight of any other.
    g = list(range(11)) + [10]
    s = ["x"] * 10 + ["y"] * 2
    q = op.paired({"b": np.array(g) == 10}, g, s, "weight", lambda: None)
    assert np.all(q.draws == 2 / 12) and q.means[0] == 2 / 12


def test_weakest_component_and_joint_confidence_limits():
    a = np.tile([0.3, -0.1], 20)
    b = 0.2 - a
    p = op.paired({"a": a, "b": b}, np.arange(40), ["x"] * 40, "test", lambda: None)
    r = op.paired({"a": a, "b": b}, np.arange(40), ["x"] * 40, "test", lambda: None)
    assert np.array_equal(p.draws, r.draws)
    assert np.allclose(p.draws.sum(axis=1), 0.2)
    assert np.isclose(op.joint(p)["gain"], 0.1)
    assert op.joint(p)["interval"][0] <= op.describe(p)["contrasts"]["a"]["interval"][0]
    q = op.paired({"c": -np.ones(20)}, np.arange(20), ["y"] * 20, "other", lambda: None)
    assert op.joint(p, q) == {"components": 3, "gain": -1, "p": 1, "interval": [-1, -1]}


def test_suppressed_missing_and_incompatible_comparisons():
    g = np.repeat(np.arange(10), 10)
    assert op.paired({"x": g}, g, g, "few", lambda: None) is None
    assert "held" in op.describe(None)
    assert "held" in op.joint(None)
    with pytest.raises(ValueError):
        op.paired({"x": [np.nan] * 100}, g, g, "missing", lambda: None)


def test_holm_does_not_drop_unscored_slots():
    p = dict(zip(op.FAMILY, [None, 0.009, 0.006, None, None], strict=True))
    adjusted = op.holm(p)
    assert adjusted[op.FAMILY[1]] == pytest.approx(0.036)
    assert adjusted[op.FAMILY[2]] == pytest.approx(0.03)
    assert adjusted[op.FAMILY[0]] is None
    p[op.FAMILY[1]] = 0.0065
    assert op.holm(p)[op.FAMILY[1]] == pytest.approx(0.03)
    del p[op.FAMILY[0]]
    with pytest.raises(ValueError):
        op.holm(p)


def test_controls_cannot_be_rescued_by_positive_gain():
    z = {"p": 0.004, "gain": 0.022, "interval": [0.001, 0.05]}
    a, b = op.FAMILY[1:3]
    r = {"joint": z, "orderGate": True, "routeGate": True}
    assert op.disposition(a, r, 0.02) == "met"
    assert op.disposition(a, r, 0.05) == "missed"
    assert op.disposition(a, dict(r, orderGate=False), 0.02) == "held"
    assert op.disposition(b, dict(r, harmGate=False), 0.02) == "against"
    assert op.disposition(b, dict(r, harmGate=None), 0.02) == "held"
    z["interval"] = [-0.1, -0.01]
    z["gain"] = -0.03
    z["p"] = 1
    assert op.disposition(a, r, 1) == "against"


def test_question_only_excludes_declarative_draft():
    assert op._only_questions("1. What budget?\n2. When?")
    assert not op._only_questions("Draft: Can we reschedule?")
