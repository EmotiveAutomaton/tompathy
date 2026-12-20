"""TP225 development diagnostics. No labels, device permits, or new dictionaries."""

import struct
import time
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import word_table_lane as lane
from w39_dec19c import CACHE, CLOUDS, RATE, ROTATIONS, TRANSPORT, artifact, digest
from w39_dec19c_data import SOURCES, tap_files, tapped
from w39_dec19c_geometry import cases_for, encode, progress, smooth
from w39_dec19c_orientation import WIDTHS, evaluate, rollup
from w39_dec19c_transport import dictionary, parents
from w39_dec19c_transport import refs as original_refs

DRAWS = 40
METHODS = ("hard", "PCA", "simplex", "cone")
HEADER = struct.Struct("<4sBBHHIf")
BITS = (4, 8, 16)


def view(name):
    return 1 + (RATE if name in RATE else CLOUDS).index(name)


def refs(w, name):
    assert fixture()
    j = view(name) - 1
    block = lane.read(w / CACHE / "W198.json")
    proof = lane.read(w / CACHE / "198-followup-check.json")
    assert block["state"]["released"] and not block["state"]["native"]
    assert block["exit"]["at"] == proof["released"]
    parent = (TRANSPORT if name in RATE else ROTATIONS)[j]
    src = f"cards/{parent}/result.json"
    assert (
        lane.pin(w / src)
        == block["results"][parent]["pin"]
        == proof["results"][parent]["source"]
    )
    files = original_refs(w, parent) if name in RATE else tap_files(w)
    return [*files, src]


def pack(c, mu, method, a, bits):
    # Linear decoder, training mean, one block scale and end padding are charged.
    n, k = a.shape
    assert c.shape == (k, len(mu)) and method in METHODS and n > 0
    if method == "hard":
        assert bits == (k - 1).bit_length()
        codes = a.argmax(1)
        scale = 1.0
    else:
        assert bits in BITS
        largest = 2**bits - 1
        if method == "simplex":
            z = a.astype(float)
            z *= largest / z.sum(1, keepdims=True)
            codes = np.floor(z).astype(np.int64)
            need = largest - codes.sum(1)
            order = np.argsort(-(z - codes), axis=1, kind="stable")
            codes[np.arange(n)[:, None], order] += np.arange(k) < need[:, None]
            assert np.all(codes.sum(1) == largest)
            scale = 1 / largest
        else:
            shift = largest // 2 if method == "PCA" else 0
            scale = max(float(np.max(abs(a))), 1e-12) / (shift or largest)
            codes = np.rint(a.astype(float) / scale).astype(np.int64) + shift
    assert np.all((codes >= 0) & (codes < 2**bits))
    body = np.unpackbits(codes.astype(">u2").view(np.uint8)).reshape(-1, 16)[:, -bits:]
    return b"".join(
        [
            HEADER.pack(b"TPR1", METHODS.index(method), bits, k, len(mu), n, scale),
            np.asarray(mu, dtype="<f4").tobytes(),
            np.asarray(c, dtype="<f4").tobytes(),
            np.packbits(body).tobytes(),
        ]
    )


def unpack(blob):
    magic, mode, bits, k, dim, n, scale = HEADER.unpack_from(blob)
    assert magic == b"TPR1" and 0 <= mode < len(METHODS)
    method = METHODS[mode]
    assert n and dim and k >= 2 and 0 < scale < np.inf
    assert bits == (k - 1).bit_length() if method == "hard" else bits in BITS
    offset = HEADER.size + 4 * (k + 1) * dim
    size = n if method == "hard" else n * k
    assert len(blob) == offset + (size * bits + 7) // 8
    table = np.frombuffer(blob, "<f4", (k + 1) * dim, HEADER.size).reshape(k + 1, dim)
    assert np.isfinite(table).all()
    body = np.unpackbits(np.frombuffer(blob, np.uint8, offset=offset))
    assert not body[size * bits :].any()
    q = body[: size * bits].reshape(size, bits) @ (1 << np.arange(bits - 1, -1, -1))
    if method == "hard":
        assert q.max() < k
        return table[0] + table[q + 1]
    q = q.reshape(n, k)
    if method == "PCA":
        q -= (1 << (bits - 1)) - 1
    if method == "simplex":
        assert np.all(q.sum(1) == 2**bits - 1)
    return table[0] + (q * scale) @ table[1:]


def measure(x, c, mu, method):
    t = time.monotonic()
    a = encode(x - mu, c, method)
    latency = time.monotonic() - t
    den = float(np.square(x - mu).sum())
    assert den > 0 and np.isfinite(a).all()
    base = 1 - float(np.square(x - mu - a @ c).sum()) / den
    rows = []
    for bits in [(len(c) - 1).bit_length()] if method == "hard" else BITS:
        t = time.monotonic()
        blob = pack(c, mu, method, a, bits)
        middle = time.monotonic()
        decoded = unpack(blob)
        stop = time.monotonic()
        recovered = 1 - float(np.square(x - decoded).sum()) / den
        rows.append(
            [
                bits,
                len(x),
                len(blob),
                base,
                recovered,
                latency,
                middle - t,
                stop - middle,
            ]
        )
    return rows


def rate_rollup(saved):
    groups = defaultdict(list)
    for (src, method, k, fold, seed), rows in saved.items():
        assert [r[0] for r in rows] == (
            [(k - 1).bit_length()] if method == "hard" else list(BITS)
        )
        for b, n, size, base, decoded, enc, packing, decoding in rows:
            assert (
                size
                == HEADER.size
                + 4 * (k + 1) * 384
                + (n * b * (1 if method == "hard" else k) + 7) // 8
            )
            groups[src, k, method, b].append(
                [
                    8 * size / n,
                    base,
                    decoded,
                    base - decoded,
                    1e6 * enc / n,
                    1e6 * packing / n,
                    1e6 * decoding / n,
                ]
            )
    return [
        [*key, len(v), *np.mean(v, axis=0).tolist()]
        for key, v in sorted(groups.items())
    ]


def null_rollup(saved, observed, draws=DRAWS):
    # Collapse the five dependent folds before comparing simulation replicates.
    trajectories = defaultdict(list)
    for i in range(draws):
        by = {(src, f): saved[src, f, i] for src in SOURCES for f in range(5)}
        for src, k, *stats in rollup(by):
            trajectories[src, k].append(stats)
    assert len(trajectories) == len(observed) == len(SOURCES) * len(WIDTHS)
    rows = []
    for src, k, *real in observed:
        sims = np.array(trajectories.pop((src, k)))
        assert sims.shape == (draws, 7)
        # Empirical 95% point and the raw number at least as large, including ties.
        out = [src, k]
        for j in (1, 2, 4):
            v = sims[:, j]
            out.extend(
                [
                    real[j],
                    float(np.median(v)),
                    float(np.quantile(v, 0.95, method="inverted_cdf")),
                    int(np.sum(v >= real[j])),
                ]
            )
        rows.append([*out, int(sims[:, -1].sum())])
    assert not trajectories
    return rows


def fixture():
    rng = np.random.default_rng(192259)
    c = np.eye(3, dtype=np.float32)
    mu = np.array([1, 2, 3], dtype=np.float32)
    for method in METHODS:
        a = rng.random((17, 3)).astype("f")
        if method == "simplex":
            a /= a.sum(1, keepdims=True)
        elif method == "hard":
            a = c[np.arange(17) % 3]
        elif method == "PCA":
            a -= 0.5
        for bits in (2,) if method == "hard" else BITS:
            blob = pack(c, mu, method, a, bits)
            restored = unpack(blob) - mu
            np.testing.assert_allclose(a, restored, atol=1 / (2**bits - 1) + 1e-6)
            if method == "simplex":
                np.testing.assert_allclose(restored.sum(1), 1, atol=1e-6)
            try:
                unpack(blob[:-1])
            except AssertionError:
                continue
            raise AssertionError("Truncated stream accepted")
    g = np.arange(360)
    x = rng.normal(size=(len(g), 40)).astype("f")
    mask = (g % 5 == 0) | (g // 5 % 5 == 0)
    z = smooth(x, g, 0, 1000, 0)
    x[mask] += 777
    np.testing.assert_array_equal(z, smooth(x, g, 0, 1000, 0))
    assert not z[g % 5 == 0].any() and not np.array_equal(z, smooth(x, g, 0, 1001, 0))

    # Five folds are one trajectory. Forty replicated trajectories yield a
    # pointwise 95th percentile at rank 38, with ties counted against us.
    def pattern(value):
        return [
            {
                "k": k,
                "native": 0.0,
                "overlap": value,
                "pca": [value] * k,
                "rotated": [[value] * k] * 8,
                "random": [[0.0] * k] * 8,
                "steps": [1] * 24,
            }
            for k in WIDTHS
        ]

    samples = {}
    for i in range(DRAWS):
        record = pattern(i / DRAWS)
        for src in SOURCES:
            for fold in range(5):
                samples[src, fold, i] = record
    observed = [
        [src, k, 0.0, 0.5, 0.5, 0.0, 0.5, 0.0, 0] for src in SOURCES for k in WIDTHS
    ]
    for row in null_rollup(samples, observed):
        np.testing.assert_allclose(row[2:-1], [0.5, 0.4875, 0.925, 20] * 3)
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "trial.json"
        ans = artifact(p, "example", lambda: [1, 2])
        assert artifact(p, "example", lambda: None) == ans
        try:
            artifact(p, "changed", lambda: None)
        except ValueError:
            pass
        else:
            raise AssertionError("Changed source accepted")
    return True


def keys(name):
    if name in RATE:
        return [
            (src, method, k, f, s)
            for src in SOURCES
            for _, parent in parents(TRANSPORT[view(name) - 1])
            for k, f, s, method in cases_for(parent)
        ]
    return [(src, f, i) for src in SOURCES for f in range(5) for i in range(DRAWS)]


def parent_result(dest):
    name = dest.name
    parent = (TRANSPORT if name in RATE else ROTATIONS)[view(name) - 1]
    return dest.parent / parent / "result.json"


def pilot(name, j, check):
    x = np.random.default_rng(192260 + j).normal(size=(640, 48)).astype("f")
    if name in RATE:
        return [
            measure(x, np.eye(48, dtype="f")[:4], np.zeros(48, "f"), m) for m in METHODS
        ]
    return evaluate(x, np.arange(640), j, 12, check)


def pilot_record(path, name, j, check):
    start = time.monotonic()
    values = pilot(name, j, check)
    lane.write(path, values)
    assert lane.read(path) == values
    return [lane.pin(path), time.monotonic() - start]


def run(w, name, dest, check):
    assert name == dest.name and fixture()
    parent = parent_result(dest)
    script = lane.pin(__file__)
    arg = [script, name, lane.pin(parent)]
    sequence = keys(name)
    assert len(set(sequence)) == len(sequence) == (2250 if name in RATE else 10 * DRAWS)
    index = []
    pilots = []
    for j in range(3):
        check()
        path = dest / f"pilot-{j}.json"
        trial = dest / f"trial-{j}.json"
        value = artifact(
            path,
            digest([*arg, "pilot", j]),
            lambda j=j, trial=trial: pilot_record(trial, name, j, check),
        )
        assert value[0] == lane.pin(trial)
        pilots.append([lane.pin(path), value[1]])
    models = {}
    if name in RATE:
        for _, unit in parents(TRANSPORT[view(name) - 1]):
            folder = w / "cards" / unit
            for tag, h in lane.read(folder / "index.json"):
                assert tag not in models
                models[tag] = folder / (tag + ".npz"), h
        assert len(models) == len(sequence)
    saved = {}
    source = None
    for i, key in enumerate(sequence):
        check()
        if key[0] != source:
            source = key[0]
            x, g = tapped(w, source, check, view(name))
            gp = digest(g.tolist())
        path = dest / f"cell-{i:04d}.json"
        if name in RATE:
            _, method, k, f, _ = key
            file, pin = models["-".join(map(str, key))]

            def compute(file=file, pin=pin, method=method, k=k, f=f, x=x, g=g):
                c, mu = dictionary(file, pin)
                train = (g % 5 != f) & (g // 5 % 5 != 0)
                dev = (g % 5 != f) & (g // 5 % 5 == 0)
                assert c.shape == (k, 384) and not set(g[train]) & set(g[dev])
                np.testing.assert_allclose(mu, x[train].mean(0), atol=1e-6)
                return measure(x[dev], c, mu, method)
        else:
            src, f, rep = key
            pin = None

            def compute(src=src, f=f, rep=rep, x=x, g=g):
                j = SOURCES.index(src)
                cloud = smooth(x, g, f, 1000 + rep, j)
                return evaluate(cloud, g, f, j, check)

        value = artifact(path, digest([*arg, key, gp, pin]), compute)
        saved[key] = value
        index.append([gp, pin, lane.pin(path)])
        progress(
            dest / "progress.json",
            {"at": lane.now(), "saved": i + 1, "total": len(sequence)},
            check,
        )
    progress(dest / "index.json", index, check)
    if name in RATE:
        cols = [
            "archive",
            "width",
            "method",
            "bits per value or index",
            "fits",
            "total bits per item",
            "float R2",
            "decoded R2",
            "loss",
            "encode us/item",
            "pack us/item",
            "decode us/item",
        ]
        rows = rate_rollup(saved)
        compare_native(rows, lane.read(parent)["rows"])
    else:
        cols = [
            "archive",
            "width",
            *[
                f"{m} {s}"
                for m in ("overlap", "PCA", "varimax")
                for s in ("observed", "null median", "null p95", "null >= observed")
            ],
            "rotations at limit",
        ]
        rows = null_rollup(saved, lane.read(parent)["rows"])
    return {
        "rows": rows,
        "columns": cols,
        "index": lane.pin(dest / "index.json"),
        "pilots": pilots,
        "parent": arg[-1],
        "cells": len(index),
        "view": view(name),
        "outerRead": False,
    }


def compare_native(rows, observed):
    # The transport result already contains all unquantized native development scores.
    native = {tuple(r[:3]): (r[3], r[4]) for r in observed}
    assert len(native) == 72 and set(native) == {tuple(r[:3]) for r in rows}
    for src, k, m, _, n, _, base, *_tail in rows:
        count, old = native[src, k, m]
        assert count == n and abs(base - old) < 2e-6


def audit(path, z, code):
    name = path.name
    parent = parent_result(path)
    assert (
        not z["outerRead"]
        and z["view"] == view(name)
        and lane.pin(parent) == z["parent"]
    )
    assert lane.pin(path / "index.json") == z["index"] and len(z["pilots"]) == 3
    arg = [code, name, z["parent"]]
    for j, (h, seconds) in enumerate(z["pilots"]):
        p = path / f"pilot-{j}.json"
        assert lane.pin(p) == h and seconds > 0
        record = lane.read(p)
        assert record["key"] == digest([*arg, "pilot", j]) and record["pin"] == digest(
            record["value"]
        )
        assert record["value"] == [lane.pin(path / f"trial-{j}.json"), seconds]
    index = lane.read(path / "index.json")
    assert len(index) == z["cells"]
    pins = {}
    if name in RATE:
        for _, unit in parents(TRANSPORT[view(name) - 1]):
            folder = path.parent / unit
            assert (
                lane.pin(folder / "index.json")
                == lane.read(folder / "result.json")["index"]
            )
            pins.update(lane.read(folder / "index.json"))
    saved = {}
    groups = {}
    for i, (key, (gp, pin, h)) in enumerate(zip(keys(name), index, strict=True)):
        p = path / f"cell-{i:04d}.json"
        assert (
            key not in saved
            and lane.pin(p) == h
            and groups.setdefault(key[0], gp) == gp
        )
        if name in RATE:
            assert pin == pins["-".join(map(str, key))]
        else:
            assert pin is None
        record = lane.read(p)
        assert record["key"] == digest([*arg, key, gp, pin]) and record[
            "pin"
        ] == digest(record["value"])
        saved[key] = record["value"]
    if name in RATE:
        rows = rate_rollup(saved)
        compare_native(rows, lane.read(parent)["rows"])
    else:
        rows = null_rollup(saved, lane.read(parent)["rows"])
    assert rows == z["rows"]
    return {
        "index": z["index"],
        "cells": len(saved),
        "pilots": 3,
        "parent": z["parent"],
    }


def description(name, z, story):
    assert z["view"] == view(name) and z["outerRead"] is False
    mode = "Masked" if view(name) == 1 else "Matched length control"
    if name in RATE:
        return (
            "blind",
            "How much reconstruction survives charging for every stored byte?",
            "Decode complete streams. Compare the same development items and weights to uncompressed predictions.",
            story,
            f"{mode}. {z['cells']} saved dictionaries on five development splits per archive.",
            "Rates charge the header, training mean, dictionary, padding and packed codes once per development batch.",
            "Offline compression includes a batch scale. Averaged folds overlap. No new fit, identity, outcome or rank selection.",
        )
    return (
        "blind",
        "Can smooth data account for apparent agreement between independently rotated axes?",
        "Compare five-fold mean matches with 40 simulated trajectories at each fixed width.",
        story,
        f"{mode}. {z['cells']} simulated fold panels using only training covariance.",
        "Count simulated trajectories at least as high as the observed statistic. The empirical percentile is pointwise.",
        "No selection correction. Gaussian rows omit within-writer dependence. The two views share draws. No direction qualifies here.",
    )
