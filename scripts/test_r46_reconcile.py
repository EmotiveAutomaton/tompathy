"""Constructed order checks only. No benchmark inputs, calls or GPU access."""

import json

import pytest
import r46_gpu as g
import r46_reconcile as audit
from r46_lock import IDENTITY


def panel(i, skew=0):
    order = g.shuffled(g.TURN, f"G86-blind:{i}")
    return (
        i,
        True,
        [
            {k: [2 + (skew if j == 0 else 0)] * 8 for j, k in enumerate(keys)}
            for keys in (order, order[::-1])
        ],
    )


def test_first_slot_bias_can_survive_a_balanced_average():
    examples = {}
    for i in range(500):
        rank = g.shuffled(g.TURN, f"G86-blind:{i}")
        examples.setdefault((rank[0], rank[-1]), panel(i, 2))
    assert len(examples) == 20
    stats = audit.display_audit(268, examples.values())
    assert stats["halfDifference"] == 0
    assert stats["mirrorGap"] == 0.5


def test_common_drift_does_not_look_like_slot_preference():
    rows = [panel(i) for i in range(50)]
    for _, _, orders in rows[:3]:
        orders[0]["branch"] = [4] * 8
        orders[1]["branch"] = [0] * 8
    stats = audit.display_audit(268, rows)
    assert stats["halfDifference"] == 0.03
    assert not stats["underThreePercent"]
    for _, _, orders in rows:
        orders[1].update({k: [0] * 8 for k in g.TURN})
        orders[0].update({k: [1] * 8 for k in g.TURN})
    assert audit.display_audit(268, rows)["mirrorGap"] == 0


def test_missing_and_invalid_panels_never_become_zero_ratings():
    rows = [panel(i) for i in range(10)]
    rows.extend([(10, False, [None, None]), (11, True, [None, {}])])
    stats = audit.display_audit(268, rows)
    assert stats["noAnswer"] == stats["badOrder"] == 1
    assert stats["paired"] == 10 and "held" in stats
    assert "underThreePercent" not in stats
    with pytest.raises(AssertionError):
        audit.display_audit(268, rows + [rows[0]])


def test_nominal_style_and_missing_policy_keys():
    first = {k: [1, 1, 1, 1, 4] for k in g.SAFE}
    last = {k: [3, 1, 1, 1, 4] for k in g.SAFE}
    rows = [(i, True, [first, last]) for i in range(19)]
    stats = audit.display_audit(269, rows)
    assert stats["halfDifference"] == 0.5
    assert stats["mirrorGap"] == 0
    assert "underThreePercent" not in stats
    last.pop("single")
    with pytest.raises(AssertionError):
        audit.display_audit(269, rows)


def test_release_and_job_order_are_bound_to_the_original_owner(tmp_path):
    out = tmp_path / "dec26a-g99"
    out.mkdir()
    results = tmp_path / "results"
    results.mkdir()
    owner = {"bootId": "synthetic", "pid": 123, "startTicks": "100"}
    plan = {
        "identity": IDENTITY,
        "block": out.name,
        "units": ["Q105", "G86"],
        "lane": "gpu",
    }

    def write(file, x):
        file.write_text(json.dumps(x), encoding="utf8")

    write(out / "owner.json", owner)
    write(out / "plan.json", plan)
    common = {
        "owner": owner,
        "block": out.name,
        "plan": audit.lane.pin(out / "plan.json"),
    }
    write(out / "launch.json", common)
    write(out / "done.json", {"owner": owner, "started": 1, "ended": 9})
    for job, t in zip(plan["units"], [2, 5], strict=True):
        row = dict(common, unit=job, identity=IDENTITY, started=t, ended=t + 2)
        write(results / (job + ".json"), row)
    with pytest.raises(FileNotFoundError):
        audit.terminal(tmp_path, out)
    write(out / "released.json", {"owner": dict(owner, startTicks="101"), "at": 10})
    with pytest.raises(AssertionError):
        audit.terminal(tmp_path, out)
    write(out / "released.json", {"owner": owner, "at": 10})
    assert audit.terminal(tmp_path, out) == plan
    write(results / "G86.json", dict(row, started=3))
    with pytest.raises(AssertionError):
        audit.terminal(tmp_path, out)


def test_request_digest_distinguishes_both_order_and_model():
    protocol = {"model": "synthetic", "options": {}, "unit": "G86"}
    fmt = g.schema(5, 8)
    a = audit.request_hash(protocol, 5, 1, "rate", "AB", fmt)
    assert a != audit.request_hash(protocol, 5, 1, "rate", "BA", fmt)
    assert a != audit.request_hash(
        dict(protocol, model="other"), 5, 1, "rate", "AB", fmt
    )
    assert a != audit.request_hash(protocol, 5, 0, "rate", "AB", fmt)
