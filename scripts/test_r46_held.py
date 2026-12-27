"""Fabricated features only. No real ledgers, generation, or model weights."""

import numpy as np
import pytest
import r46_held as op


def fixture():
    keys = ["absent", "same2", "same1", "other", "partial"]
    full = np.array([True, True, True, True, False])
    group = np.repeat(np.arange(15), 2)
    bank = {
        "groups": group,
        "fold": group % 5,
        "ids": np.array(["same1", "partial", "other", "same2"]),
        "target_groups": np.array([13, 9, 5, 13]),
        "weights": np.zeros((5, 771, 2)),
        "scaling": np.column_stack((np.arange(5), np.full(5, 2.0))),
    }
    bank["weights"][:, 0, :] = np.arange(5)[:, None]
    bank["weights"][:, 387, 1] = 2.0
    x = np.zeros((5, 4, 770))
    x[:, :, 386] = [0, 1, 2, 3]
    x[-1] = np.nan
    return bank, keys, full, x


def test_uses_recorded_group_fold_for_every_policy_and_never_fills_missing():
    b, keys, full, x = fixture()
    a = op.project(b, keys, full, x)
    assert a["fold"].tolist() == [-1, 3, 3, 0, 4]
    assert a["eligible"].tolist() == [False, True, True, True, False]
    for k in ("raw", "z"):
        assert np.isnan(a[k][[0, 4]]).all()
    np.testing.assert_array_equal(a["raw"][1, :, 1], [3, 5, 7, 9])
    np.testing.assert_array_equal(a["raw"][2, :, 0], [3] * 4)
    np.testing.assert_array_equal(a["z"][3, :, 1], [0, 1, 2, 3])
    # Only the held fold is used, even if another fold would prefer a different arm.
    b["weights"][[0, 1, 2, 4], 387, 1] = -2000
    after = op.project(b, keys, full, x)
    np.testing.assert_array_equal(after["raw"][1:3], a["raw"][1:3])
    assert after["raw"][3, 2, 1] == -4000


def test_crossing_folds_broken_links_and_split_prompts_fail_closed():
    b, keys, full, x = fixture()
    b["fold"][0] = 2
    with pytest.raises(ValueError, match="more than one"):
        op.project(b, keys, full, x)
    b["fold"][0] = 0
    b["target_groups"][0] = 70
    with pytest.raises(ValueError, match="unknown group"):
        op.project(b, keys, full, x)
    b["target_groups"][0] = 13
    with pytest.raises(ValueError, match="dropped linked"):
        op.project(b, keys[:-1], full[:-1], x[:-1])
    x[1, 2, 4] = 1.0
    with pytest.raises(ValueError, match="Prompt varies"):
        op.project(b, keys, full, x)


def test_no_release_no_projection(tmp_path):
    with pytest.raises(ValueError, match="Missing audited"):
        op.check_releases(tmp_path, "b", {})
    with pytest.raises(FileNotFoundError):
        op.check_releases(
            tmp_path,
            "b",
            dict.fromkeys(["TP268-human", "TP269-human", "Q105", "G86"], "fake"),
        )


def test_both_cheng_studies_use_frozen_response_fit_and_preserve_held_target(
    tmp_path, monkeypatch
):
    b, keys, full, x = fixture()
    path = tmp_path / "natural/S3/repair.npz"
    path.parent.mkdir(parents=True)
    np.savez(path, **b)
    calls = []

    def load(root, u):
        calls.append(u)
        return {
            "cohorts": {
                "S3": {
                    "targets": {
                        "repair": {"pin": op.lane.pin(path)},
                        "trust": {"held": "test hold"},
                    }
                }
            }
        }

    monkeypatch.setattr(op, "check_releases", lambda *args: None)
    monkeypatch.setattr(op.gpu, "load", load)
    monkeypatch.setattr(
        op.gpu,
        "roster",
        lambda root: [
            (n, {"id": k, "source": "S3"}, False) for n in (268, 269) for k in keys
        ],
    )

    def apply(study, roster, field):
        labels = tuple(op.gpu.SAFE if study == 269 else op.gpu.TURN)
        features = x if study == 269 else np.concatenate((x, x[:, :1]), axis=1)
        return op.score(
            tmp_path, "b", {}, study, "S3", field, roster, labels, full, features
        )

    a = apply(268, keys, "repair")
    y = apply(269, keys, "repair")
    np.testing.assert_array_equal(a["raw"][:, :4], y["raw"])
    assert apply(269, keys, "trust") == {"held": "test hold"}
    assert calls == ["TP268-human"] * 3
    with pytest.raises(ValueError, match="original study order"):
        apply(269, keys[::-1], "repair")
