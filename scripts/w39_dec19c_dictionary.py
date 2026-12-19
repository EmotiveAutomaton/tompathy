"""Development-only dictionary comparisons. DirectML matrix products, CPU constrained updates."""

import json
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from w39_dec19c import DEPTH, DEVICE_QUEUES, DEVICE_VIEWS, check_device_order, digest
from w39_dec19c_data import SOURCES, tapped
from w39_dec19c_geometry import code, match, norm, progress, project

WIDTH = 32


class Products:
    """Each graph sees one source matrix. Nontraining weights are exactly zero."""

    def __init__(self, x, width=WIDTH):
        assert width in (32, 64)
        self.width = width
        self.x = x
        self.s = {}
        self.device = 0.0
        self.parity = []

    def connect(self, folder, idx):
        import onnx
        import onnxruntime as ort
        from onnx import helper as h

        for left in (False, True):
            # A single product per graph. Inputs are float32, padded only on the rank axis.
            a = self.x if left else self.x.T.copy()
            ti = h.make_tensor_value_info("a", 1, [a.shape[1], self.width])
            to = h.make_tensor_value_info("out", 1, [a.shape[0], self.width])
            graph = h.make_graph(
                [h.make_node("MatMul", ["x", "a"], ["out"])],
                "project",
                [ti],
                [to],
                [onnx.numpy_helper.from_array(a, name="x")],
            )
            model = h.make_model(
                graph, opset_imports=[h.make_opsetid("", 17)], ir_version=9
            )
            onnx.checker.check_model(model)
            opts = ort.SessionOptions()
            opts.intra_op_num_threads = opts.inter_op_num_threads = 1
            opts.enable_mem_pattern = False
            opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
            opts.enable_profiling = True
            opts.profile_file_prefix = str(folder / f"product-{left}")
            opts.add_session_config_entry("session.disable_cpu_ep_fallback", "1")
            session = ort.InferenceSession(
                model.SerializeToString(),
                sess_options=opts,
                providers=[("DmlExecutionProvider", {"device_id": str(idx)})],
            )
            session.disable_fallback()
            self.s[left] = session
            r = (
                np.random.default_rng(66)
                .normal(0, 0.01, (a.shape[1], self.width))
                .astype("f")
            )
            obs = self.mul(r, left)
            nodes = json.loads(Path(session.end_profiling()).read_bytes())
            assert any(
                z.get("args", {}).get("provider") == "DmlExecutionProvider"
                for z in nodes
            )
            err = float(np.max(abs(obs - a @ r)))
            if not err < 0.001:
                raise ValueError("GPU parity")
            self.parity.append(err)

    def mul(self, v, left):
        if not self.s:
            return (self.x if left else self.x.T) @ v
        assert v.dtype == np.float32 and v.shape[1] <= self.width
        buf = np.zeros((len(v), self.width), np.float32)
        buf[:, : v.shape[1]] = v
        t = time.monotonic()
        result = self.s[left].run(None, {"a": buf})[0]
        self.device += time.monotonic() - t
        return result[:, : v.shape[1]]


def positive(z, s):
    if s == 0:
        return z, np.ones_like(z)
    mask = np.zeros_like(z)
    top = np.argpartition(z, -s, axis=1)[:, -s:]
    np.put_along_axis(mask, top, 1.0, axis=1)
    mask[z <= 0] = 0
    return z * mask, mask


def train(prod, ix, k, seed, kind, s, check):
    x = prod.x[ix]
    mu = x.mean(0)
    x = x - mu
    rng = np.random.default_rng(seed)
    init = rng.choice(len(x), k, replace=False)
    c = x[init].copy()

    def forward(c):
        return prod.mul(c.T, True)[ix] - mu @ c.T

    def backward(a):
        p = np.zeros((len(prod.x), a.shape[1]), np.float32)
        p[ix] = a
        return prod.mul(p, False).T - a.sum(0)[:, None] * mu

    if kind == "simplex":
        support = np.zeros((k, len(x)), np.float32)
        support[np.arange(k), init] = 1
        cap = max(float(np.linalg.eigvalsh(x.T @ x)[-1]), 1.0e-6)
    else:
        c = norm(c)
    m = np.zeros_like(c)
    v = m.copy()
    for i in range(32 if kind in ("simplex", "cone") else 80):
        if i % 8 == 0:
            check()
        z = forward(c)
        g = c @ c.T
        if kind in ("simplex", "cone"):
            step = 1.0 / max(float(np.linalg.eigvalsh(g)[-1]), 1.0e-7)
            a = np.zeros_like(z)
            for _ in range(12):
                t = a + step * (z - a @ g)
                a = project(t) if kind == "simplex" else np.maximum(0, t)
            gram = a.T @ a
            step = 1.0 / max(float(np.linalg.eigvalsh(gram)[-1]), 1.0e-7)
            atx = backward(a)
            for _ in range(4):
                grad = gram @ c - atx
                if kind == "simplex":
                    support = project(support - (step / cap) * forward(grad).T)
                    c = backward(support.T)
                else:
                    c = norm(c - step * grad)
        else:
            a, mask = positive(z, s)
            # Tied encoder and decoder, squared error, gradient through the selected support.
            grad = ((a.T @ a) @ c - backward(a) + backward((a @ g - z) * mask)) / len(x)
            m = 0.9 * m + 0.1 * grad
            v = 0.999 * v + 0.001 * grad**2
            c = norm(
                c
                - 0.003
                * (m / (1 - 0.9 ** (i + 1)))
                / (np.sqrt(v / (1 - 0.999 ** (i + 1))) + 1e-8)
            )
        assert np.isfinite(c).all()
    if kind == "simplex":
        assert support.min() >= 0 and np.max(abs(support.sum(1) - 1)) < 0.0001
    return c, mu


def predict(x, c, kind, s):
    if kind in ("simplex", "cone"):
        return code(x, c, kind == "cone", 60)
    return positive(x @ c.T, s)[0]


def smoke():
    x = np.random.default_rng(51).dirichlet([0.1] * 4, 220).astype("f")
    ix = np.arange(190)
    for kind, s in (("simplex", 0), ("cone", 0), ("linear", 0), ("sparse", 2)):
        a, mu = train(Products(x), ix, 4, 230, kind, s, lambda: None)
        v = x[190:] - mu
        p = predict(v, a, kind, s)
        if s:
            assert (p > 0).sum(1).max() <= s
        assert np.square(v - p @ a).sum() < np.square(v).sum()
    return True


def packed_rates(p, c, mu, v, s):
    # One fixed-width support per row. Even a zeroed slot incurs its full cost.
    ix = np.argsort(-abs(p), axis=1)[:, :s] if s else None
    values = np.take_along_axis(p, ix, axis=1) if s else p

    def pack(x, b):
        z = np.unpackbits(x.astype(">u2").view(np.uint8)).reshape(-1, 16)[:, -b:]
        return np.packbits(z)

    index_bits = int(np.ceil(np.log2(p.shape[1])))
    support = pack(ix, index_bits) if s else b""
    if s:
        indices = np.unpackbits(support, count=ix.size * index_bits).reshape(
            -1, index_bits
        ) @ (1 << np.arange(index_bits - 1, -1, -1))
        assert np.array_equal(ix.ravel(), indices)
    out = []
    for bits in (4, 8, 16):
        scale = np.float32(max(float(abs(values).max()), 1.0e-12))
        m = (1 << (bits - 1)) - 1
        codes = np.rint(values / scale * m).astype(np.int32) + m
        stream = pack(codes, bits)
        decoded = np.unpackbits(stream, count=values.size * bits).reshape(
            -1, bits
        ).astype(np.int32) @ (1 << np.arange(bits - 1, -1, -1))
        assert np.array_equal(decoded, codes.ravel())
        q = (decoded.reshape(codes.shape) - m) * float(scale) / m
        if s:
            a = np.zeros_like(p)
            np.put_along_axis(a, ix, q, axis=1)
        else:
            a = q
        length = len(stream) + len(support) + c.nbytes + mu.nbytes + 4
        out.extend(
            [
                8 * length / len(p),
                1 - float(np.square(v - a @ c).sum() / np.square(v).sum()),
            ]
        )
    return out


def row(prod, g, fold, k, kind, s, seed, check):
    t = time.monotonic()
    inside = g % 5 != fold
    dev = inside & (g // 5 % 5 == 0)
    trainset = inside & ~dev
    c, mu = train(prod, np.flatnonzero(trainset), k, seed, kind, s, check)
    halves = [
        train(
            prod,
            np.flatnonzero(trainset & (g // 25 % 2 == j)),
            k,
            seed + 11 + j,
            kind,
            s,
            check,
        )[0]
        for j in range(2)
    ]
    v = prod.x[dev] - mu
    p = predict(v, c, kind, s)
    score = 1 - float(np.square(v - p @ c).sum() / np.square(v).sum())
    sim = match(*halves, "PCA" if kind == "linear" else kind)
    return (
        c,
        mu,
        {
            "explained": score,
            "dead": int(np.sum(~(abs(p) > 1e-6).any(0))),
            "matches": sim,
            "rate": packed_rates(p, c, mu, v, s),
            "seconds": time.monotonic() - t,
        },
    )


def cells_for(job):
    sizes = [2, 4, 8, 14, 3, 6, 10, 20, 32] if job in DEPTH else [2, 4, 8, 14]
    cells = []
    for k in [48, 64] if job == "G80-wide" else sizes:
        algorithms = (
            [("simplex", 0), ("cone", 0)]
            if job == "G77"
            else [("linear", 0)] + [("sparse", s) for s in range(1, min(k, 4) + 1)]
        )
        cells.extend(
            (k, kind, s, fold, seed)
            for kind, s in algorithms
            for fold in range(5)
            for seed in range(8 if job in DEPTH else 2)
            if not (job == "G80" and k in (2, 4, 8, 14) and seed < 2)
        )
    return cells


def boundary_fixture():
    from w39_dec19c_geometry import cases_for

    grid = [
        set(cases_for(k)) for k in ("TP225-blind", "TP225-shapes", "TP225-shapes-wide")
    ]
    assert list(map(len, grid)) == [140, 985, 250] and len(set.union(*grid)) == 1375
    jobs = [set(cells_for(k)) for k in ("G78", "G80", "G80-wide")]
    assert list(map(len, jobs)) == [180, 1500, 400] and len(set.union(*jobs)) == 2080
    assert len(cells_for("G80-early")) == len(cells_for("G80-late")) == 1680
    assert set(cells_for("G80-control")) == jobs[0] | jobs[1]
    assert set(DEVICE_VIEWS) == {j for seq in DEVICE_QUEUES.values() for j in seq}
    assert len(set(DEVICE_VIEWS.values())) == len(DEVICE_VIEWS)
    assert not (set(DEVICE_VIEWS.values()) - {(1, 4, 0)}) & {
        (1, 2, 0),
        (1, 4, 0),
        (1, 5, 0),
    }
    for n, names in DEVICE_QUEUES.items():
        check_device_order(n, names)
        for invalid in (names[::-1], names[:1], names + names[:1], names + ("G60",)):
            try:
                check_device_order(n, invalid)
            except ValueError:
                continue
            raise AssertionError("Out-of-order device jobs")
    for k in (48, 64):
        points = np.eye(k, dtype=np.float32)[[-1, 0, 1, k // 2]]
        values, _ = positive(points, 2)
        rates = packed_rates(
            values,
            np.eye(k, dtype=np.float32),
            np.zeros(k, dtype=np.float32),
            points,
            2,
        )
        assert min(rates[1::2]) == 1.0
    return True


def fit(w, out, safe, u):
    import shutil

    import psutil
    from w39_dec18b_dml import adapter

    assert smoke()
    job = u["id"]
    assert (job in ("G77", "G78") or job in DEPTH) and shutil.disk_usage(
        out
    ).free > 25 * 2**30
    index = adapter()
    view, layer, pool = DEVICE_VIEWS.get(job, (int(job != "G77"), DEPTH.get(job, 4), 0))
    agg = {}
    shards = []
    pilots = []
    checks = []
    calls = 0.0
    compile_secs = 0.0
    for src in SOURCES:
        x, g = tapped(w, src, safe, view, layer, pool)
        binding = digest([job, src, lane.pin(__file__), u["inputPins"], g.tolist()])
        width = 64 if job == "G80-wide" else WIDTH
        prod = Products(x, width)
        start = time.monotonic()
        prod.connect(out, index)
        compile_secs += time.monotonic() - start
        checks.extend(prod.parity)
        cells = cells_for(job)
        pilot_k = 64 if job == "G80-wide" else 4
        for j, params in enumerate(
            [(pilot_k, cells[0][1], 0, 0, -1 - i) for i in range(3)] + cells
        ):
            safe()
            k, kind, s, f, seed = params
            name = f"{src}-{j:04d}"
            stamp = digest([binding, params])
            base = out / (name + ".npz")
            info = base.with_suffix(".json")
            if not info.is_file():
                start = time.monotonic()
                init = 192250 + seed if seed >= 0 else 194000 + seed
                c, mu, metrics = row(prod, g, f, k, kind, s, init, safe)
                with base.with_suffix(".tmp").open("wb") as stream:
                    np.savez(stream, c=c, mu=mu)
                base.with_suffix(".tmp").replace(base)
                with np.load(base, allow_pickle=False) as z:
                    assert np.array_equal(c, z["c"]) and np.array_equal(mu, z["mu"])
                progress(
                    info,
                    {
                        "key": stamp,
                        "pin": lane.pin(base),
                        "metrics": metrics,
                        "wall": time.monotonic() - start,
                    },
                    safe,
                )
            rec = lane.read(info)
            assert rec["key"] == stamp and rec["pin"] == lane.pin(base)
            shards.append([name, lane.pin(info), rec["pin"]])
            if seed < 0:
                pilots.append(rec["wall"])
            else:
                metric = rec["metrics"]
                agg.setdefault((src, k, kind, s), []).append(
                    [
                        metric["explained"],
                        np.median(metric["matches"]),
                        metric["dead"],
                        rec["wall"],
                        *metric["rate"],
                    ]
                )
            progress(
                out / "progress.json",
                {
                    "at": lane.now(),
                    "source": src,
                    "saved": j + 1,
                    "total": len(cells) + 3,
                    "peakBytes": psutil.Process().memory_info().rss,
                },
                safe,
            )
        calls += prod.device
        del prod
    progress(out / "index.json", shards, safe)
    return {
        "columns": [
            "source",
            "K",
            "method",
            "s",
            "fits",
            "dev R2",
            "mean median half-match",
            "dead",
            "s/fit",
            "bits/row at 4",
            "R2 at 4",
            "bits/row at 8",
            "R2 at 8",
            "bits/row at 16",
            "R2 at 16",
        ],
        "rows": [
            [*k, len(v), *np.mean(v, axis=0).tolist()] for k, v in sorted(agg.items())
        ],
        "deviceSeconds": calls,
        "pilot": pilots,
        "view": view,
        "pool": pool,
        "layer": layer,
        "compileSeconds": compile_secs,
        "parity": checks,
        "index": lane.pin(out / "index.json"),
        "fits": len(shards) - len(pilots),
        "outerRead": False,
    }
