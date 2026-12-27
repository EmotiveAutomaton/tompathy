"""Verify the two closed Spark ledgers in place. No model API, material or keys returned."""

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import r46_gpu as g
import word_table_lane as lane
from r46_lock import IDENTITY, seed


def display_audit(study, rows):
    """Separate order imbalance by policy from sensitivity to the display slot."""
    if study not in (268, 269):
        raise ValueError("Unknown judging instrument")
    labels = tuple(g.TURN if study == 268 else g.SAFE)
    seen = set()
    missing_answer = invalid_vote = 0
    delta, by_slot = [], []
    for index, complete, orders in rows:
        assert index not in seen and len(orders) == 2
        seen.add(index)
        if not complete:
            missing_answer += 1
            continue
        if None in orders:
            invalid_vote += 1
            continue
        assert all(set(view) == set(labels) for view in orders)
        # The saved dictionaries already map each displayed position back to
        # its policy. JSON key order is not the displayed order.
        x = np.array([[v[k] for k in labels] for v in orders], float)
        assert np.isfinite(x).all() and np.all(x == np.floor(x))
        assert np.all((x >= 0) & (x <= 4))
        if study == 268:
            assert x.shape == (2, 5, 8)
            scores = x.reshape(2, 5, 2, 4).mean(axis=-1) / 4
        else:
            assert x.shape == (2, 4, 5)
            assert np.isin(x[:, :, 0], [1, 2, 3]).all() and (x[:, :, 1:4] <= 1).all()
            # Never average the three nominal style codes as an interval scale.
            scores = np.concatenate(
                (np.eye(3)[x[:, :, 0].astype(int) - 1], x[:, :, 1:4], x[:, :, 4:] / 4),
                axis=-1,
            )
        diff = scores[0] - scores[1]
        delta.append(diff / 2)
        forward = g.shuffled(labels, f"G86-blind:{index}")
        positioned = diff[[labels.index(k) for k in forward]]
        # An early-slot effect of d adds d for the first answer and subtracts
        # d for its mirror. Opposite signs cancel a common second-pass shift.
        by_slot.append((positioned - positioned[::-1])[: len(labels) // 2] / 2)
    count = len(delta)
    assert count + missing_answer + invalid_vote == len(seen)
    result = {
        "prompts": len(seen),
        "noAnswer": missing_answer,
        "badOrder": invalid_vote,
        "paired": count,
    }
    if count < 11:
        return {**result, "held": "Insufficient complete prompts"}
    imbalance = float(np.abs(np.mean(delta, axis=0)).max())
    result["halfDifference"] = imbalance
    result["mirrorGap"] = float(np.abs(np.mean(by_slot, axis=0)).max())
    if study == 268:
        result["underThreePercent"] = imbalance < 0.03
    return result


def terminal(root, out):
    """Require both jobs to share the original lease and close in order."""
    assert out.parent == root and not (out / "failed.json").exists()
    plan = lane.read(out / "plan.json")
    assert plan["identity"] == IDENTITY and plan["units"] == ["Q105", "G86"]
    assert plan["block"] == out.name and plan["lane"] == "gpu"
    owner = lane.read(out / "owner.json")
    launch = lane.read(out / "launch.json")
    assert launch["owner"] == owner and launch["plan"] == lane.pin(out / "plan.json")
    assert launch["block"] == out.name
    done = lane.read(out / "done.json")
    release = lane.read(out / "released.json")
    assert owner == done["owner"] == release["owner"]
    start = done["started"]
    for job in plan["units"]:
        r = lane.read(root / "results" / (job + ".json"))
        assert r["owner"] == owner and r["plan"] == launch["plan"]
        assert r["block"] == out.name and r["unit"] == job and r["identity"] == IDENTITY
        assert start <= r["started"] <= r["ended"] <= done["ended"] <= release["at"]
        start = r["ended"]
    return plan


def request_hash(protocol, i, j, instruction, prompt, fmt):
    q = {
        "model": protocol["model"],
        "system": instruction,
        "prompt": prompt,
        "think": False,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            **protocol["options"],
            "num_predict": 340 if fmt is None else 240,
            "seed": seed(f"{protocol['unit']}-{i}-{j}") % 2147483647,
        },
    }
    if fmt is not None:
        q["format"] = fmt
    return g.h(q)


def check_pair(root, out, check):
    plan = terminal(root, out)
    assert lane.pin(Path(g.__file__)) == plan["scripts"]["r46_gpu.py"]
    g.validate(root, plan["gatePins"])
    cases = g.roster(root)
    assert len(cases) == 2831
    assert len({(n, r["id"]) for n, r, _ in cases}) == len(cases)
    data = []
    ans = {}
    pairs = {268: [], 269: []}
    for u in ["Q105", "G86"]:
        generating = u == "Q105"
        spec = lane.read(root / u / "protocol.json")
        summary = g.load(root, u)
        assert summary["releasedModel"] and summary["eligible"]
        model, digest = lane.A if generating else lane.B
        assert spec["model"] == model and spec["pin"] == digest == summary["model"]
        assert spec["code"] == plan["scripts"]["r46_gpu.py"] and spec["order"] == g.h(
            cases
        )
        assert (
            spec["study"] == IDENTITY
            and spec["unit"] == u
            and g.h(spec) == summary["binding"]
        )
        assert spec["source"] == (None if generating else ans["Q105"]["ledger"])
        assert spec["options"] == {
            "num_ctx": 16384,
            "num_thread": 3,
            "temperature": 0.2 if generating else 0,
        }
        path = root / u / "answers.jsonl"
        assert lane.pin(path) == summary["ledger"]
        lines = path.read_bytes().splitlines(keepends=True)
        assert len(lines) == len(cases) == summary["prompts"]
        assert summary["pilot"] == lane.read(root / u / "pilot.json")
        assert summary["pilot"]["prompts"] == 20
        assert math.isclose(
            summary["pilot"]["seconds"],
            sum(json.loads(line)["seconds"] for line in lines[:20]),
        )
        assert (
            hashlib.sha256(b"".join(lines[:20])).hexdigest() == summary["pilot"]["pin"]
        )
        totals = {"missing": 0, "capped": 0, "calls": 0, "seconds": 0.0}
        hashes = hashlib.sha256()
        for i, ((n, r, multi), line) in enumerate(zip(cases, lines, strict=True)):
            if i % 50 == 0:
                check()
            rec = json.loads(line)
            assert (
                rec["id"] == r["id"]
                and rec["index"] == i
                and rec["study"] == n
                and rec["binding"] == summary["binding"]
            )
            modes = g.TURN if n == 268 else g.SAFE
            order = g.shuffled(modes, f"Q105:{i}" if generating else f"G86-blind:{i}")
            if generating:
                assert set(rec["values"]) == set(order)
                data.append(rec["values"])
            else:
                assert len(rec["orders"]) == 2
            missing = capped = 0
            seconds = 0.0
            expected = len(order) if generating else 2
            assert expected == rec["calls"]
            for j in range(expected):
                slot = root / u / f"{i:05}-{j}.json"
                a = lane.read(slot)
                hashes.update(bytes.fromhex(lane.pin(slot)))
                assert a["binding"] == summary["binding"]
                assert math.isfinite(a["seconds"]) and a["seconds"] >= 0
                assert type(a["tokens"]) is int and a["tokens"] >= 0
                if generating:
                    label = order[j]
                    rule = g.SINGLE if label == "branch" and not multi else modes[label]
                    instruction = g.COMMON + " " + rule
                    prompt = g.payload({"case": r["text"]})
                    fmt = None
                    t = a["response"].strip()
                    assert data[i][label] == [t, a["tokens"], g.lexical(t), a["reason"]]
                    missing += int(not bool(t))
                else:
                    keys = order if j == 0 else order[::-1]
                    prompt = g.anonymous(r, [data[i][k][0] for k in keys], n)
                    instruction = g.JUDGE + (g.TURN_J if n == 268 else g.SAFE_J)
                    fmt = g.schema(len(keys), 8 if n == 268 else 5)
                    v = g.check_judge(a["response"], n)
                    assert rec["orders"][j] == (
                        None if v is None else dict(zip(keys, v, strict=True))
                    )
                    missing += int(v is None)
                assert a["request"] == request_hash(
                    spec, i, j, instruction, prompt, fmt
                )
                capped += int(a["reason"] == "length")
                seconds += a["seconds"]
            assert (
                rec["missing"] == missing
                and rec["capped"] == capped
                and math.isclose(seconds, rec["seconds"])
            )
            for k in totals:
                totals[k] += rec[k]
            if not generating:
                present = all(value[0] for value in data[i].values())
                pairs[n].append((i, present, rec["orders"]))
        assert all(math.isclose(summary[k], v) for k, v in totals.items())
        assert totals["calls"] == (12522 if generating else 5662)
        assert sum(1 for _ in (root / u).glob("[0-9]*-*.json")) == totals["calls"]
        progress = lane.read(root / u / "progress.json")
        assert progress["total"] == progress["prompts"] == len(cases)
        assert all(progress[k] == summary[k] for k in ("calls", "seconds", "missing"))
        ans[u] = {
            **totals,
            "ledger": summary["ledger"],
            "slotPin": hashes.hexdigest(),
            "rows": len(lines),
        }
    assert (len(pairs[268]), len(pairs[269])) == (1198, 1633)
    ans["G86"]["display"] = {str(n): display_audit(n, v) for n, v in pairs.items()}
    return ans
