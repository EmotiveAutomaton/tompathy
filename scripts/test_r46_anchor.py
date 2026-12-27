"""Manufactured negotiations and deterministic vectors only."""

import copy
import itertools
import json

import numpy as np
import pytest
import r46_anchor as op


def ranking(items):
    return dict(zip(("High", "Medium", "Low"), items, strict=True))


def make(i):
    order = list(itertools.permutations(op.ISSUES))[i % 6]
    return {
        "annotations": [{}],
        "participant_info": {
            "mturk_agent_1": {"value2issue": ranking(op.ISSUES)},
            "mturk_agent_2": {"value2issue": ranking(order)},
        },
        "chat_logs": [
            {"id": "mturk_agent_1", "text": "Opening " + str(i), "task_data": {}},
            {"id": "mturk_agent_2", "text": "Response " + str(i), "task_data": None},
            {"id": "mturk_agent_2", "text": "Never use this", "task_data": {"n": i}},
        ],
    }


def test_tightness_is_independent_of_seat_and_matches_feasible_set():
    for a, b in itertools.product(itertools.permutations(op.ISSUES), repeat=2):

        def points(order, qty):
            return sum(
                (5 - order.index(k)) * v for k, v in zip(op.ISSUES, qty, strict=True)
            )

        joint = max(
            points(a, q) + points(b, [3 - z for z in q])
            for q in itertools.product(range(4), repeat=3)
        )
        expected = (42 - joint) / 6
        assert (
            op.tightness(ranking(a), ranking(b))
            == expected
            == op.tightness(ranking(b), ranking(a))
        )
    with pytest.raises(ValueError):
        op.tightness(ranking(op.ISSUES), ranking(["Food"] * 3))


def test_projection_skips_unopened_task_actions_and_one_speaker():
    r = [make(i) for i in range(8)]
    r[1]["annotations"] = []
    r[2]["chat_logs"][0]["task_data"] = {"submit": True}
    r[3]["chat_logs"][1]["id"] = "mturk_agent_1"
    r[4]["chat_logs"][1]["text"] = " "
    r[5]["chat_logs"] = r[5]["chat_logs"][:1]
    r[6]["chat_logs"][0]["text"] = "oPening   0"
    r[6]["chat_logs"][1]["text"] = " RESPONSE 0  "
    before = op.inputs(json.dumps(r))
    assert before[0] == 7 and len(before[1]) == 3 and before[3].tolist() == [0, 0, 1]
    changed = copy.deepcopy(r)
    changed[0]["chat_logs"][2]["text"] = "Different settlement"
    changed[0]["annotations"] = [{"irrelevant": True}]
    after = op.inputs(json.dumps(changed))
    assert before[:2] == after[:2]
    assert all(np.array_equal(a, b) for a, b in zip(before[2:], after[2:], strict=True))


def test_crossfit_never_learns_from_held_targets_and_keeps_groups_whole():
    rng = np.random.default_rng(39)
    groups = np.repeat(np.arange(120), 2)
    x = rng.normal(size=(len(groups), 8))
    y = rng.choice([0, 0.5, 1], len(groups))
    d3 = y + rng.normal(size=len(groups)) * 0.07
    fit = op.crossfit(x, d3, y, groups, lambda: None)
    assert fit["positive"].all()
    assert (fit["fold"][::2] == fit["fold"][1::2]).all()
    val = op.summarize(dict(fit, group=groups, target=y))
    assert val["gain"][1] > 0.08 and val["groups"] == 120
    held = fit["fold"] == 2
    altered = y.copy()
    altered[held] = 1 - y[held]
    refit = op.crossfit(x, d3, altered, groups, lambda: None)
    assert np.array_equal(fit["prediction"][held], refit["prediction"][held])
    assert np.array_equal(fit["penalty"][2], refit["penalty"][2])


def test_wrong_sign_reverts_to_plain_at_every_penalty():
    y = np.tile([0.0, 0.5, 1.0], 60)
    x = np.zeros((len(y), 8))
    g = np.arange(len(y))
    z = op.crossfit(x, -y, y, g, lambda: None)
    assert not z["positive"].any()
    assert np.array_equal(z["prediction"][:, 0], z["prediction"][:, 1])
    assert op.summarize(dict(z, group=g, target=y))["gain"] == [0.0, 0.0, 0.0]
    with pytest.raises(ValueError):
        op.partition(g[:10])


def test_anchor_artifact_audit(tmp_path, monkeypatch):
    root = tmp_path / "r46" / "dec26a"
    w = tmp_path / "week"
    f = tmp_path / "readers/data/casino/data/casino.json"
    f.parent.mkdir(parents=True)
    f.write_text(json.dumps([make(i) for i in range(396)]))
    monkeypatch.setattr(op, "SOURCE", op.lane.pin(f))
    receipt = root / "results" / "TP267-bind.json"
    receipt.parent.mkdir(parents=True)
    op.lane.write(
        receipt, {"result": {"eligible": True, "opened": 396, "casinoPin": op.SOURCE}}
    )
    monkeypatch.setattr(op, "BIND", op.lane.pin(receipt))
    op.lane.write(root / "TP271-proof.json", {"eligible": True, "pin": op.CAL})

    def encode(w, root, host, name, rows, check):
        folder = root / "glass" / name
        folder.mkdir(parents=True)
        sig, index = op.signature(rows)
        a = np.random.default_rng(17).normal(size=(len(index), 384))
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        lookup = a[[index[t] for t in op.features.ANCHORS]]
        d = lookup[::2] - lookup[1::2]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        op.features.batchwrite(
            folder / "inputs.npz",
            base=a,
            directions=d,
            indices=np.array([[index[t] for t in row] for row in rows]),
        )
        op.lane.write(folder / "features.json", {"signature": sig})

    import r46_textproof

    monkeypatch.setattr(op.features, "encode", encode)
    monkeypatch.setattr(r46_textproof, "bank", lambda *_: 5)
    a = op.component(w, root, lambda: None)
    assert not a["primary"] and not a["eligible"] and a["summary"]["pairs"] == 396
    monkeypatch.setattr(
        op.features, "encode", lambda *_: pytest.fail("audit requested inference")
    )
    monkeypatch.setattr(
        op, "crossfit", lambda *_: pytest.fail("audit requested refitting")
    )
    assert op.component(w, root, lambda: None, audit=True) == a
    path = root / "glass" / op.PART / "opening.npz"
    with np.load(path, allow_pickle=False) as z:
        tampered = dict(z)
    tampered["fold"][0] += 1
    op.features.batchwrite(path, **tampered)
    with pytest.raises(AssertionError):
        op.component(w, root, lambda: None, audit=True)
