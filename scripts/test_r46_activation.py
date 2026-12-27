"""Fabricated openings and aggregate calculations only. No network or source access."""

import hashlib
import json
import random
from pathlib import Path

import numpy as np
import pytest
import r46_activation as op


def check():
    pass


def test_shared_cluster_replicates_and_arm_reversal():
    ids = np.repeat(np.arange(48), 2)
    requested = np.arange(len(ids)) % 2 == 0
    correlated = ids / 1000.0
    x = np.column_stack((correlated, correlated, np.zeros(len(ids))))
    x[requested, :2] += 0.125
    x[requested, 2] = 2
    z = op.summarize(x, requested, ids, check)
    assert z["groups"] == [48, 48, 48]
    assert z["draws"] == 2000
    # Shared cluster shocks cancel exactly if and only if both arms use the same draws.
    np.testing.assert_allclose(z["arms"]["difference"]["net"], [0.125] * 3)
    rev = op.summarize(x, ~requested, ids, check)
    np.testing.assert_allclose(rev["arms"]["difference"]["net"], [-0.125] * 3)
    assert rev["arms"]["requested"] == z["arms"]["direct"]


def test_small_group_suppression_and_interrupt():
    ids = np.arange(70)
    a = np.zeros((len(ids), 3))
    assert set(op.summarize(a, ids < 10, ids, check)) == {"held"}
    with pytest.raises(ValueError):
        op.summarize(a, ids, ids, check)
    with pytest.raises(InterruptedError):
        op.summarize(
            a, ids < 30, ids, lambda: (_ for _ in ()).throw(InterruptedError())
        )


def test_route_shuffle_matches_original_producer_order():
    f = [False, True, False, False, True]
    cases = [(268, k) for k in f] + [(269, False)] * 11
    random.Random(op.seed("Q105-mix")).shuffle(cases)
    assert op.order(f, 11).tolist() == [v for s, v in cases if s == 268]
    with pytest.raises(ValueError):
        op.order([1], 4)


def test_cost_and_policy_columns():
    charge = np.array([[100, 500, 130, 140, 80]])
    raw = np.array([[0.75, 0.6, 0.3, 0.4, 0.8]])
    a = {"effective": charge, "worst": raw, "net": raw - 0.0005 * charge}
    np.testing.assert_allclose(op.contrasts(a), [[0.06, 0.05, -20]])
    a["net"][0, 4] += 0.03
    with pytest.raises(ValueError, match="charge"):
        op.contrasts(a)


def test_frozen_fixture_and_corruption(tmp_path, monkeypatch):
    def write(name, obj):
        f = tmp_path / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(obj), encoding="utf-8")
        return hashlib.sha256(f.read_bytes()).hexdigest()

    old = "dec26a-b09/"
    for filename in ["released.json", "done.json", "owner.json"]:
        write(
            old + filename,
            {"who": 3} if filename == "owner.json" else {"owner": {"who": 3}},
        )
    ledger_hashes = {k: k + "-ledger" for k in ("Q105", "G86")}
    receipt_hashes = {
        k: write("results/" + k + ".json", {"result": {"ledger": h}})
        for k, h in ledger_hashes.items()
    }
    config = {
        "scripts": {"r46_gpu.py": op.PRODUCER},
        "policy": {
            "ledgers": ledger_hashes,
            "receipts": receipt_hashes,
            "display": {"269": {"prompts": 1633}},
            "block": "fixture",
        },
    }
    parent = write(old + "plan.json", config)
    monkeypatch.setattr(op, "PARENT_PLAN", parent)
    flags = [True] * 82 + [False] * 1116
    routes = write("route.json", [{"multi": b} for b in flags])
    requested = op.order(flags, 1633)
    factual = np.r_[np.flatnonzero(requested)[:11], np.flatnonzero(~requested)[:89]]
    source = np.full(len(flags), "factual")
    mask = np.ones(len(flags), dtype=bool)
    mask[factual] = False
    source[mask] = "other"
    groups = np.arange(len(flags))
    groups[mask] = np.arange(1098) % 1022
    raw = np.full((len(flags), 5), 0.25)
    raw[requested, -1] = 0.5
    file = tmp_path / "generated/fixture/268/paired.npz"
    file.parent.mkdir(parents=True)
    np.savez(
        file,
        source=source,
        cluster=groups,
        net=raw - 0.05,
        worst=raw,
        effective=np.full_like(raw, 100),
        validMenu=np.ones_like(raw, dtype=bool),
    )
    matrix = hashlib.sha256(file.read_bytes()).hexdigest()
    monkeypatch.setattr(op, "MATRIX", matrix)
    gain = 0.25 * 71 / 1098
    primary = {
        "groups": 1022,
        "contrasts": {"net-single": {"gain": gain}},
    }
    details = {
        "contrasts": {"worst-single": {"gain": gain}, "effective-single": {"gain": 0}}
    }

    def receipt(unit, **result):
        return write(
            "results/" + unit + ".json",
            {"owner": {"who": 3}, "plan": parent, "result": result},
        )

    main = receipt(op.PARENT, matrix=matrix, primary=primary, details=details)
    proof = {
        op.PARENT: main,
        op.COST: receipt(op.COST, parent=main, matrix=matrix),
        op.ROUTER: receipt(
            op.ROUTER,
            routes=routes,
            eligible=True,
            total=1198,
            controlN=100,
            control=89,
            multi=82,
        ),
    }
    monkeypatch.setattr(op, "PINS", proof)
    plan = {
        "identity": op.IDENTITY,
        "lane": "cpu",
        "units": [op.UNIT],
        "scripts": {
            "r46_activation.py": hashlib.sha256(
                Path(op.__file__).read_bytes()
            ).hexdigest(),
            "r46_gpu.py": op.PRODUCER,
        },
        "activation": {"rules": op.RULES, "sources": proof},
    }
    z = op.compute(tmp_path, plan, check)
    assert z["summary"]["rows"] == [71, 1027, 1098]
    np.testing.assert_allclose(z["summary"]["arms"]["difference"]["net"], 0.25)
    with pytest.raises(ValueError):
        op.compute(tmp_path, dict(plan, lane="gpu"), check)
    with file.open("ab") as f:
        f.write(b"changed")
    with pytest.raises(AssertionError):
        op.compute(tmp_path, plan, check)
    write("route.json", [])
    with pytest.raises(ValueError, match="Changed activation"):
        op.compute(tmp_path, plan, check)
