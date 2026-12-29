"""Round 47. Extend a passing synthetic bank without regenerating the prefix."""

import hashlib
import importlib.util
from pathlib import Path

import numpy as np
import word_table_lane as lane


def load_source(root, tag, unit, filename):
    verified = lane.read(root / (tag + "-verified.json"))
    assert verified["ok"] and verified["nativeExited"]
    record, h = verified["results"][unit]
    assert lane.pin(root / "results" / (unit + ".json")) == h
    assert record["result"]["passed"]
    path = root / tag / "snapshot" / filename
    assert lane.pin(path) == verified["plan"]["scripts"][filename]
    spec = importlib.util.spec_from_file_location("parent_cal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, record["result"], h, lane.pin(path)


def run(root, name, check):
    room = name == "TP276-deep"
    assert room or name == "TP278-deep"
    unit = name[:5] + "-cal"
    block, fn, src = (
        ("dec28a-w05", "r47_rooms.py", "room-controls")
        if room
        else ("dec28a-w06", "r47_transport.py", "transfer-controls")
    )
    snapshot, rec, parent, pin = load_source(root, block, unit, fn)
    folder = root / (src + "-additional")
    folder.mkdir(exist_ok=True)
    out = Path(__file__).resolve().parents[1]
    rows = []
    bank = hashlib.sha256()
    for i in range(1000):
        check()
        if i == 200:
            assert bank.hexdigest() == rec["pin" if room else "bank"]
        f = ((root / src) if i < 200 else folder) / f"{i:04}.json"
        if i >= 200 and not f.exists():
            values = (
                snapshot.panel(i)
                if room
                else [snapshot.world(i, False), snapshot.world(i, True)]
            )
            lane.write(f, {"index": i, "operator": pin, "rows": values})
        item = lane.read(f)
        if room and i < 200:
            assert item["script"] == pin
            v = item["row"]
        else:
            assert item["operator"] == pin and item["index"] == i
            v = item["rows"]
        if room:
            assert v["index"] == i and v["opening"] == 0
            rows.append([int(v[k][0]) for k in ("solo", "yoked", "planted")])
        else:
            a = np.array(v)
            assert a.shape == (2, 2, 2) and np.isfinite(a).all()
            z = a[:, 0] > 1.96 * a[:, 1]
            rows.append([int(z[0].all()), int(z[0, 0]), int(z[0, 1]), int(z[1, 0])])
        bank.update(lane.pin(f).encode())
        if i >= 200 and i % 10 == 0:
            lane.write(out / "progress.json", {"unit": name, "completed": i + 1})
    data = np.array(rows)
    return {
        "parent": parent,
        "operator": pin,
        "bank": bank.hexdigest(),
        "n": 1000,
        "names": ["solo", "yoked", "planted"]
        if room
        else ["jointNull", "rankNull", "fullNull", "planted"],
        "original": data[:200].sum(0).tolist(),
        "added": data[200:].sum(0).tolist(),
        "total": data.sum(0).tolist(),
    }
