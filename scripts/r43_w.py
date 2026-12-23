"""Workstation, one counted process. Never acquires the workstation GPU."""

import csv
import hashlib
import itertools
import json
import os
import runpy
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import r43_lock as lock
import r43_tempo
import word_table_lane as lane
from rapid_gpu import require_pin
from tompathy_engine.eval.back_half.resources import benchmark_priority, guard


def menus(w, check):
    from w39_dec18b_rank import feature_table
    from w39_dec18b_selector import key, records

    rows = records(w)
    table = feature_table(w, check)
    assert len(rows) == 7334 and sum(bool(r["y"]) for r in rows) == 5699
    cells = np.zeros((5, 5), int)
    by = defaultdict(list)
    for i, r in enumerate(rows):
        assert table[r["prefix"]].shape == (434,) and len(r["menu"]) == 5
        for t in r["menu"]:
            assert t in table
        by[r["session"]].append(i)
    # "end" is session end. The next stored eligible prefix in this same
    # session is the observed successor. A tied timestamp has no strict order.
    transitions = []
    for g in by.values():
        ix = sorted(g, key=lambda j: rows[j]["open"])
        counts = Counter(rows[j]["open"] for j in ix)
        for i, j in itertools.pairwise(ix):
            r = rows[i]
            s = rows[j]
            assert r["user"] == s["user"] and r["task"] == s["task"]
            if s["open"] > r["open"] and counts[s["open"]] == counts[r["open"]] == 1:
                transitions.append((i, j))
                cells[
                    key("dec19c/author/" + r["user"]) % 5, key("G72:" + r["task"]) % 5
                ] += 1
    people = {rows[i]["user"] for i, j in transitions}
    # Suppress the intersections. Even a whole writer fold may have fewer than eleven.
    return (
        {
            "eligible": len(rows),
            "selected": 5699,
            "dismissed": 1635,
            "enrolled": 61,
            "users": len({r["user"] for r in rows}),
            "sessions": len(by),
            "transitions": len(transitions),
            "writers": len(people),
            "occupied": int((cells > 0).sum()),
            "buckets": [5, 5],
            "source": lane.pin(w / "cards/TP215-bind/menus.jsonl"),
            "vectors": lane.pin(w / "jobs/G68/done.json"),
            "width": 384,
            "channels": "G68 stored",
            "censored": len(rows) - len(transitions),
        },
        rows,
        table,
        transitions,
    )


def negotiation(w, check):
    src = w.parent / "readers/data/casino/data/casino.json"
    require_pin(src, lane.read(w / "cards/TP198-bind/result.json")["sourcePin"])
    # Project only annotated conversations, task allocations and the two value orders.
    with sqlite3.connect(":memory:") as db:
        sql = """with eligible as materialized (select key,value from json_each(?) where json_array_length(value,'$.annotations')>0)
        select key,json_extract(value,'$.participant_info.mturk_agent_1.value2issue'),
        json_extract(value,'$.participant_info.mturk_agent_2.value2issue'),
        json_extract(value,'$.chat_logs'),json_extract(value,'$.annotations') from eligible order by key"""
        subset = list(db.execute(sql, (src.read_text("utf8"),)))
    assert len(subset) == 396
    records = {}
    points = []
    expected = []
    items = ["Food", "Water", "Firewood"]
    roles = ["mturk_agent_1", "mturk_agent_2"]
    for i, a, b, log, ann in subset:
        orders = [
            [items.index(q[r]) for r in ["High", "Medium", "Low"]]
            for q in [json.loads(a), json.loads(b)]
        ]
        assert all(sorted(z) == [0, 1, 2] for z in orders)
        dollars = 5 - np.argsort(orders, axis=1)
        offer = None
        agreed = None
        turns = []
        first = None
        for z in json.loads(log):
            who = roles.index(z["id"])
            kind = z["text"]
            if not z["task_data"]:
                expected.append((i, who))
                turns.append((who, kind))
            elif kind == "Submit-Deal":
                if first is None:
                    first = len(turns)
                allocation = z["task_data"]["issue2youget"]
                amounts = np.array([int(allocation[k]) for k in items])
                assert np.all((amounts >= 0) & (amounts <= 3))
                offer = amounts if who == 0 else 3 - amounts
            elif kind == "Accept-Deal":
                assert offer is not None and agreed is None
                agreed = [int(offer @ dollars[0]), int((3 - offer) @ dollars[1])]
                points.append(sum(agreed))
        records[i] = {
            "order": orders,
            "points": agreed,
            "turns": turns,
            "annotations": json.loads(ann),
            "first": len(turns) if first is None else first,
        }
    folder = w / "leg40/inputs/Q62-source"
    require_pin(
        folder / "done.json",
        lane.read(w / "cards/TP197-bind/result.json")["tables"]["Q62"],
    )
    selected = []
    vec = []
    for file, pin in sorted(lane.read(folder / "done.json")["batches"].items()):
        check()
        p = folder / file
        require_pin(p, pin)
        with np.load(p, allow_pickle=False) as z:
            ids = z["who"]
            keep = np.isin(ids[:, 0], list(records))
            if keep.any():
                selected.extend(map(tuple, ids[keep]))
                vec.extend(z["x"][keep])
    assert expected == selected and len(expected) == 4618 and np.isfinite(vec).all()
    ix = 0
    for r in records.values():
        n = len(r["turns"])
        r["x"] = np.array(vec[ix : ix + n])
        ix += n
    return {
        "dialogues": len(records),
        "turns": len(expected),
        "agreements": len(points),
        "joint": float(np.mean(points)),
        "source": lane.pin(src),
        "vectors": lane.pin(folder / "done.json"),
        "width": len(vec[0]),
        "orders": sum(len(r["order"]) for r in records.values()),
    }, list(records.values())


def recalled(w):
    from w39_event import GEN

    data = w.parent / "person-teacher/cb"
    require_pin(
        data / "isear-meta.json",
        lane.read(w / "cards/TP175-bind/result.json")["sourcePin"],
    )
    require_pin(
        data / "isear.json",
        lane.read(w / "cards/TP175-event/result.json")["pins"]["reports"],
    )
    src = w.parent / "readers/data/crowd-enVent2023/corpus/crowd-enVent_generation.tsv"
    require_pin(src, GEN)
    with src.open(encoding="utf8", newline="") as f:
        lines = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        cols = next(lines)
        a, b, c = [cols.index(k) for k in ("prolific_id", "emotion", "generated_text")]
        first = [
            (hashlib.sha256(r[a].encode()).digest(), r[b].lower(), r[c]) for r in lines
        ]
    with sqlite3.connect(":memory:") as db:
        meta = list(
            db.execute(
                "select json_extract(value,'$[0]'),json_extract(value,'$[1]'),json_extract(value,'$[4]') from json_each(?) order by key",
                ((data / "isear-meta.json").read_text("utf8"),),
            )
        )
    second = []
    for (k, u, y), row in zip(meta, lane.read(data / "isear.json"), strict=True):
        assert k == row["id"]
        second.append((u, str(y), row["text"]))
    return first, second


def bind243(w):
    r43_tempo.fixture()
    result = {}
    for name, rows, n in zip(
        ["first", "second"], recalled(w), [6600, 7666], strict=True
    ):
        assert len(rows) == n
        by = defaultdict(set)
        f = Counter()
        for u, y, _ in rows:
            by[u].add(y)
            f[y] += 1
        result[name] = {
            "n": n,
            "people": len(by),
            "multiple": sum(len(z) > 1 for z in by.values()),
            "labels": dict(f),
        }
    result["splitter"] = lane.pin(r43_tempo.__file__)
    return result


def compute(w, root, name, check):
    if name == "TP241-swap":
        from r43_swap import run_swap

        return run_swap(root, check)
    if name == "TP241-veto":
        from r43_veto import run_veto

        return run_veto(root, check)
    if name == "TP241-fixed":
        from r43_fixed import run_fixed

        return run_fixed(root, check)
    if name in ("TP241-incentives", "TP243-lines"):
        from r43_sensitivity import sensitivity

        return sensitivity(w, root, name, check, recalled)
    if name in (
        "TP241-243-check",
        "TP241-frontier",
        "TP241-ask",
        "TP243-ends",
        "TP243-opening",
    ):
        from r43_extensions import extension

        return extension(w, root, name, check, recalled)
    if name in ("TP240-cal", "TP240-cal-deep"):
        from r43_menu import calibration

        return calibration(w, root, check, menus, name.endswith("deep"))
    if name == "TP240-bind":
        return menus(w, check)[0]
    if name == "TP241-bind":
        return negotiation(w, check)[0]
    if name == "TP243-bind":
        return bind243(w)
    if name in ("TP243-first", "TP243-second"):
        from r43_event import event

        return event(w, root, name, check, recalled)
    if name == "TP238-session-bind":
        from r43_event import session

        return session(w, root, check)
    if name == "TP244":
        from r43_demo import run as demo

        return demo(root, check)
    if name.startswith("TP241-"):
        from r43_trade import run as trade

        return trade(w, root, name, check, negotiation)
    raise ValueError(name)


def run(block, units):
    benchmark_priority(1)
    w = Path(".local/week-20261129").resolve()
    root = w.parent / lock.IDENTITY
    sl = Path("../SoundingLine/sounding-line").resolve()
    out = root / block
    assert block.startswith("dec21a-w") and units and os.name == "nt"
    lock.check(root, block, [w])
    out.mkdir()
    (root / "results").mkdir(exist_ok=True)
    plan = {
        "identity": lock.IDENTITY,
        "block": block,
        "units": units,
        "owner": lane.identity(),
        "packet": lock.PACKET,
        "scripts": {
            p.name: lane.pin(p)
            for p in [
                *Path(__file__).parent.glob("r43_*.py"),
                Path("scripts/engine-two-day-job.py"),
            ]
        },
    }
    lane.write(out / "plan.json", plan)
    lease = runpy.run_path("scripts/engine-two-day-job.py")["lease"]

    def check():
        lock.check(
            root, block, [w, w / "week42", w.parent / "bench", w.parent / "word-table"]
        )
        guard()

    with lease(sl, out, card="ToMpathy-" + block):
        for name in units:
            check()
            dest = root / "results" / (name + ".json")
            if name == "TP240-bind" and block == "dec21a-w02":
                dest = out / "TP240-bind.json"
            assert not dest.exists()
            t = time.time()
            lane.write(out / "active.json", {"unit": name, "started": t})
            try:
                result = compute(w, root, name, check)
            except Exception as exc:
                lane.write(
                    out / "failed.json", {"unit": name, "error": type(exc).__name__}
                )
                raise
            check()
            lane.write(
                dest,
                {
                    "identity": lock.IDENTITY,
                    "block": block,
                    "owner": plan["owner"],
                    "plan": lane.pin(out / "plan.json"),
                    "unit": name,
                    "started": t,
                    "ended": time.time(),
                    "result": result,
                },
            )
            print(name, result, flush=True)
        lane.write(out / "done.json", {"owner": plan["owner"], "ended": time.time()})


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
