"""Blind development screen. The outer test partition is left untouched."""

import os
import time

import numpy as np
import word_table_lane as lane
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from w39_dec19c import CPU_VIEWS, artifact, digest
from w39_dec19c_data import SOURCES, matrix


def project(x):
    u = np.sort(x, axis=1)[:, ::-1]
    h = (np.cumsum(u, axis=1) - 1) / np.arange(1, x.shape[1] + 1, dtype=x.dtype)
    return np.maximum(0, x - h[np.arange(len(x)), (u > h).sum(1).clip(1) - 1, None])


def norm(x):
    return x / np.linalg.norm(x, axis=1, keepdims=True).clip(1.0e-8)


def code(x, c, cone=False, n=30):
    d = x @ c.T
    g = c @ c.T
    step = 1.0 / max(float(np.linalg.eigvalsh(g)[-1]), 1.0e-7)
    a = np.zeros_like(d)
    for _ in range(n):
        z = a + step * (d - a @ g)
        a = np.maximum(z, 0) if cone else project(z)
    return a


def basis(x, k, seed, kind, check):
    rng = np.random.default_rng(seed)
    if kind == "PCA":
        return np.linalg.eigh(x.T @ x)[1][:, -k:].T.copy()
    idx = rng.choice(len(x), size=k, replace=False)
    c = x[idx].copy()
    if kind == "hard":
        for _ in range(25):
            z = cdist(x, c).argmin(1)
            for j in range(k):
                if (z == j).any():
                    c[j] = x[z == j].mean(0)
        return c
    cone = kind == "cone"
    if cone:
        c = norm(c)
    else:
        p = np.zeros((k, len(x)), dtype=x.dtype)
        p[np.arange(k), idx] = 1.0
        lipschitz = max(float(np.linalg.eigvalsh(x.T @ x)[-1]), 1.0e-6)
    for it in range(32):
        if it % 8 == 0:
            check()
        a = code(x, c, cone, 12)
        g = a.T @ a
        aTx = a.T @ x
        step = 1.0 / max(float(np.linalg.eigvalsh(g)[-1]), 1.0e-7)
        for _ in range(4):
            grad = g @ c - aTx
            if cone:
                c = norm(c - step * grad)
            else:
                p = project(p - (step / lipschitz) * (grad @ x.T))
                c = p @ x
    if not cone:
        assert p.min() >= 0 and np.allclose(p.sum(1), 1, atol=1.0e-4)
    return c


def encode(x, c, kind):
    if kind == "PCA":
        return x @ c.T
    if kind == "hard":
        return np.eye(len(c), dtype=x.dtype)[cdist(x, c).argmin(1)]
    return code(x, c, kind == "cone", 60)


def metrics(x, c, kind):
    tic = time.monotonic()
    a = encode(x, c, kind)
    t = time.monotonic() - tic
    assert np.isfinite(a).all()
    d = float(np.square(x).sum())

    def rate(z):
        return 1.0 - float(np.square(x - z @ c).sum()) / d

    points = []
    for bits in (4, 8, 16):
        scale = max(float(abs(a).max()), 1.0e-12)
        m = 2 ** (bits - 1) - 1
        quant = np.rint(a / scale * m).astype(np.int32)
        stream = np.unpackbits((quant + m).astype(">u2").view(np.uint8)).reshape(
            -1, 16
        )[:, -bits:]
        storage = len(np.packbits(stream)) + c.nbytes + 4
        points.append([bits, storage, rate(quant * scale / m)])
    return {
        "explained": rate(a),
        "seconds": t,
        "dead": int(np.sum(~np.any(abs(a) > 1.0e-6, axis=0))),
        "rate": points,
        "amplitude": float(np.linalg.norm(a, axis=1).mean()),
    }


def match(a, b, kind):
    sim = norm(a) @ norm(b).T
    if kind == "PCA":
        sim = abs(sim)
    return sim[linear_sum_assignment(-sim)].tolist()


def validate(check):
    rng = np.random.default_rng(43)
    x = rng.dirichlet([0.12] * 4, 300).astype(np.float32)
    x -= x.mean(0)
    assert np.allclose(project(x).sum(1), 1.0, atol=1.0e-5)
    a = np.eye(4, dtype=np.float32)
    np.testing.assert_allclose(match(a, a[::-1], "simplex"), 1)
    for k in ["hard", "PCA", "cone", "simplex"]:
        c = basis(x, 4, 2, k, check)
        assert metrics(x, c, k)["explained"] > 0.70
    return True


def screen(x, g, k, fold, seed, kind, check):
    # No outer labels, outcomes, or outer scores. Exclude one inner component fold.
    dev = (g % 5 != fold) & (g // 5 % 5 == 0)
    train = (g % 5 != fold) & ~dev
    assert not set(g[train]) & set(g[dev]) and dev.any()
    mu = x[train].mean(0)
    c = basis(x[train] - mu, k, seed, kind, check)
    m = metrics(x[dev] - mu, c, kind)
    halves = []
    for j in range(2):
        z = x[train & ((g // 25) % 2 == j)]
        halves.append(basis(z - z.mean(0), k, seed + j + 11, kind, check))
    m["matched"] = match(*halves, kind)
    return c, mu, m


def progress(path, value, check, write=lane.write):
    # Antivirus or a reader can temporarily deny replacement on Windows.
    for attempt in range(6):
        check()
        try:
            write(path, value)
            return
        except PermissionError as exc:
            if getattr(exc, "winerror", None) not in (5, 32, 33) or attempt == 5:
                raise
            time.sleep(0.05 * 2**attempt)


def cases_for(name):
    if name in CPU_VIEWS:
        return [
            (k, f, s, method)
            for f in range(5)
            for s in range(8)
            for k in (2, 3, 4, 6, 8, 10, 14, 20, 32)
            for method in ("PCA", "hard", "simplex", "cone")
            if method != "PCA" or s == 0 or name == "TP225-smooth"
        ]
    wide = name == "TP225-shapes-wide"
    expanded = wide or name == "TP225-shapes" or name.endswith("-grid")
    sizes = [2, 3, 4, 6, 8, 10, 14, 20, 32] if expanded else [2, 4, 8, 14]
    return [
        (k, f, s, t)
        for k in ([48, 64] if wide else sizes)
        for f in range(5)
        for s in range(8 if expanded else 2)
        for t in ("PCA", "hard", "simplex", "cone")
        if (s == 0 or t != "PCA") and not (expanded and k in (2, 4, 8, 14) and s < 2)
    ]


def smooth(x, g, f, seed, source):
    """Independent normal draws with training covariance in expectation. Never use outer moments."""
    train = (g % 5 != f) & (g // 5 % 5 != 0)
    z = x[train].astype(float)
    z -= z.mean(0)
    values, axes = np.linalg.eigh(z.T @ z / (len(z) - 1))
    root = (axes * np.sqrt(np.maximum(0, values))) @ axes.T
    rng = np.random.default_rng([192251, source, f, seed])
    draws = np.zeros_like(x)
    inside = g % 5 != f
    draws[inside] = rng.normal(size=(int(inside.sum()), x.shape[1])) @ root
    return draws


def views_fixture():
    g = np.arange(600)
    x = np.random.default_rng(47).normal(size=(600, 6)).astype("f")
    x[:, 5] = x[:, 0] + x[:, 1]
    cloud = smooth(x, g, 0, 1, 0)
    assert np.all(cloud[g % 5 == 0] == 0)
    np.testing.assert_allclose(cloud[:, 5], cloud[:, 0] + cloud[:, 1], atol=1e-5)
    x[(g % 5 == 0) | (g // 5 % 5 == 0)] = 100
    np.testing.assert_array_equal(cloud, smooth(x, g, 0, 1, 0))
    assert not np.array_equal(cloud, smooth(x, g, 0, 2, 0))
    for name in CPU_VIEWS:
        cases = cases_for(name)
        assert (
            len(set(cases)) == len(cases) == (1440 if name == "TP225-smooth" else 1125)
        )
        if name != "TP225-smooth":
            assert set(cases) == set(cases_for("TP225-masked")) | set(
                cases_for("TP225-mask-grid")
            )
    return True


def run(w, name, dest, check):
    import psutil
    from w39_dec19c import TAPS
    from w39_dec19c_data import tapped

    assert validate(check)
    if name in CPU_VIEWS:
        assert views_fixture()

    def source(src):
        if name in CPU_VIEWS:
            return tapped(w, src, check, *CPU_VIEWS[name])
        if name in TAPS:
            return tapped(w, src, check, TAPS[name])
        return matrix(w, src, check)

    def bench(i):
        tic = time.monotonic()
        src = "events"
        x, g = source(src)
        if name == "TP225-smooth":
            x = smooth(x, g, 0, 100 + i, 0)
        k = 64 if name == "TP225-shapes-wide" else 8
        c, mu, _r = screen(x, g, k, 0, 23000 + i, "simplex", check)
        out = dest / f"bench-{i}.npz"
        np.savez(out, c=c, mu=mu)
        with np.load(out, allow_pickle=False) as a:
            assert np.array_equal(a["c"], c)
        return [time.monotonic() - tic, lane.pin(out), out.stat().st_size]

    bench_times = [
        artifact(dest / f"bench-{i}.json", digest([name, i]), lambda i=i: bench(i))
        for i in range(3)
    ]
    table = []
    files = []
    for src in SOURCES:
        check()
        x, g = source(src)
        key = digest([src, g.tolist(), digest_bytes(x), 1])
        if name in CPU_VIEWS:
            key = digest([key, name, lane.pin(__file__), CPU_VIEWS[name]])
        cases = cases_for(name)
        data = x
        last = None
        for i, (k, f, s, kind) in enumerate(cases):
            check()
            if name == "TP225-smooth" and last != (f, s):
                data = smooth(x, g, f, s, list(SOURCES).index(src))
                last = (f, s)
            prefix = f"{src}-{kind}-{k}-{f}-{s}"
            file = dest / (prefix + ".npz")
            stamp = digest([key, prefix])

            def fit(k=k, f=f, s=s, kind=kind, file=file, x=data, g=g):
                tic = time.monotonic()
                c, mu, m = screen(x, g, k, f, 192250 + s, kind, check)
                with file.with_suffix(".tmp").open("wb") as stream:
                    np.savez(stream, c=c, mu=mu)
                os.replace(file.with_suffix(".tmp"), file)
                with np.load(file, allow_pickle=False) as z:
                    assert np.array_equal(c, z["c"]) and np.array_equal(mu, z["mu"])
                return {
                    "pin": lane.pin(file),
                    "seconds": time.monotonic() - tic,
                    "bytes": file.stat().st_size,
                    "metrics": m,
                }

            result = artifact(dest / (prefix + ".json"), stamp, fit)
            assert result["pin"] == lane.pin(file)
            files.append([prefix, result["pin"]])
            m = result["metrics"]
            table.append(
                [
                    src,
                    k,
                    kind,
                    f,
                    s,
                    m["explained"],
                    float(np.median(m["matched"])),
                    m["dead"],
                    result["seconds"],
                ]
            )
            progress(
                dest / "progress.json",
                {
                    "source": src,
                    "done": i + 1,
                    "total": len(cases),
                    "saved": len(files),
                    "at": lane.now(),
                    "peakBytes": psutil.Process().memory_info().rss,
                },
                check,
            )
    lane.write(dest / "index.json", files)
    summary = []
    for src, k, t in sorted({tuple(r[:3]) for r in table}):
        a = np.array([r[5:] for r in table if r[:3] == [src, k, t]])
        summary.append([src, k, t, len(a), *a.mean(0).tolist()])
    return {
        "rows": summary,
        "columns": [
            "source",
            "K",
            "method",
            "fits",
            "development R2 vs mean",
            "mean median half-match",
            "dead",
            "s/fit",
        ],
        "fits": len(files),
        "index": lane.pin(dest / "index.json"),
        "blind": True,
        "outerRead": False,
        "bench": bench_times,
    }


def digest_bytes(x):
    import hashlib

    return hashlib.sha256(x.tobytes()).hexdigest()
