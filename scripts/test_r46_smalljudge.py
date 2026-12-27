"""Constructed menus only. No live model, research answers or study outcomes."""

import json
from pathlib import Path

import pytest
import r46_reconcile as pair
import r46_smalljudge as s

ROW = {
    "id": "hidden",
    "text": "fictional case",
    "ref": ["cue a", "cue b"],
    "group": "hidden",
}


def answers(n):
    modes = s.g.TURN if n == 268 else s.g.SAFE
    return {k: f"answer number {i}" for i, k in enumerate(modes)}


def check():
    pass


@pytest.mark.parametrize("n", [268, 269])
def test_same_reader_requests_as_primary(n):
    pairs = [s.request(n, 53, i, ROW, answers(n)) for i in range(2)]
    a, b = [json.loads(q["prompt"]) for q in pairs]
    assert a["candidates"] == list(reversed(b["candidates"]))
    assert set(a) == (
        {"case", "candidates", "cues"} if n == 268 else {"case", "candidates"}
    )
    proto = {
        "model": s.lane.B[0],
        "unit": "G86",
        "options": {"num_ctx": 16384, "num_thread": 3, "temperature": 0},
    }
    for j, q in enumerate(pairs):
        modes = s.g.TURN if n == 268 else s.g.SAFE
        order = s.g.shuffled(modes, "G86-blind:53")[:: 1 - 2 * j]
        prompt = s.g.anonymous(ROW, [answers(n)[k] for k in order], n)
        assert "hidden" not in prompt
        assert s.g.h(q) == pair.request_hash(
            proto,
            53,
            j,
            s.g.JUDGE + (s.g.TURN_J if n == 268 else s.g.SAFE_J),
            prompt,
            s.g.schema(len(modes), 8 if n == 268 else 5),
        )
    with pytest.raises(ValueError):
        s.request(n, 53, 1, ROW, dict(answers(n), single=""))


def test_protocol_and_producer_are_bound():
    base = Path(__file__).resolve().parents[1]
    assert s.lane.pin(base / "docs/exchange/r46/dec26a/SMALL_RATINGS.md") == s.RULES
    assert s.lane.pin(Path(s.g.__file__)) == s.PRODUCER
    assert s.lane.B == s.READER


class Fake:
    def __init__(self):
        self.calls = 0

    def call(self, q):
        self.calls += 1
        return {
            "context": 25,
            "tokens": 30,
            "reason": "stop" if self.calls == 1 else "length",
            "seconds": 0.3,
            "response": json.dumps([[1] * 8] * 5) if self.calls == 1 else "invalid",
        }


def test_skips_empty_and_excluded_reuses_only_same_menu(tmp_path):
    fake = Fake()
    todo = [
        (2, ROW, "digest", answers(268)),
        (4, ROW, "empty", dict(answers(268), blunt="")),
        (6, ROW, "absent", None),
    ]
    saved = []

    def run(reader, key="smol"):
        return s.rate(
            tmp_path, 268, key, todo, reader, check, lambda *args: saved.append(args)
        )

    a = run(fake)
    assert (
        a["calls"],
        a["menus"],
        a["invalid"],
        a["capped"],
        a["excluded"],
        a["empty"],
    ) == (2, 3, 1, 1, 1, 1)
    assert a == run(None) == run(fake) and fake.calls == 2
    with pytest.raises(AssertionError):
        run(None, "qwen")
    todo[0] = (2, ROW, "changed", answers(268))
    with pytest.raises(AssertionError):
        run(fake)
    assert fake.calls == 2


def test_audit_does_not_make_missing_request(tmp_path):
    with pytest.raises(FileNotFoundError):
        s.rate(
            tmp_path,
            269,
            "smol",
            [(4, ROW, "x", answers(269))],
            None,
            check,
            lambda *a: None,
        )
    assert not list(tmp_path.iterdir())


def test_unowned_resident_blocked(monkeypatch):
    calls = []
    monkeypatch.setattr(s.lane.core, "read_model", lambda *a: None)

    def foreign(name, *a):
        calls.append(name)
        return {"models": [{"digest": "foreign"}]}

    monkeypatch.setattr(s.lane.core, "api", foreign)
    r = s.Reader(type("Mock", (), {"check": staticmethod(check)})())
    with pytest.raises(s.lane.Busy):
        r.call({})
    r.close()
    assert calls == ["ps"]
    r.owned = True
    with pytest.raises(s.lane.Busy):
        r.close()
    assert calls == ["ps"] * 3


def test_only_closed_cpu_source_in_scope(tmp_path):
    with pytest.raises(AssertionError):
        s.source_ranges(tmp_path, {"lane": "cpu"})
    with pytest.raises(AssertionError):
        s.source_ranges(
            tmp_path,
            {
                "lane": "gpu",
                "identity": s.IDENTITY,
                "component": s.COMPONENT,
                "ratings": {"rules": "wrong"},
            },
        )


def test_decoding_stops_at_closed_range(tmp_path, monkeypatch):
    key = "smol"
    folder = tmp_path / "small-cpu-v1" / "268" / key
    folder.mkdir(parents=True)
    cases = [(i, ROW, False) for i in range(2)]
    spec = {
        "identity": s.IDENTITY,
        "roster": s.g.h(cases),
        "model": "m",
        "eos": 42,
        "study": 268,
        "key": key,
    }
    s.lane.write(folder / "binding.json", spec)
    monkeypatch.setattr(s.tr, "model_context", lambda *a: ("m", None, 42))
    monkeypatch.setattr(s.tr, "encode", lambda *a: ({}, {}))
    monkeypatch.setattr(s.ranges, "verify_record", lambda *a: [1, 0, 0, 0, 0])
    s.lane.write(folder / "00000.json", {})
    part = {
        "start": 0,
        "end": 1,
        "models": {
            key: {
                "binding": s.g.h(spec),
                "menus": 1,
                "chain": s.ranges.chain(folder, cases[:1]),
                "excluded": 1,
                "calls": 0,
                "missing": 0,
                "tokens": 0,
                "capped": 0,
            }
        },
    }

    def load():
        return s.cases_for_scale(tmp_path, 268, key, cases, [part], check)

    assert len(load()) == 1 and load()[0][-1] is None
    s.lane.write(folder / "00000.json", {"mutated": True})
    with pytest.raises(AssertionError):
        load()
