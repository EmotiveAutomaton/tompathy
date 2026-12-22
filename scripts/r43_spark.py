"""Single admitted dec21a lane on Spark. Historical snapshots supply code and inputs only."""

import hashlib
import json
import os
import sys
import time
import zipfile
from pathlib import Path

import day_topic_spark as host
import numpy as np
import r43_lock as lock
import rapid_gpu
import w39_rate as rate
import word_table_lane as lane

PINS = {
    "Q78": "0b606fc1386a2b35dbc454f257230bd1d89c219fb92c90550739449823491d42",
    "Q80": "f7840dddadf8e5572d3b961a6b914830cd26133996c2c88bb8ca29e9a432cfe8",
    "Q81": "65201ea5d50106c012a7308c19cf66b9d4ecd56b79a5f9486a49d6d7b40c7de5",
    "Q90": "6edaef6681ebc71c9aeab2c9ffc05b23bcd8d814306874f3008ea072aa834917",
    "Q93": "a26ae6930664631105288d59db2403898c3ac2f9685e25e3a99b88c37370f26b",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def panel(w, job, arm):
    jobdir = w / "jobs" / job
    rapid_gpu.require_pin(jobdir / "done.json", PINS[job])
    path = jobdir / ("B-" + arm)
    meta = lane.read(path / "done.json")
    for f, k in [("protocol.json", "protocolPin"), ("rows.jsonl", "rowsPin")]:
        rapid_gpu.require_pin(path / f, meta[k])
    with (path / "rows.jsonl").open(encoding="utf8") as stream:
        hits = 0
        for i, row in enumerate(map(json.loads, stream)):
            require(
                row["binding"] == meta["protocolPin"] and i == row["index"],
                "Order or binding mismatch",
            )
            hits += row["reason"] is None
            yield row
    require(i + 1 == meta["rows"] and hits == meta["valid"], "Coverage changed")


def prior(w, job, kind):
    path = w / "jobs" / job
    rapid_gpu.require_pin(path / "done.json", PINS[job])
    saved = lane.read(path / "done.json")["arms"]
    arm = saved[kind] if kind in saved else saved["B-" + kind]
    f = path / ("B-" + kind) / "protocol.json"
    rapid_gpu.require_pin(f, arm["protocolPin"])
    protocol = lane.read(f)
    del protocol["inputPin"]
    prompt, schema, _ = rate.protocol(kind)
    require(
        protocol
        == {
            "model": lane.B[0],
            "digest": lane.B[1],
            "prompt": prompt,
            "schema": schema,
            "options": {
                "temperature": 0,
                "seed": 23,
                "num_thread": 3,
                "num_predict": 256,
                "num_ctx": 4096,
            },
            "think": False,
        },
        "Protocol changed",
    )


def battle_items(w):
    from w39_week42_battles import intake

    require(
        (w / "week41/inputs/arena-expanded/source.json").is_file(),
        "Original draw required",
    )
    rows, _, pin = intake(w)
    held = list(panel(w, "Q78", "r42_battle"))
    keys = [r["id"] + "-" + side for r in rows[:300] for side in ("a", "b")]
    require(keys == [r["id"] for r in held], "Gate keys")
    known = {
        r["id"]
        for r in held
        if r["values"] is not None and r["values"]["asks_back"] in ("yes", "no")
    }
    require(len(known) == 465, "Gate coverage")
    items = [
        {"id": r["id"] + "-" + side, "text": r[side]}
        for r in rows
        for side in ("a", "b")
        if r["id"] + "-" + side not in known
    ]
    np.random.default_rng(0).shuffle(items)
    return items, {"draw": pin, "prior": len(known), "missingGate": 600 - len(known)}


def talk_items(w, check):
    from day_archive_jobs import AREA, FILES, WIKI
    from w39_week41_gpu import talk_reader_key

    archive = AREA / WIKI
    rapid_gpu.require_pin(archive, FILES[WIKI])
    # Use coverage only. No answer field enters sampling.
    known = set()
    for job in ("Q80", "Q81", "Q93"):
        prior(w, job, "features")
        known.update(r["id"] for r in panel(w, job, "features") if r["reason"] is None)
    tiers = [[], []]
    with zipfile.ZipFile(archive) as z, z.open("wiki-corpus/utterances.jsonl") as f:
        for i, r in enumerate(map(json.loads, f)):
            if i % 4096 == 0:
                check()
            k = talk_reader_key(r["id"])
            if k not in known:
                tiers[int(r["reply-to"] is None)].append({"id": k, "text": r["text"]})
    require(
        i + 1 == 391294 and sum(map(len, tiers)) + len(known) == 391294, "Talk coverage"
    )
    for tier in tiers:
        np.random.default_rng(0).shuffle(tier)
    return tiers[0] + tiers[1], {
        "archive": FILES[WIKI],
        "prior": len(known),
        "replies": len(tiers[0]),
        "rest": len(tiers[1]),
    }


def reader(w, root, job, guard):
    kind, source = {"B": ("r43_asks_back", "Q90"), "A": ("features", "Q93")}[job]
    prior(w, source, kind)
    items, proof = battle_items(w) if job == "B" else talk_items(w, guard.check)
    dest = root / "reader" / job
    dest.mkdir(parents=True, exist_ok=True)
    keys = [r["id"] for r in items]
    require(
        len(keys) == len(set(keys)) and len(keys) == (39535 if job == "B" else 158929),
        "Unexpected reader roster",
    )
    manifest = dict(
        identity=lock.IDENTITY,
        job=job,
        sourceReceipt=PINS[source],
        seed=0,
        count=len(keys),
        order=hashlib.sha256("\n".join(keys).encode()).hexdigest(),
        texts=hashlib.sha256(
            b"".join(hashlib.sha256(r["text"].encode()).digest() for r in items)
        ).hexdigest(),
        **proof,
    )
    for f, value in [("roster.json", keys), ("binding.json", manifest)]:
        if (dest / f).exists():
            require(lane.read(dest / f) == value, "Resume input drift")
        else:
            lane.write(dest / f, value)
    guard.check()
    result = rate.arm(w, dest / "arm", items, "B", kind, guard)
    require(
        result["rows"] == len(keys)
        and result["rowsPin"] == lane.pin(dest / "arm/rows.jsonl"),
        "Reader ledger mismatch",
    )
    return dict(**result, binding=lane.pin(dest / "binding.json"), **proof)


def check_resume(root, plan, owner):
    """Admit A alone after a reboot, under the GPU lease and a fresh block."""
    proof = plan["resume"]
    parent = root / "dec21a-g01"
    require(plan["block"] != parent.name and plan["units"] == ["A"], "Resume A only")
    rapid_gpu.require_pin(parent / "plan.json", proof["parentPlan"])
    original = lane.read(parent / "plan.json")
    original_owner = lane.read(parent / "owner.json")
    launch = lane.read(parent / "launch.json")
    active = lane.read(parent / "active.json")
    require(
        original["identity"] == plan["identity"]
        and original["packet"] == plan["packet"]
        and original["refs"] == plan["refs"]
        and original["units"] == ["B", "A"]
        and original_owner == launch["owner"] == active["owner"]
        and launch["plan"] == active["plan"] == proof["parentPlan"]
        and active["unit"] == "A"
        and original_owner["bootId"] != owner["bootId"],
        "Original worker did not end on the previous boot",
    )
    for name, pin in original["scripts"].items():
        rapid_gpu.require_pin(parent / name, pin)
    completed = root / "results/B.json"
    rapid_gpu.require_pin(completed, proof["bReceipt"])
    saved = lane.read(completed)
    require(
        saved["block"] == parent.name
        and saved["owner"] == original_owner
        and saved["plan"] == proof["parentPlan"],
        "Invalid B handoff",
    )
    rapid_gpu.require_pin(root / "reader/B/arm/rows.jsonl", saved["result"]["rowsPin"])
    folder = root / "reader/A"
    arm = folder / "arm"
    require(
        not (root / "results/A.json").exists() and not (arm / "done.json").exists(),
        "A is complete",
    )
    rapid_gpu.require_pin(folder / "binding.json", proof["binding"])
    rapid_gpu.require_pin(arm / "protocol.json", proof["protocol"])
    rows = arm / "rows.jsonl"
    rapid_gpu.require_pin(rows, proof["prefixPin"])
    with rows.open("rb") as stream:
        count = valid = 0
        for line in stream:
            require(line.endswith(b"\n"), "Incomplete ledger row")
            item = json.loads(line)
            require(
                item["index"] == count and item["binding"] == proof["protocol"],
                "Prefix order or binding changed",
            )
            count += 1
            valid += item["values"] is not None
    require(
        0 < count == proof["rows"] < lane.read(folder / "binding.json")["count"]
        and valid == proof["valid"]
        and lane.read(arm / "progress.json")["rows"] <= count,
        "Resume coverage changed",
    )
    # reader() reconstructs the exact roster and rate.arm checks every ID before
    # appending. Preserve the previous progress marker separately from that log.
    lane.write(
        root / plan["block"] / "recovery.json",
        {
            "owner": owner,
            "previousOwner": original_owner,
            "previousProgress": lane.read(arm / "progress.json"),
            "verified": proof,
        },
    )


def run(root, block):
    w = root.parent.parent / "week-20261129"
    out = root / block
    plan = lane.read(out / "plan.json")
    require(
        plan["block"] == block
        and plan["packet"] == lock.PACKET
        and plan["identity"] == lock.IDENTITY,
        "Plan mismatch",
    )
    for f, h in plan["scripts"].items():
        rapid_gpu.require_pin(out / f, h)
    gpu = plan["lane"] == "gpu"
    require(
        (gpu and plan["units"] == (["A"] if "resume" in plan else ["B", "A"]))
        or (plan["lane"] == "cpu" and all(x.startswith("TP") for x in plan["units"])),
        "Lane mismatch",
    )
    lock.check(root, block, [w])
    os.umask(0o077)
    if not gpu:
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    shared = rapid_gpu.lock_path(w) if gpu else host.LOCK
    owner = lane.identity()
    started = time.time()

    class Controls:
        def check(self):
            lock.check(
                root,
                block,
                [
                    w,
                    w / "week42",
                    host.DAY,
                    host.OLD,
                    *(
                        w.parent / x
                        for x in (
                            "week-20261122",
                            "person-teacher-20261121",
                            "person-teacher-20261121/cb",
                            "word-table-20261120",
                        )
                    ),
                ],
            )
            thermal.check()
            if host.available() < 8:
                raise lane.Busy("Spark RAM floor")

    controls = Controls()
    with lane.lease(shared):
        require(not (out / "owner.json").exists(), "Block already ran")
        lane.write(out / "owner.json", owner)
        try:
            if host.available() < 14 or host.c_resident():
                raise lane.Busy("Spark admission")
            with lane.core.Guard(out, 0, deadline=float("inf")) as thermal:
                if gpu and "resume" in plan:
                    controls.check()
                    check_resume(root, plan, owner)
                for unit in plan["units"]:
                    controls.check()
                    dest = root / "results" / (unit + ".json")
                    require(not dest.exists(), "Completed unit")
                    begin = time.time()
                    lane.write(
                        out / "active.json",
                        {
                            "unit": unit,
                            "started": begin,
                            "owner": owner,
                            "plan": lane.pin(out / "plan.json"),
                        },
                    )
                    if gpu:
                        res = reader(w, root, unit, controls)
                    else:
                        import r43_b

                        res = r43_b.compute(w, root, unit, controls.check)
                    controls.check()
                    lane.write(
                        dest,
                        {
                            "identity": lock.IDENTITY,
                            "block": block,
                            "unit": unit,
                            "owner": owner,
                            "plan": lane.pin(out / "plan.json"),
                            "started": begin,
                            "ended": time.time(),
                            "result": res,
                        },
                    )
            lane.write(
                out / "done.json",
                {"owner": owner, "started": started, "ended": time.time()},
            )
        except BaseException as exc:
            lane.write(
                out / "failed.json",
                {"owner": owner, "error": type(exc).__name__, "at": time.time()},
            )
            raise
        finally:
            lane.write(out / "exiting.json", {"owner": owner, "at": time.time()})


if __name__ == "__main__":
    folder = Path(sys.argv[1]) / sys.argv[2]
    try:
        run(Path(sys.argv[1]), sys.argv[2])
    finally:
        if (folder / "exiting.json").exists() and lane.read(folder / "exiting.json")[
            "owner"
        ] == lane.identity():
            lane.write(
                folder / "released.json", {"owner": lane.identity(), "at": time.time()}
            )
