"""Offline interruption fixtures. No model, corpus, network or active leases."""

import json
import tempfile
from pathlib import Path

import r43_spark
import word_table_lane as lane


def fixture(root):
    def put(name, value):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf8")
        return lane.pin(path)

    old = {"bootId": "previous"}
    new = {"bootId": "now"}
    plan = {"identity": "mock", "packet": "test", "refs": {}, "scripts": {}}
    parent = "dec21a-g01"
    pin = put(parent + "/plan.json", {**plan, "units": ["B", "A"]})
    launch = {"block": parent, "owner": old, "plan": pin}
    put(parent + "/owner.json", old)
    put(parent + "/launch.json", launch)
    put(parent + "/active.json", {**launch, "unit": "A"})
    b = put("reader/B/arm/rows.jsonl", {"index": 0})
    done = put("results/B.json", {**launch, "result": {"rowsPin": b}})
    binding = put("reader/A/binding.json", {"count": 6})
    protocol = put("reader/A/arm/protocol.json", {})
    put("reader/A/arm/progress.json", {"rows": 1, "valid": 1})
    path = root / "reader/A/arm/rows.jsonl"
    rows = [
        {
            "index": i,
            "id": str(i),
            "binding": protocol,
            "seconds": 1,
            "values": None if i == 1 else [2] * 8,
        }
        for i in range(3)
    ]
    prefix = b"".join(json.dumps(r).encode() + b"\n" for r in rows)
    path.write_bytes(prefix)
    proof = {
        "parentPlan": pin,
        "bReceipt": done,
        "binding": binding,
        "protocol": protocol,
        "prefixPin": lane.pin(path),
        "rows": 3,
        "valid": 2,
    }
    block = "dec21a-g02"
    plan.update(block=block, units=["A"], resume=proof)
    (root / block).mkdir()
    for owner, changes in [
        (old, {}),
        (new, {"rows": 1}),
        (new, {"valid": 3}),
        (new, {"prefixPin": "wrong"}),
        (new, {"bReceipt": "wrong"}),
    ]:
        try:
            r43_spark.check_resume(
                root, {**plan, "resume": {**proof, **changes}}, owner
            )
        except ValueError:
            continue
        raise AssertionError("Unverified restart accepted")
    path.write_bytes(prefix + b'{"index":')
    try:
        r43_spark.check_resume(
            root, {**plan, "resume": {**proof, "prefixPin": lane.pin(path)}}, new
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Torn final row accepted")
    path.write_bytes(prefix)
    r43_spark.check_resume(root, plan, new)
    prior = lane.read(root / block / "recovery.json")
    assert prior["verified"] == proof and prior["previousProgress"]["rows"] == 1
    items = [{"id": str(i)} for i in range(6)]
    durations, valid = r43_spark.rate.prefix(path, items, protocol)
    assert len(durations) == 3 and valid == 2 and path.read_bytes() == prefix


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        fixture(Path(temp))
    print("Verified restart from the full ledger. Six unsafe restarts rejected.")
