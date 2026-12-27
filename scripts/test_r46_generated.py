"""Fabricated menus and cached unit vectors only. No generator or study data."""

import json

import numpy as np
import pytest
import r46_generated as op
import r46_targets as targets


def check():
    pass


def fixture(tmp_path, monkeypatch):
    # Shared IDs across studies, reversed dictionary insertion, and an empty answer.
    cases = []
    rows = []
    for i, (study, key) in enumerate(((269, "a"), (268, "b"), (268, "a"), (269, "b"))):
        case = {"id": key, "text": f"case {key}", "source": "S2"}
        cases.append((study, case, False))
        labels = list(op.gpu.SAFE if study == 269 else op.gpu.TURN)
        replies = {k: [str(labels.index(k))] for k in labels[::-1]}
        missing = int(key == "b" and study == 269)
        if missing:
            replies[labels[0]] = [""]
        rows.append(
            {
                "index": i,
                "study": study,
                "id": key,
                "binding": "fixed",
                "values": replies,
                "missing": missing,
            }
        )
    path = tmp_path / "Q105" / "answers.jsonl"
    path.parent.mkdir()

    def write():
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        return {"ledger": op.lane.pin(path), "binding": "fixed", "prompts": len(rows)}

    summary = write()
    monkeypatch.setattr(op.held, "check_releases", lambda *args: None)
    monkeypatch.setattr(op.gpu, "roster", lambda root: cases)
    monkeypatch.setattr(op.gpu, "load", lambda root, unit: summary)
    return path, rows, write, summary


def test_before_release_no_ledger_read_or_output(tmp_path):
    with pytest.raises(ValueError, match="Missing audited"):
        list(op.projections(None, tmp_path, "b", {}, 268, check))
    assert not list(tmp_path.iterdir())


def test_menu_integrity_and_study_isolation(tmp_path, monkeypatch):
    path, rows, write, summary = fixture(tmp_path, monkeypatch)
    args = (tmp_path, "b", {}, 268, check)
    labels, menus = op.menus(*args)
    assert labels == tuple(op.gpu.TURN) and list(menus) == ["b", "a"]
    assert menus["b"][2] == ("0", "1", "2", "3", "4")
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="Changed generation"):
        op.menus(*args)
    rows[1]["id"] = "swapped"
    summary.update(write())
    with pytest.raises(ValueError, match="identity"):
        op.menus(*args)
    rows[1]["id"] = "b"
    rows[2]["values"].pop(labels[0])
    summary.update(write())
    with pytest.raises(ValueError, match="policy set"):
        op.menus(*args)


def bank(tmp_path):
    d = tmp_path / "natural" / "S2"
    d.mkdir(parents=True)
    pairs = [("case a", "0"), ("case b", "1"), ("case a", "2"), ("case b", "3")]
    txt = ["0", "1", "2", "3", "case a", "case b"]
    path = d / "inputs.npz"
    np.savez(path, base=np.eye(6, 384), indices=[[4, 0], [5, 1], [4, 2], [5, 3]])
    meta = {
        "inputs": op.lane.pin(path),
        "ordered": op.natural.signature(txt, op.natural.CURRENT),
        "unique": 6,
    }
    return pairs, meta


def test_complete_menu_design_and_read_only_replay(tmp_path, monkeypatch):
    fixture(tmp_path, monkeypatch)
    pairs, meta = bank(tmp_path)
    prior = op.prior_bank(tmp_path, "S2", pairs, meta)
    with pytest.raises(ValueError, match="text order"):
        op.prior_bank(tmp_path, "S2", pairs[::-1], meta)
    folder = tmp_path / "generated" / "S2"
    labels, menus = op.menus(tmp_path, "b", {}, 269, check)
    args = (None, tmp_path, folder, "S2", menus, labels, prior, check)
    keys, complete, x, m = op.features(*args, audit=False)
    assert keys == ["a", "b"] and complete.tolist() == [True, False]
    assert np.isnan(x[1]).all() and m["fresh"] == 0
    assert m["previous"] == meta["inputs"] and m["unique"] == 5
    np.testing.assert_array_equal(x[0, :, 386:390], np.eye(4))
    np.testing.assert_allclose(x[0, :, :2], np.tile(np.log([3, 2]), (4, 1)))
    assert op.features(*args, audit=True)[3] == m
    (folder / "inputs.npz").unlink()
    with pytest.raises(FileNotFoundError):
        op.features(*args, audit=True)
    assert not (folder / "inputs.npz").exists()
    menus["a"] = ("S2", "case a", ("0", "1", "2", "new"))
    with pytest.raises(FileNotFoundError, match="base-000000"):
        op.features(*args, audit=True)
    assert not list(folder.iterdir())


def test_new_reply_chunk_resumes_once_and_audit_rejects_swaps(tmp_path, monkeypatch):
    fixture(tmp_path, monkeypatch)
    prior = op.prior_bank(tmp_path, "S2", *bank(tmp_path))
    dest = tmp_path / "generated" / "S2"
    dest.mkdir(parents=True)
    labels, menus = op.menus(tmp_path, "b", {}, 269, check)
    menus["a"] = ("S2", "case a", ("new", "1", "2", "new"))
    args = (None, tmp_path, dest, "S2", menus, labels, prior, check)
    part = dest / "base-000000.npz"
    vector = np.eye(1, 384, k=11)
    signature = op.natural.signature(["new"], op.natural.CURRENT)
    np.savez(part, signature=signature, x=vector)
    _, _, result, info = op.features(*args, audit=False)
    assert info["fresh"] == 1 and "new" not in prior[0]
    assert result[0, 0, 397] == result[0, 3, 397] == 1
    log = dest.parent / "progress.json"
    original = log.read_bytes()
    assert op.features(*args, audit=True)[3] == info
    assert log.read_bytes() == original
    np.savez(part, signature=signature, x=np.roll(vector, 1))
    with pytest.raises(AssertionError):
        op.features(*args, audit=True)
    np.savez(part, signature="mismatch", x=vector)
    with pytest.raises(AssertionError):
        op.features(*args, audit=True)


def test_projection_links_use_original_policy_order_and_no_outcome_columns(
    tmp_path, monkeypatch
):
    _, _, _, summary = fixture(tmp_path, monkeypatch)
    pairs, meta = bank(tmp_path)

    def load(root, unit):
        if unit == "Q105":
            return summary
        return {"cohorts": {"S2": {"features": meta}}}

    def cohorts(root, n, check, *, cheng_only):
        assert cheng_only == (n == 268)
        if cheng_only:
            yield "S2", ["repair", "trust"], (pairs, object(), object(), object())

    def score(root, block, receipts, n, name, field, keys, labels, complete, x):
        assert n == 269 and name == "S2" and tuple(op.gpu.SAFE) == labels
        assert keys == ["a", "b"] and complete.tolist() == [True, False]
        assert x.shape == (2, 4, 770) and np.isnan(x[1]).all()
        return {"held": field}

    monkeypatch.setattr(op.gpu, "load", load)
    monkeypatch.setattr(targets, "cohort_list", cohorts)
    monkeypatch.setattr(op.held, "score", score)
    args = (None, tmp_path, "b", {}, 269, check)
    result = list(op.projections(*args))
    assert result == list(op.projections(*args, audit=True))
    name, info, predictions = result[0]
    assert name == "S2" and info["complete"] == 1 and info["menus"] == 2
    assert set(predictions) == {"repair", "trust"} and predictions["repair"] == {
        "held": "repair"
    }
    assert not (tmp_path / "natural/progress.json").exists()
