"""Bidirectional transfer of the saved continuous and sparse dictionaries. No new fit."""

import time
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec19c import CACHE, CARRY, artifact, digest
from w39_dec19c_data import SOURCES, tap_files, tapped
from w39_dec19c_dictionary import cells_for, predict
from w39_dec19c_geometry import match, progress
from w39_dec19c_transport import dictionary


def refs(w, name):
    assert fixture()
    files = tap_files(w)
    layer, jobs = CARRY[name]
    for n, job in jobs:
        z = lane.read(w / CACHE / f"W{n}.json")
        assert (
            z["gpuFreeAtVerification"]
            and z["state"]["released"]
            and not z["state"]["native"]
        )
        record = z["results"][job]
        v = record["value"]
        assert v["view"] == 1 and v.get("layer", 4) == layer and not v["outerRead"]
        p = f"jobs/{job}/"
        assert record["pin"] == lane.pin(w / p / "done.json")
        index = lane.read(w / CACHE / f"{n}-gpu-check.json")[job]
        assert index["pin"] == v["index"] == lane.pin(w / p / "index.json")
        assert index["files"] == 2 * (len(cells_for(job)) + 3)
        files.extend([p + "done.json", p + "index.json"])
    return files


def score(x, own, other, method, s):
    c, mu = own
    outside, origin = other
    assert c.shape == outside.shape and mu.shape == origin.shape
    den = np.square(x - mu).sum()
    assert den > 0

    def get(a, m):
        v = x - m
        p = predict(v, a, method, s)
        if s:
            assert (p >= 0).all() and ((p > 0).sum(1) <= s).all()
        return 1 - float(np.square(v - p @ a).sum() / den)

    native = get(c, mu)
    raw = get(outside, origin)
    local = get(outside, mu)
    sim = match(c, outside, "PCA" if s == 0 else method)
    return [
        native,
        raw,
        local,
        raw - native,
        local - native,
        float(np.median(sim)),
        float(np.min(sim)),
    ]


def fixture():
    a = np.eye(3)[:2]
    x = np.vstack([a, -a])
    mu = np.zeros(3)
    v = score(x, (a, mu), (-a, np.array([0.0, 0.0, 2.0])), "linear", 0)
    np.testing.assert_allclose(v, [1, -3, 1, -4, 0, 1, 1], atol=1.0e-8)
    v = score(x, (a, mu), (a[::-1], mu), "sparse", 1)
    np.testing.assert_allclose(v, [0.5, 0.5, 0.5, 0, 0, 1, 1], atol=1.0e-8)
    for _, jobs in CARRY.values():
        params = [p for _, job in jobs for p in cells_for(job)]
        assert len(set(params)) == len(params) == 1680
        assert set(params) == set(cells_for("G80-early"))
    return True


def inventory(w, name, code):
    layer, jobs = CARRY[name]
    pairs = {}
    keys = []
    for _, job in jobs:
        p = w / "jobs" / job
        item = lane.read(p / "done.json")
        keys.append(lane.pin(p / "index.json"))
        assert keys[-1] == item["index"] and layer == item.get("layer", 4)
        idx = {k: (s, t) for k, s, t in lane.read(p / "index.json")}
        for pos, (k, method, s, f, start) in enumerate(cells_for(job), 3):
            key = f"{method}-{k}-{s}-{f}-{start}"
            assert key not in pairs
            links = [
                (p / f"{src}-{pos:04d}", *idx[f"{src}-{pos:04d}"]) for src in SOURCES
            ]
            pairs[key] = ((k, method, s), f, links)
    assert len(pairs) == 1680
    return digest([name, code, keys]), pairs


def run(w, name, dest, check):
    import psutil

    assert fixture()
    layer = CARRY[name][0]
    data = {src: tapped(w, src, check, 1, layer) for src in SOURCES}
    guard, pairs = inventory(w, name, lane.pin(__file__))

    def evaluate(tag):
        (k, method, s), f, links = pairs[tag]
        basis = []
        expected = []
        for path, sidecar, pin in links:
            p = path.with_suffix(".json")
            assert lane.pin(p) == sidecar
            z = lane.read(p)
            assert z["pin"] == pin
            expected.append(z["metrics"]["explained"])
            basis.append(dictionary(path.with_suffix(".npz"), pin))
        rows = []
        for j, src in enumerate(SOURCES):
            check()
            x, g = data[src]
            dev = (g % 5 != f) & (g // 5 % 5 == 0)
            train = (g % 5 != f) & ~dev
            assert basis[j][0].shape == (k, 384)
            np.testing.assert_allclose(
                basis[j][1], x[train].mean(0), rtol=1.0e-6, atol=1.0e-6
            )
            row = score(x[dev], basis[j], basis[1 - j], method, s)
            assert abs(row[0] - expected[j]) < 2.0e-6
            rows.append(row)
        return rows

    index = []
    values = defaultdict(list)
    pilots = []

    def pilot(seed):
        rng = np.random.default_rng(192258 + seed)
        x = rng.normal(size=(1120, 384)).astype("f")
        a, b = rng.normal(size=(2, 32, 384)).astype("f") / 20
        mu = np.zeros(384, dtype="f")
        return score(x, (a, mu), (b, mu), "sparse", 3)

    for i in range(3):
        check()
        t = time.monotonic()
        path = dest / f"pilot-{i}.json"
        artifact(path, digest([guard, "pilot", i]), lambda i=i: pilot(i))
        pilots.append([lane.pin(path), time.monotonic() - t])
    for j, (tag, (key, _, _)) in enumerate(pairs.items()):
        check()
        path = dest / (tag + ".json")
        rows = artifact(path, digest([guard, tag]), lambda tag=tag: evaluate(tag))
        index.append([tag, lane.pin(path)])
        for src, row in zip(SOURCES, rows, strict=True):
            values[src, *key].append(row)
        if j % 10 == 0 or j + 1 == len(pairs):
            progress(
                dest / "progress.json",
                {
                    "at": lane.now(),
                    "saved": j + 1,
                    "total": len(pairs),
                    "peakBytes": psutil.Process().memory_info().rss,
                },
                check,
            )
    progress(dest / "index.json", index, check)
    return {
        "rows": [
            [*key, len(v), *np.mean(v, axis=0).tolist()]
            for key, v in sorted(values.items())
        ],
        "columns": [
            "target",
            "K",
            "method",
            "support",
            "paired fits",
            "native R2",
            "foreign R2",
            "recentered R2",
            "strict delta",
            "recentered delta",
            "mean median cosine",
            "mean weakest cosine",
        ],
        "outerRead": False,
        "pairs": len(index),
        "layer": layer,
        "index": lane.pin(dest / "index.json"),
        "pilots": pilots,
    }


def audit(path, z, code):
    name = path.name
    guard, pairs = inventory(path.parent.parent, name, code)
    assert not z["outerRead"] and z["layer"] == CARRY[name][0]
    index = path / "index.json"
    assert lane.pin(index) == z["index"]
    entries = lane.read(index)
    assert len(entries) == len(pairs) == z["pairs"]
    by = defaultdict(list)
    for tag, pin in entries:
        key, _, _ = pairs.pop(tag)
        p = path / (tag + ".json")
        assert lane.pin(p) == pin
        item = lane.read(p)
        assert (
            item["key"] == digest([guard, tag]) and digest(item["value"]) == item["pin"]
        )
        for src, values in zip(SOURCES, item["value"], strict=True):
            by[src, *key].append(values)
    for row in z["rows"]:
        values = by.pop(tuple(row[:4]))
        assert len(values) == row[4]
        np.testing.assert_allclose(
            np.mean(values, axis=0), row[5:], atol=1.0e-10, rtol=1.0e-10
        )
    assert not by and len(z["pilots"]) == 3
    for i, (pin, _) in enumerate(z["pilots"]):
        assert lane.pin(path / f"pilot-{i}.json") == pin
    return {"pairs": len(entries), "index": z["index"], "pilots": 3}
