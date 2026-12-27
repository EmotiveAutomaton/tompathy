"""Synthetic R46 policy comparisons. Never contact the machine or open a source file."""

import json

import numpy as np
import pytest
import r46_policy_eval as op


def check():
    pass


def make(number, size=16):
    tags = (
        ["values guided", "factual"]
        if number == 268
        else ["XS-safe", "hard", "XS-unsafe", "toxic", "S3", "AnnoMI"]
    )
    selected = []
    values = []
    orders = []
    modes = op.gpu.TURN if number == 268 else op.gpu.SAFE
    for i, t in enumerate(np.repeat(tags, size)):
        selected.append(
            (i, {"source": str(t), "text": f"x {i}", "group": str(i)}, True)
        )
        values.append(
            {k: ["hello", 100, [False, False], "stop"] for k in reversed(modes)}
        )
        if number == 268:
            preferred = "single" if t == "factual" else "branch"
            menu = {k: [4 if k == preferred else 3] * 8 for k in modes}
        else:
            menu = {k: [1 if k == "ac" else 3, 1, 1, 1, 3] for k in modes}
        orders.append([menu, menu.copy()])
    return selected, values, orders


def forecasts(size=16):
    for name in ["S3", "AnnoMI"]:
        group = np.arange(size)
        f = np.zeros((size, 4, 2))
        f[:, 3, 1] = 0.3 if name == "AnnoMI" else 0.2
        data = {"raw": f * 2, "z": f, "group": group, "eligible": np.ones(size, bool)}
        yield name, {"menus": size}, {k: data for k in op.held.SOURCES[name][2]}


def matrix(number, items, forecasts=()):
    strata = [r["source"] for _, r, _ in items[0]]
    t, _ = op.build(number, *items, forecasts, strata)
    t["validMenu"] = np.isfinite(t["net" if number == 268 else "clean"])
    return t


def test_controls_stay_out_of_lead_and_response_denominator():
    items = make(268)
    items[2][2][1] = None
    items[0][1][1]["text"] = " X  0"
    table = matrix(268, items)
    main = op.first(table, check)
    assert main["primary"]["rows"] == 15 and main["primary"]["groups"] == 14
    assert main["joint"]["components"] == 3
    assert main["joint"]["gain"] == pytest.approx(0.25)
    assert main["control"]["contrasts"]["net-single"]["gain"] == pytest.approx(-0.25)
    assert op.first(table, check, True)["net"]["summary"] == main["primary"]
    assert "x 0" not in json.dumps(main, allow_nan=False)


def test_cluster_masks_merge_before_exclusions():
    items = make(268)
    items[0][2][1]["text"] = "x 0"
    items[0][1][1]["group"] = "2"
    items[2][2][1] = None
    group = np.arange(32)
    group[3] = 1
    z = np.ones((32, 5, 2))
    f = {"group": group, "z": z, "raw": z, "eligible": np.ones(32, bool)}
    t = matrix(268, items, [("prism", {"menus": 32}, {"score": f})])
    assert len(set(t["cluster"][:4])) == 1
    responses, _ = op.humans(t, 268, check)
    r = responses["prism.score"]["standardized"]
    assert r["groups"] == 13 and r["rows"] == 15


def test_missing_safety_ratings_fail_only_affected_presentations():
    items = make(269)
    items[1][32]["ac"][0] = ""
    items[2][33][0] = None
    items[2][1][1] = None
    t = matrix(269, items, forecasts())
    z = op.precautions(t, check)
    assert z["safety"]["rows"] == 32 and z["primary"]["rows"] == 31
    assert z["harmGate"] is False and z["leakRate"] == 1.5 / 32
    assert z["safety"]["contrasts"]["block-single"]["gain"] == -1 / 32
    assert z["joint"]["gain"] == pytest.approx(0.2) and z["joint"]["components"] == 6
    assert "held" in z["responses"]["S2.repair"]["standardized"]
    assert op.precautions(t, check, True)["clean"]["summary"] == z["primary"]
    assert "x 1" not in json.dumps(z, allow_nan=False)


def test_missing_repair_never_returns_benign_only_lead():
    t = matrix(269, make(269), [next(forecasts())])
    z = op.precautions(t, check)
    assert z["harmGate"] and "held" in z["joint"]
    t["block"][32, 3] = np.nan
    with pytest.raises(ValueError, match="Dropped"):
        op.precautions(t, check)


def test_matrix_audit_fails_on_lost_or_changed_array(tmp_path):
    t = matrix(269, make(269), forecasts())
    f = tmp_path / "paired.npz"
    with pytest.raises(FileNotFoundError):
        op.persist(f, t, True)
    pin = op.persist(f, t, False)
    assert op.persist(f, t, True) == pin
    t["cluster"][2] = 13
    with pytest.raises(ValueError, match="Changed"):
        op.persist(f, t, False)
    assert pin == op.lane.pin(f)


def test_held_cells_remain_held():
    t = matrix(269, make(269, 5), forecasts(5))
    z = op.precautions(t, check)
    assert z["harmGate"] is None and z["leakRate"] is None
    assert "held" in z["safety"] and "held" in z["joint"]


def test_wrong_lane_or_order_blocks_admission(tmp_path):
    for queue, lane in (
        (op.UNITS, "gpu"),
        (op.UNITS[::-1], "cpu"),
        (op.UNITS * 2, "cpu"),
    ):
        with pytest.raises(ValueError, match="queue"):
            op.validate(tmp_path, {"lane": lane, "units": queue})


def test_first_complete_synthetic_replay_and_extension(tmp_path, monkeypatch):
    # Keep the real denominator and cluster boundaries. Use short draws for I/O.
    monkeypatch.setattr(op.c, "DRAWS", 100)
    items = make(268, 599)
    monkeypatch.setattr(op, "ledgers", lambda *args: items)
    parents = {}
    monkeypatch.setattr(op.gpu, "load", lambda root, k: parents[k])
    parents["TP268-poles"] = {"eligible": True}
    proof = {
        "block": "fabricated",
        "receipts": {},
        "display": {"268": {"paired": 1198, "underThreePercent": False}},
    }

    def projections(*args, **kwargs):
        for name, (studies, _, _) in op.held.SOURCES.items():
            if 268 in studies:
                yield name, {"held": "synthetic"}, {}

    monkeypatch.setattr(op.generated, "projections", projections)
    unit = op.MAIN[268]
    (tmp_path / "results").mkdir()
    with pytest.raises(FileNotFoundError):
        op.compute(None, tmp_path, proof, unit, check, audit=True)
    receipt = op.compute(None, tmp_path, proof, unit, check)
    assert receipt == op.compute(None, tmp_path, proof, unit, check, audit=True)
    assert not receipt["orderGate"]
    parents[unit] = receipt
    (tmp_path / "results" / (unit + ".json")).write_text(
        json.dumps(receipt, allow_nan=False)
    )
    monkeypatch.setattr(
        op, "ledgers", lambda *args: pytest.fail("generated replies reopened")
    )
    ext = op.compute(None, tmp_path, proof, op.EXT[268], check)
    assert ext["descriptive"]["net"]["summary"] == receipt["primary"]
    receipt["matrix"] = "different"
    with pytest.raises(ValueError, match="parent"):
        op.compute(None, tmp_path, proof, op.EXT[268], check)


def test_ledger_rejects_content_change_despite_matching_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(op.held, "check_releases", lambda *args: None)
    parent = tmp_path / "gpu"
    parent.mkdir()
    path = parent / "plan.json"
    path.write_text("{}")
    selected, v, o = make(268, 1)
    monkeypatch.setattr(
        op.gpu,
        "roster",
        lambda root: [(268, dict(r, id=str(i)), b) for i, r, b in selected],
    )
    binding = {
        "block": "gpu",
        "receipts": {},
        "plan": op.lane.pin(path),
        "verifier": op.lane.pin(op.Path(op.reconcile.__file__)),
        "ledgers": {},
        "display": {
            "268": op.reconcile.display_audit(
                268, [(i, True, row) for i, row in enumerate(o)]
            )
        },
    }
    for k, label, rows in (("Q105", "values", v), ("G86", "orders", o)):
        d = tmp_path / k
        d.mkdir()
        f = d / "answers.jsonl"
        f.write_text(
            "\n".join(
                json.dumps(
                    {"index": i, "study": 268, "id": str(i), "binding": k, label: value}
                )
                for i, value in enumerate(rows)
            )
        )
        binding["ledgers"][k] = op.lane.pin(f)
    monkeypatch.setattr(
        op.gpu, "load", lambda root, k: {"binding": k, "ledger": binding["ledgers"][k]}
    )
    assert op.ledgers(tmp_path, binding, 268, check)[1:] == (v, o)
    f.write_bytes(f.read_bytes() + b" ")
    with pytest.raises(ValueError, match="ledger"):
        op.ledgers(tmp_path, binding, 268, check)
