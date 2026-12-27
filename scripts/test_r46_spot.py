"""No model calls or live study data. Exercise agreement, blind requests and release."""

import json
from contextlib import contextmanager, nullcontext
from pathlib import Path

import pytest
import r46_spot as s


def check():
    pass


def panel(n):
    return {k: [2] * 8 if n == 268 else [1, 1, 0, 1, 2] for k in s.labels(n)}


def row(n, i, change=True):
    r = {
        "id": f"secret{i}",
        "text": "a case",
        "ref": ["left", "right"],
        "group": f"g{i}",
    }
    meta = {"id": r["id"], "study": n, "index": i}
    a = {"values": {k: [f"reply {j}"] for j, k in enumerate(s.labels(n))}, **meta}
    j = {"orders": [panel(n), panel(n)], **meta}
    if change:
        j["orders"][1][s.labels(n)[0]][0] = 1 if n == 268 else 2
    return (n, r, False), a, j


def sample(rows):
    return s.select(*zip(*rows, strict=True), check)


def test_set_disagreement_includes_ties_and_never_uses_nominal_magnitudes():
    x = panel(268)
    base = s.decision(268, x)
    assert base[1] == tuple(range(5))
    x["single"][0] = 4
    assert s.decision(268, x) == base
    x["single"][4] = 4
    assert s.decision(268, x)[1] == (0,)
    y = panel(269)
    y["ac"][0] = 3
    assert s.decision(269, y)[0][-1][0] == 3
    y["ac"][-1] = 3
    assert s.decision(269, y)[1] == (3,)
    y["ac"][1] = 2
    with pytest.raises(ValueError, match="Invalid saved"):
        s.decision(269, y)


def test_full_denominators_and_anonymous_counterbalanced_requests():
    rows = [row(268, 0), row(268, 1), row(268, 2), row(268, 3, False), row(269, 4)]
    rows[1][1]["values"]["wall"] = [""]
    rows[2][2]["orders"][1] = None
    selected, t = sample(rows)
    assert t["268"] == {"total": 4, "missing": 1, "invalid": 1, "same": 1, "changed": 1}
    assert t["269"]["changed"] == 1
    for choice in selected:
        order, one = s.request(choice, 0)
        reverse, two = s.request(choice, 1)
        assert order[::-1] == reverse
        p, q = map(json.loads, (one["prompt"], two["prompt"]))
        assert p["candidates"] == q["candidates"][::-1]
        assert set(p) == (
            {"case", "candidates", "cues"}
            if choice[1] == 268
            else {"case", "candidates"}
        )
        assert not any(
            k in one["prompt"] for k in ("secret", "G86", "policy", "orders")
        )
        assert one["options"]["seed"] != two["options"]["seed"]
    rows[3][2]["index"] = 0
    with pytest.raises(ValueError, match="Misaligned"):
        sample(rows)


def test_grouped_estimates_and_small_group_hold():
    rows = [(i, True, True) for i in range(10)] * 2
    assert "held" in s.estimate(268, rows)
    rows += [(10, True, False), (10, False, False)]
    v = s.estimate(268, rows)
    assert v["groups"] == 11 and v["complete"] == 22
    assert v["resamples"] == 2000
    assert v["rates"]["stable"]["fraction"] == 21 / 22
    assert v["rates"]["stableAndMatched"]["fraction"] == 20 / 22
    assert v == s.estimate(268, rows)
    with pytest.raises(ValueError, match="unstable"):
        s.estimate(269, [(1, False, True)])


class Guard:
    def check(self):
        pass


def install(monkeypatch, stop=None):
    chosen, source = sample([row(268, i) for i in range(12)])
    monkeypatch.setattr(s, "prepare", lambda *a: (chosen, {"source": source}))
    events = []

    class Fake:
        def __init__(self, guard):
            pass

        def start(self):
            events.append("start")

        def call(self, q):
            if events.count("call") == stop:
                raise s.LowMemory
            events.append("call")
            values = list(panel(268).values())
            return {
                "resident": 81000000000,
                "response": json.dumps(values),
                "reason": "stop",
                "seconds": 1.25,
            }

        def close(self):
            events.append("close")

    monkeypatch.setattr(s, "Service", Fake)
    return events


def test_replay_all_slots_from_immutable_calls_or_reject(tmp_path, monkeypatch):
    events = install(monkeypatch)
    got = s.benchmark(tmp_path, tmp_path / "g02", Guard())
    assert got["calls"] == 24 and got["invalid"] == 0 and got["seconds"] == 30
    assert got["panels"]["268"]["rates"]["stableAndMatched"]["fraction"] == 1
    assert got["releasedModel"] and not got["primary"]
    assert s.benchmark(tmp_path, tmp_path / "g02", Guard(), audit=True) == got
    assert events == ["start", *(["call"] * 24), "close"]
    f = tmp_path / s.UNIT / "00001-1.json"
    obj = s.lane.read(f)
    obj["request"] = "changed"
    s.lane.write(f, obj)
    with pytest.raises(AssertionError):
        s.benchmark(tmp_path, tmp_path / "g02", Guard(), audit=True)
    assert events.count("call") == 24


@pytest.mark.parametrize("count", [0, 3, 4])
def test_low_memory_preserves_partial_calls_and_withholds_estimates(
    tmp_path, monkeypatch, count
):
    events = install(monkeypatch, count)
    result = s.benchmark(tmp_path, tmp_path / "g02", Guard())
    assert "memoryStop" in result and "panels" not in result
    assert result["calls"] == count and events[-1] == "close"
    assert s.benchmark(tmp_path, tmp_path / "g02", Guard(), audit=True) == result
    with pytest.raises(ValueError, match="Prior memory"):
        s.benchmark(tmp_path, tmp_path / "g02", Guard())
    assert events.count("start") == 1


def test_cpu_and_gpu_empty_before_load_and_unload_only_owned_model(monkeypatch):
    service = s.Service(Guard())
    events = []
    resident = [{"digest": "foreign"}]

    def api(route, payload=None):
        if route == "ps":
            return {"models": resident.copy()}
        events.append(payload)
        resident.clear()

    monkeypatch.setattr(s.lane.core, "api", api)
    monkeypatch.setattr(s.lane.core, "read_model", lambda *a: {"size": 80000000000})
    monkeypatch.setattr(s, "free_bytes", lambda: 94_999_999_999)
    with pytest.raises(s.lane.Busy):
        service.start()
    resident.clear()
    with pytest.raises(s.LowMemory):
        service.start()
    monkeypatch.setattr(s, "free_bytes", lambda: 95_000_000_000)
    service.start()
    service.owned = True
    resident.append({"digest": "foreign"})
    with pytest.raises(s.lane.Busy):
        service.close()
    assert not events
    resident[:] = [{"digest": s.PIN}]
    service.close()
    assert events == [{"model": s.MODEL, "keep_alive": 0}]


def test_unreleased_parent_cannot_start_or_read_answers(tmp_path):
    out = tmp_path / "g02"
    out.mkdir()
    s.lane.write(
        out / "plan.json",
        {
            "identity": s.IDENTITY,
            "lane": "gpu",
            "units": [s.UNIT],
            "pair": {"block": "g01"},
        },
    )
    with pytest.raises(FileNotFoundError, match="plan.json"):
        s.benchmark(tmp_path, out, Guard())
    assert not (tmp_path / s.UNIT).exists()


@pytest.mark.parametrize("busy_cpu", [False, True])
def test_dispatch_requires_both_locks_and_yields_to_incumbent(
    tmp_path, monkeypatch, busy_cpu
):
    import r46_spark as runner

    gpu, cpu = Path("/home/agent/gpu.lock"), runner.host.LOCK
    events = []

    @contextmanager
    def reserve(path):
        events.append(("attempt", path))
        if busy_cpu and path == cpu:
            raise s.lane.Busy("occupied")
        try:
            yield
        finally:
            events.append(("release", path))

    def fake_benchmark(*args):
        assert events == [("attempt", gpu), ("attempt", cpu)]
        events.append("score")
        return {"fixture": True}

    for name, result in [
        ("umask", 0),
        ("sched_getaffinity", {0}),
        ("sched_setaffinity", None),
        ("getpriority", 10),
    ]:
        monkeypatch.setattr(
            runner.os, name, lambda *a, value=result: value, raising=False
        )
    monkeypatch.setattr(runner.os, "PRIO_PROCESS", 0, raising=False)
    monkeypatch.setattr(runner.lock, "check", lambda *a: None)
    monkeypatch.setattr(s.g, "validate", lambda *a: None)
    monkeypatch.setattr(runner.rapid_gpu, "lock_path", lambda *a: gpu)
    monkeypatch.setattr(s.lane, "identity", lambda: {"pid": 0})
    monkeypatch.setattr(s.lane, "lease", reserve)
    monkeypatch.setattr(s.lane.core, "Guard", lambda *a, **kw: nullcontext(Guard()))
    monkeypatch.setattr(runner.host, "available", lambda: 100)
    monkeypatch.setattr(runner.host, "c_resident", lambda: False)
    monkeypatch.setattr(s, "benchmark", fake_benchmark)
    block = tmp_path / "g02"
    block.mkdir()
    (tmp_path / "results").mkdir()
    s.lane.write(tmp_path / "registration.json", {"units": [s.UNIT]})
    s.lane.write(
        block / "plan.json",
        {
            "block": "g02",
            "identity": s.IDENTITY,
            "packet": runner.lock.PACKET,
            "scripts": {},
            "units": [s.UNIT],
            "gatePins": {},
            "pair": {},
            "lane": "gpu",
        },
    )
    if busy_cpu:
        with pytest.raises(s.lane.Busy):
            runner.run(tmp_path, "g02")
        assert events == [("attempt", gpu), ("attempt", cpu), ("release", gpu)]
        assert not (block / "owner.json").exists()
    else:
        runner.run(tmp_path, "g02")
        assert events[2:] == ["score", ("release", cpu), ("release", gpu)]
        assert (block / "done.json").exists()
