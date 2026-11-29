import json

import pytest

from day_resource_transition import ready_after_stop, resource_stop
from word_table_lane import pin


def test_resource_stop_releases_only_independent_successors(tmp_path):
    def put(path, value):
        path.write_text(json.dumps(value), encoding="utf8")

    prep = "TP84-mark-rosters-late"
    marks = "TP84-marks-late"
    out = tmp_path / (prep + "-a")
    ctl = tmp_path / (prep + "-admission")
    out.mkdir()
    ctl.mkdir()
    plan = tmp_path / (prep + "-plan.json")
    put(plan, {})
    h = pin(plan)
    put(ctl / "armed.json", {"plan": h})
    put(ctl / "stopped.json", {})
    put(out / "failed.json", {"reason": "Resource gate: commit floor"})
    native = {"pid": 10, "created_ticks": 123}
    put(out / "owner.json", {"card": "ToMpathy-" + prep, "output": str(out), "native": native})
    put(out / "released.json", {"native": native})
    assert resource_stop(tmp_path, prep, h) is None
    proof = dict.fromkeys(("nativeExited", "releaseMatches", "localLeaseAbsent", "sharedLeaseAbsent"), True)
    put(out / "exit-verification.json", proof)
    cfg = {"predecessorPlan": h}
    plan = tmp_path / (marks + "-plan.json")
    put(plan, cfg)
    ctl = tmp_path / (marks + "-admission")
    ctl.mkdir()
    put(ctl / "armed.json", {"plan": pin(plan)})
    with pytest.raises(RuntimeError, match="Required TP84 roster"):
        ready_after_stop(tmp_path, marks, cfg, True)
    put(ctl / "stopped.json", {})
    assert ready_after_stop(tmp_path, "TP77-event-ratings-late", {"predecessorPlan": pin(plan)}, False)
    proof["releaseMatches"] = False
    put(out / "exit-verification.json", proof)
    with pytest.raises(ValueError, match="registration differs"):
        ready_after_stop(tmp_path, "TP77-event-ratings-late", {"predecessorPlan": pin(plan)}, False)
