"""Constructed CPU continuation tests. No trained model, source archive or service."""

from copy import deepcopy

import pytest
import r46_range as rr
from r46_range import g, lane, tr


def receipt(unit, start):
    end = min(start + rr.GROUP, rr.SIZE[unit])
    model = {
        "menus": end - start,
        "calls": (end - start) * tr.WIDTH[int(unit[2:5])],
        "excluded": 0,
    }
    return {
        "component": rr.COMPONENT if start else tr.PREFIX,
        "start": start,
        "end": end,
        "available": rr.SIZE[unit],
        "primary": False,
        "models": {k: dict(model) for k in rr.SCALES},
    }


def test_exhaustive_ranges_retire_shorter_roster_without_dropping_the_longer():
    covered = {u: list(range(rr.GROUP)) for u in tr.UNITS}
    result = {u: receipt(u, 0) for u in tr.UNITS}
    while ranges := rr.next_ranges(result):
        result = {}
        for u, (i, j) in ranges.items():
            covered[u].extend(range(i, j))
            result[u] = receipt(u, i)
    assert covered == {u: list(range(n)) for u, n in rr.SIZE.items()}


def test_incomplete_previous_segment_and_wrong_study_are_rejected():
    a, b = tr.UNITS
    with pytest.raises(ValueError):
        rr.next_ranges({b: receipt(b, 20)})
    with pytest.raises(ValueError):
        rr.next_ranges({a: receipt(a, 20), b: receipt(b, 40)})
    broken = {u: receipt(u, 20) for u in tr.UNITS}
    broken[b]["models"]["smol"]["calls"] -= 1
    with pytest.raises(ValueError):
        rr.next_ranges(broken)


class Tokenizer:
    def __len__(self):
        return 16

    def __call__(self, prompts, **kwargs):
        return {"input_ids": [[1, 5] for _ in prompts]}

    def decode(self, t, **kwargs):
        return "".join(str(x) for x in t if x)


def test_predecessor_receipt_pins_release_and_unmodified_dispatch(
    tmp_path, monkeypatch
):
    flags = ["TP268-human", "TP269-human"]
    for d in ("results", "cpu-models-v1", "dec26a-b07/components"):
        (tmp_path / d).mkdir(parents=True)
    monkeypatch.setattr(g, "validate", lambda *args: None)

    def fake(f):
        lane.write(f, {})
        return lane.pin(f)

    shared = {
        "identity": rr.IDENTITY,
        "packet": "fixture",
        "refs": {},
        "gatePins": {},
        "lane": "cpu",
        "units": tr.UNITS,
        "cpuModels": fake(tmp_path / "cpu-models-v1/verified.json"),
        "humanPins": {k: fake(tmp_path / "results" / (k + ".json")) for k in flags},
    }
    d = tmp_path / "dec26a-b07"
    lane.write(d / "plan.json", dict(shared, block=d.name, component=tr.PREFIX))
    pin = lane.pin(d / "plan.json")
    owner = {"pid": 10}
    lane.write(d / "owner.json", owner)
    for k in ("done", "released"):
        lane.write(d / (k + ".json"), {"owner": owner})
    pins = {}
    for u in tr.UNITS:
        target = d / "components" / (u + ".json")
        lane.write(
            target,
            {
                "owner": owner,
                "block": d.name,
                "plan": pin,
                "unit": u,
                "identity": rr.IDENTITY,
                "result": receipt(u, 0),
            },
        )
        pins[u] = lane.pin(target)
    plan = dict(
        shared,
        block="dec26a-b08",
        component=rr.COMPONENT,
        previous={"block": d.name, "plan": pin, "pins": pins},
    )
    assert rr.parent(tmp_path, plan)[1] == {u: (20, 40) for u in tr.UNITS}
    wrong = deepcopy(plan)
    wrong["previous"]["pins"][tr.UNITS[1]] = "wrong"
    with pytest.raises(AssertionError):
        rr.parent(tmp_path, wrong)
    lane.write(d / "released.json", {"owner": {"pid": 11}})
    with pytest.raises(AssertionError):
        rr.parent(tmp_path, plan)


def test_actual_prefix_to_tail_reuses_saved_menu_and_refuses_corruption(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(tr, "model_context", lambda *args: ("fake", Tokenizer(), 0))
    monkeypatch.setattr(tr, "load_model", lambda *args: object())
    seen = []

    def sample(model, ids, seeds, eos, size, check):
        seen.append(tuple(seeds))
        return [[1, 0] for _ in seeds]

    monkeypatch.setattr(tr, "sample", sample)
    monkeypatch.setattr(g, "roster", lambda root: None)
    n = 269
    unit = tr.UNITS[1]
    cases = [(j * 2, {"text": "sample", "id": str(j)}, False) for j in range(42)]
    monkeypatch.setattr(tr, "menus", lambda roster, study: cases)

    def check():
        pass

    prior = {key: tr.run_model(tmp_path, n, key, cases, check) for key in rr.SCALES}
    monkeypatch.setattr(
        rr, "parent", lambda *args: ({unit: {"models": prior}}, {unit: (20, 22)})
    )
    d = tmp_path / "dec26a-b08"
    d.mkdir()
    plan = {"block": d.name, "previous": {"pins": {unit: "fake"}}}
    before = len(seen)
    result = rr.run(tmp_path, unit, plan, check)
    assert len(seen) == before + 4
    assert not set(seen[:before]) & set(seen[before:])
    assert result["models"]["qwen"]["calls"] == 8

    def forbid(*args):
        pytest.fail("repeated generation")

    monkeypatch.setattr(tr, "load_model", forbid)
    assert result == rr.run(tmp_path, unit, plan, check)
    monkeypatch.setattr(lane, "write", forbid)
    assert result == rr.run(tmp_path, unit, plan, check, audit=True)
    p = tmp_path / "small-cpu-v1/269/smol"
    (p / "00042.json").unlink()
    with pytest.raises(FileNotFoundError):
        rr.run(tmp_path, unit, plan, check, audit=True)
    (p / "00000.json").write_text("changed fixture")
    with pytest.raises(AssertionError):
        rr.run(tmp_path, unit, plan, check)


def test_frozen_verifier_matches_at_full_length_and_still_rejects_bad_data():
    class Counted(Tokenizer):
        calls = 0
        changing = False

        def __len__(self):
            self.calls += 1
            return super().__len__() + int(self.changing and self.calls > 1)

    tok = Counted()
    spec = {"eos": 0}
    requests, ids = tr.encode(tok, 27, 269, {"text": "fixture"}, False)
    values = {}
    for k, tokens in zip(
        requests, ([15] * tr.LIMIT, [2, 0], [0], [7, 6, 0]), strict=True
    ):
        values[k] = {"ids": tokens, "textPin": lane.string_pin(tr.decoded(tok, tokens))}
    rec = {
        "binding": g.h(spec),
        "index": 27,
        "tokensIn": g.h(ids),
        "requests": g.h(list(requests.items())),
        "lengths": dict.fromkeys(requests, 2),
        "values": values,
        "seconds": 1.0,
    }
    args = (rec, spec, "smol", 269, 27, requests, ids, tok)
    expected = tr.verify_menu(*args)
    assert tok.calls == tr.LIMIT + 6
    tok.calls = 0
    assert rr.verify_record(*args) == expected == (0, 4, 1, 1, tr.LIMIT + 6)
    assert tok.calls == 2
    tok.calls, tok.changing = 0, True
    with pytest.raises(ValueError, match="Tokenizer size changed"):
        rr.verify_record(*args)
    tok.changing = False
    first = next(iter(values.values()))
    for bad_id in (-1, 16, True):
        first["ids"][0] = bad_id
        with pytest.raises(AssertionError):
            rr.verify_record(*args)
    first["ids"][0] = 15
    first["textPin"] = "wrong"
    with pytest.raises(AssertionError):
        rr.verify_record(*args)
