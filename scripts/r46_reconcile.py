"""Verify the two closed Spark ledgers in place. No model API, material or keys returned."""

import hashlib
import json
import math
from pathlib import Path

import r46_gpu as g
import word_table_lane as lane
from r46_lock import IDENTITY, seed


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
    assert (out / "done.json").is_file() and (out / "released.json").is_file()
    plan = lane.read(out / "plan.json")
    assert plan["identity"] == IDENTITY and plan["units"] == ["Q105", "G86"]
    assert lane.pin(Path(g.__file__)) == plan["scripts"]["r46_gpu.py"]
    g.validate(root, plan["gatePins"])
    cases = g.roster(root)
    assert len(cases) == 2831
    data = []
    ans = {}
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
        assert all(math.isclose(summary[k], v) for k, v in totals.items())
        assert totals["calls"] == (12522 if generating else 5662)
        ans[u] = {
            **totals,
            "ledger": summary["ledger"],
            "slotPin": hashes.hexdigest(),
            "rows": len(lines),
        }
    return ans
