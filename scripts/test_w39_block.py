import numpy as np
import pytest
import w39_age
import w39_field_gate
import w39_lock
import w39_meaning
import w39_questions
import w39_rate
import w39_runner
import w39_source
import word_table_lane as lane


def test_saved_reader_tail_and_binding(tmp_path):
    path = tmp_path / "rows.jsonl"
    source = [{"id": "one"}, {"id": "two"}]
    lane.append(
        path,
        {"id": "one", "index": 0, "binding": "pin", "values": {"a": 1}, "seconds": 2},
    )
    with path.open("ab") as stream:
        stream.write(b'{"unfinished"')
    assert w39_rate.prefix(path, source, "pin") == ([2], 1)
    assert next(tmp_path.glob("rows.jsonl.tail-*")).read_bytes() == b'{"unfinished"'
    assert path.read_bytes().endswith(b"\n")
    with pytest.raises(ValueError):
        w39_rate.prefix(path, source, "changed")


def test_gate_and_questions():
    assert w39_field_gate.choose(0.595, 0.615)["wording"] == 1
    assert w39_field_gate.choose(0.38, 0.41)["tier"] == "descriptive"
    assert not w39_field_gate.choose(0.32, 0.30)["ask"]
    assert not w39_field_gate.choose(None, None)["ask"]
    _, schema, parse = w39_questions.template("joint")
    response = {k: defn["enum"][0] for k, defn in schema["properties"].items()}
    assert parse(response) == response
    assert parse({**response, "unexpected": 1}) is None
    _, _, direct = w39_rate.protocol("direct")
    value = dict.fromkeys(w39_source.SCALES, 5)
    assert direct(value) == value and direct({**value, "fear": True}) is None


def test_source_marker_confines_members(tmp_path, monkeypatch):
    directory = tmp_path / "made"
    directory.mkdir()
    outside = tmp_path / "outside"
    outside.write_bytes(b"test")
    manifest = directory / "STAGED.json"
    lane.write(
        manifest,
        {
            "slug": "made",
            "files": [{"path": "../outside", "bytes": 4, "sha256": lane.pin(outside)}],
        },
    )
    monkeypatch.setattr(w39_source, "ARCHIVE", tmp_path)
    monkeypatch.setitem(w39_source.MARKERS, "made", lane.pin(manifest))
    with pytest.raises(ValueError, match="staged member"):
        w39_source.verify_stage("made", lambda: None)


def test_partial_rank_implementations_and_unidentified_label():
    rng = np.random.default_rng(42)
    y = rng.integers(1, 8, (86, 6))
    assert np.allclose(w39_age.effect(y, False), w39_age.effect(y, True), atol=1e-10)
    assert np.isclose(np.diff(w39_age.elapsed(["1 year", "2 years"])[0])[0], np.log(2))
    with pytest.raises(ValueError):
        w39_age.elapsed(["1 year", "2"])
    res = w39_meaning.compare(
        y, ["a", "b", "c", "d", "e", "f"], {}, dict.fromkeys(list("abcdefg"))
    )
    assert res["missing"] == ["g"] and res["void"]


def test_dispatch_advances_after_failed_unit_and_rejects_drift(tmp_path, monkeypatch):
    code = tmp_path / "code"
    code.mkdir()
    path = code / "worker.py"
    path.write_text("test")
    module = lane.pin(path)
    lane.write(code / "code.json", {"worker.py": module})
    q = tmp_path / "queue.json"
    at = 10000
    lane_name = "test_cpu"
    states = tmp_path / "state"

    def unit(name, *, needs=(), files=(), filler=False):
        return {
            "id": name,
            "cmd": [name],
            "script": "worker.py",
            "scriptPin": module,
            "filler": filler,
            "expected": [str(tmp_path / name)],
            "needs_files": list(files),
            "needs": list(needs),
        }

    plan = {
        "block": 1,
        "lane": lane_name,
        "deadline_unix": w39_lock.END,
        "cwd": str(code),
        "week": str(tmp_path),
        "state_dir": str(states),
        "code": {"code.json": lane.pin(code / "code.json"), "worker.py": module},
        "units": [
            unit("failed"),
            unit("dependent", needs=["failed"]),
            unit("working"),
            unit("missing", files=["absent"]),
            unit("filler", filler=True),
        ],
    }
    lane.write(q, plan)
    arm = tmp_path / "armed.json"
    lane.write(
        arm,
        {
            "block": 1,
            "armed_unix": at - w39_lock.BLOCK_SECONDS,
            "block_end_unix": at,
            "queues": {lane_name: lane.pin(q)},
        },
    )

    class Proc:
        pid = 99

        def __init__(self, cmd, **_):
            self.rc = 1 if cmd[0] == "failed" else 0
            if self.rc == 0:
                (tmp_path / cmd[0]).touch()

        def poll(self):
            return self.rc

        def wait(self):
            return self.rc

    monkeypatch.setattr(w39_runner.subprocess, "Popen", Proc)
    monkeypatch.setattr(w39_runner, "check", lambda *_: None)
    w39_runner.run(q, arm)
    state = lane.read(states / "status.json")["units"]
    assert {k: v["state"] for k, v in state.items()} == {
        "failed": "failed",
        "dependent": "blocked",
        "working": "done",
        "missing": "waiting",
        "filler": "done",
    }
    assert (
        lane.read(states / "BLOCK_DONE.json")["units"]["filler"]["state"] == "pending"
    )
    assert (states / "runner-exit.json").is_file()
    with pytest.raises(ValueError, match="already armed"):
        w39_runner.run(q, arm)
    path.write_text("different")
    with pytest.raises(ValueError):
        w39_runner.verify(plan)
