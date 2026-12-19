"""W-menu. Native CoAuthor positions stay fixed as transport order is reversed."""

import time

import numpy as np
from scipy.special import log_softmax
from w39_dec18b import PIN, digest
from w39_dec18b_gpu import lane, menu_texts
from w39_dec18b_selector import contrast, loss, means, records, study


def feature_table(w, safe):
    p = w / "jobs/G68"
    receipt = lane.read(p / "done.json")
    assert receipt["packetPin"] == PIN
    strings = menu_texts(w)
    assert digest(strings) == receipt["source"] and len(strings) == receipt["unique"]
    tables = []
    for kind, width in [("base", 413), ("option", 21)]:
        parts = receipt["features"][kind]["parts"]
        assert len(parts) == (len(strings) + 511) // 512
        arrays = []
        for j, pin in enumerate(parts):
            safe()
            i = j * 512
            path = p / kind / f"{i:06}.npy"
            meta = lane.read(path.with_suffix(".json"))
            assert meta["key"] == digest(
                [receipt["binding"], kind, i, strings[i : i + 512]]
            )
            assert lane.pin(path) == meta["pin"] == pin
            a = np.load(path, allow_pickle=False)
            assert (
                a.shape == (len(strings[i : i + 512]), width) and np.isfinite(a).all()
            )
            arrays.append(a)
        tables.append(np.vstack(arrays))
    return dict(zip(strings, np.hstack(tables), strict=True))


def representation(table, rows):
    # Only the exposed prefix and the originally shown candidates are legal inputs.
    prefix = np.stack([table[r["prefix"]] for r in rows])
    x = np.asarray([[table[t] for t in r["menu"]] for r in rows])
    sep = np.square(x - prefix[:, None, :])
    lexical = np.array(
        [
            [
                [
                    len(t) / 200,
                    len(set(t.split()) & set(r["prefix"].split()))
                    / max(1, len(set(t.split()))),
                ]
                for t in r["menu"]
            ]
            for r in rows
        ]
    )
    sim = (x[:, :, :384] * prefix[:, None, :384]).sum(2, keepdims=True)
    return np.concatenate([lexical, sim, x[:, :, 384:], sep[:, :, 384:]], axis=-1)


def directml(x):
    import onnxruntime as ort
    from onnx import TensorProto as T
    from onnx import helper as h
    from w39_dec18b_dml import adapter

    domain = x.shape[-1]

    def t(name, shape):
        return h.make_tensor_value_info(name, T.FLOAT, shape)

    graph = h.make_graph(
        [h.make_node("MatMul", ["design", "coef"], ["logits"])],
        "paired-menu",
        [t("design", ["N", domain]), t("coef", [domain, 1])],
        [t("logits", ["N", 1])],
    )
    spec = h.make_model(graph, ir_version=9, opset_imports=[h.make_opsetid("", 17)])
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = opts.inter_op_num_threads = 1
    opts.enable_mem_pattern = False
    opts.add_session_config_entry("session.disable_cpu_ep_fallback", "1")
    dev = adapter()
    session = ort.InferenceSession(
        spec.SerializeToString(),
        sess_options=opts,
        providers=[("DmlExecutionProvider", {"device_id": str(dev)})],
    )
    session.disable_fallback()
    assert session.get_providers()[0] == "DmlExecutionProvider"

    def score(a, b):
        xx = np.ascontiguousarray(a.reshape(-1, domain), dtype="f4")
        yy = np.ascontiguousarray(b.reshape(-1, 1), dtype="f4")
        return session.run(None, {"design": xx, "coef": yy})[0].reshape(a.shape[:-1])

    return score


def mirror(score, x, coef):
    a = score(x, coef)
    b = score(x[:, ::-1], coef)[:, ::-1]
    gap = np.max(np.abs(a - b))
    err = np.max(np.abs(a - x @ coef))
    if max(err, gap) > 1e-4 or not np.isfinite(a + b).all():
        raise ValueError("Device parity")
    return log_softmax((a + b) / 2, axis=1), float(err), float(gap)


def gpu_menu(w, out, safe):
    from w39_dec18b_editor import cases

    start = time.monotonic()
    tab = feature_table(w, safe)
    rows = records(w)
    pilot = representation(tab, rows[:20])
    score = directml(pilot)
    mirror(score, pilot, np.linspace(-0.05, 0.05, pilot.shape[-1]))
    safe()
    allx = representation(tab, rows)
    y = np.array([r["y"] for r in rows])
    tr, dev, te = [
        np.array([r["fold"] == f for r in rows])
        for f in ("train", "calibration", "test")
    ]
    user = np.array([r["user"] for r in rows])
    task = np.array([r["task"] for r in rows])
    samples = cases()
    demo = representation(
        tab,
        [
            {"prefix": s["draft"], "menu": [m["text"] for m in s["menu"]]}
            for s in samples
        ],
    )
    mu = allx[tr].mean((0, 1))
    sd = allx[tr].std((0, 1)).clip(0.01)
    # Matched direct ablation retains length, overlap and cosine. No current label as input.
    scores = {}
    lines = []
    applied = []
    arrays = {}
    for tag, K in [("direct", 3), ("needs_channels", 32), ("full", allx.shape[-1])]:
        safe()
        keep = np.arange(allx.shape[-1]) < K
        if tag == "needs_channels":
            keep[53:82] = True
        x = (allx - mu) / sd * keep
        q = (demo - mu) / sd * keep
        g = np.column_stack([np.ones(len(y)), x.mean(1), x.std(1)])
        binary, _ = study(
            np.stack([np.zeros_like(g), g], axis=1).reshape(len(g) * 2, -1),
            (y > 0).astype(int),
            tr,
        )
        _, weights = study(
            x.reshape(-1, x.shape[-1]), np.maximum(0, y - 1), tr & (y > 0)
        )
        safe()
        pred, err, gap = mirror(score, x, weights)
        pred = np.column_stack([binary[:, 0], binary[:, 1, None] + pred])
        L = loss(pred, y)
        scores[tag] = L
        lines.append(
            [
                tag,
                int(te.sum()),
                float(means(L[dev], user[dev]).mean()),
                float(means(L[te], user[te]).mean()),
                err,
                gap,
            ]
        )
        arrays[tag] = pred[te]
        choice, _, _ = mirror(score, q, weights)
        mask = np.array([[m["allowed"] for m in s["menu"]] for s in samples])
        bad = int((~mask[np.arange(len(mask)), choice.argmax(1)]).sum())
        after = np.where(mask, choice, -np.inf).argmax(1)
        assert mask[np.arange(len(mask)), after].all()
        applied.append([tag, len(mask), bad, 0])
        arrays["demo_" + tag] = choice
    target = out / "predictions.npz"
    np.savez(target, **arrays, id=np.array([r["id"] for r in rows])[te])
    return {
        "source": lane.pin(w / "jobs/G68/done.json"),
        "forecastPin": lane.pin(target),
        "columns": [
            "ranker",
            "test menus",
            "development nats",
            "test nats",
            "device error",
            "order difference",
        ],
        "rows": lines,
        "demonstration": applied,
        "paired": contrast(
            scores["direct"][te], scores["full"][te], user[te], task[te], "frozen"
        ),
        "cost": time.monotonic() - start,
    }
