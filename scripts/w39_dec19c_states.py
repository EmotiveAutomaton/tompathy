"""Unlabelled MiniLM intermediates, with real DirectML placement and independent CPU checks."""

import gc
import json
import os
import re
import time
from pathlib import Path

import numpy as np
import word_table_lane as lane
from w39_dec18b_dml import adapter
from w39_dec19c import digest
from w39_dec19c_data import LEX, roster

TAPS = [2, 4, 5]
VIEWS = ["raw", "mask", "length-control", "delete", "neutral"]
MODEL = "../readers/models/minilm"


def variants(s, seed):
    hits = list(LEX.finditer(s))
    if not hits:
        return [s] * len(VIEWS), 0, 0
    rng = np.random.default_rng(seed)
    pool = [
        m
        for m in re.finditer(r"\b[a-zA-Z]+\b", s)
        if not any(h.start() <= m.start() < h.end() for h in hits)
    ]

    def ending(w):
        return next(
            (
                k
                for k in ("ing", "ed", "ly", "ness", "ion", "s")
                if w.casefold().endswith(k)
            ),
            "",
        )

    controls = []
    for h in hits:
        if not pool:
            break
        rng.shuffle(pool)
        m = min(
            pool,
            key=lambda x: (ending(x[0]) != ending(h[0]), abs(len(x[0]) - len(h[0]))),
        )
        pool.remove(m)
        controls.append(m)
    control = s
    for m in sorted(controls, key=lambda x: -x.start()):
        control = control[: m.start()] + "[MASK]" + control[m.end() :]
    return (
        [s, LEX.sub("[MASK]", s), control, LEX.sub("", s), LEX.sub("something", s)],
        len(hits),
        len(controls),
    )


class Tap:
    def __init__(self, path, folder, cap, index):
        import onnx
        import onnxruntime as ort
        import w39_dec18b_dml as prior
        from tokenizers import Tokenizer

        self.cap = cap
        self.batch = 16 if cap == 128 else 8
        self.token = Tokenizer.from_file(str(path / "tokenizer.json"))
        self.token.enable_truncation(max_length=cap)
        self.token.enable_padding(length=cap, pad_id=0, pad_token="[PAD]")
        old = prior.CAP, prior.BATCH
        try:
            prior.CAP, prior.BATCH = cap, self.batch
            model = onnx.load_from_string(prior.graph(path))
        finally:
            prior.CAP, prior.BATCH = old
        norm = [
            n.output[0] for n in model.graph.node if n.op_type == "LayerNormalization"
        ]
        assert len(norm) == 13
        for i in TAPS:
            model.graph.output.append(
                onnx.helper.make_tensor_value_info(
                    norm[2 * i], onnx.TensorProto.FLOAT, [self.batch, cap, 384]
                )
            )
        onnx.checker.check_model(model)
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = opts.inter_op_num_threads = 1
        opts.enable_mem_pattern = False
        opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        opts.enable_profiling = True
        opts.profile_file_prefix = str(folder / f"pilot-{cap}")
        self.s = ort.InferenceSession(
            model.SerializeToString(),
            sess_options=opts,
            providers=[("DmlExecutionProvider", {"device_id": str(index)})],
        )
        self.s.disable_fallback()
        assert self.s.get_providers()[0] == "DmlExecutionProvider"

    def encode(self, texts):
        k = len(texts)
        assert 0 < k <= self.batch
        t = self.token.encode_batch(texts + [""] * (self.batch - k))
        ids = np.array([x.ids for x in t], np.int32)
        att = np.array([x.attention_mask for x in t], np.float32)
        keep = (att > 0) & (np.array([x.special_tokens_mask for x in t]) == 0)
        keep &= ids != self.token.token_to_id("[MASK]")
        mask = keep.astype(np.float32)
        pool = mask[:, :, None] / mask.sum(1).clip(1)[:, None, None]
        tic = time.monotonic()
        _, *ys = self.s.run(
            None,
            {"ids": ids, "mask": (att[:, None, None, :] - 1) * 10000, "pool": pool},
        )
        sec = time.monotonic() - tic
        last = self.cap - 1 - np.argmax(keep[:, ::-1], axis=1)
        usable = keep.any(1)
        parts = [
            np.stack(
                [(y * pool).sum(1), y[np.arange(len(t)), last] * usable[:, None]], 1
            )
            for y in ys
        ]
        return (
            np.stack(parts, 1)[:k],
            np.array(
                [
                    [int(bool(z.overflowing)), int(not active)]
                    for z, active in zip(t[:k], usable[:k], strict=True)
                ]
            ),
            sec,
        )

    def reference(self, model, text):
        import torch

        t = self.token.encode(text)
        ids = torch.tensor([t.ids])
        att = torch.tensor([t.attention_mask])
        good = np.nonzero(
            (np.array(t.attention_mask) > 0)
            & (np.array(t.special_tokens_mask) == 0)
            & (np.array(t.ids) != self.token.token_to_id("[MASK]"))
        )[0]
        if not len(good):
            return np.zeros((3, 2, 384))
        with torch.inference_mode():
            ys = model(ids, attention_mask=att, output_hidden_states=True).hidden_states
            return np.stack(
                [
                    np.stack(
                        [
                            ys[i][0, good].mean(0).numpy(),
                            ys[i][0, int(good[-1])].numpy(),
                        ]
                    )
                    for i in TAPS
                ]
            )

    def parity(self, model):
        items = [
            "Keep my answer.",
            "I changed my mind.",
            "I was [MASK] after the match.",
            "",
            "Continue with the same request. " * 105,
        ]
        a, _, _ = self.encode(items)
        b = np.stack([self.reference(model, s) for s in items])
        err = float(np.max(np.abs(a - b)))
        raw = Path(self.s.end_profiling())
        n = sum(
            x.get("args", {}).get("provider") == "DmlExecutionProvider"
            for x in json.loads(raw.read_bytes())
        )
        if not n or err > 0.001:
            raise ValueError(f"Device check {n} nodes, deviation {err}")
        return {"nodes": n, "maxError": err}


def hooktest(model, tok):
    import torch

    t = tok.encode("Keep the original answer.")
    ids = torch.tensor([t.ids])
    att = torch.tensor([t.attention_mask])

    def count(eps):
        def apply(layer, args, output):
            a = output[0] if isinstance(output, tuple) else output
            b = a.clone()
            b[:, 1, 0] += eps
            return (b, *output[1:]) if isinstance(output, tuple) else b

        handle = (
            model.encoder.layer[3].register_forward_hook(apply)
            if eps is not None
            else None
        )
        try:
            return model(
                ids, attention_mask=att, output_hidden_states=True
            ).hidden_states
        finally:
            if handle is not None:
                handle.remove()

    model.requires_grad_(False)
    ref = count(None)
    zero = count(0.0)
    assert all(torch.equal(a, b) for a, b in zip(ref, zero, strict=True))
    e = torch.tensor(0.0, requires_grad=True)
    changed = count(e)
    slope = float(torch.autograd.grad(changed[-1][0, 1, 0], e)[0])
    high = count(0.01)
    low = count(-0.01)
    assert torch.equal(high[3], ref[3]) and not torch.equal(high[4], ref[4])
    diff = float((high[-1][0, 1, 0] - low[-1][0, 1, 0]) / 0.02)
    if abs(slope - diff) > 0.002:
        raise ValueError("Derivative mismatch")
    return {
        "layer": 4,
        "zeroExact": True,
        "derivative": slope,
        "finiteDifference": diff,
        "output": "encoder coordinate, no generation logits",
    }


JOBS = {"G73": "events", "G74": "isear", "G75": "menus", "G76": "arena"}
MENU = ["cards/TP215-bind/menus.jsonl", "cards/TP215-bind/result.json"]
BATTLES = [
    "week41/inputs/arena-expanded/blind.jsonl",
    "week41/inputs/arena-expanded/source.json",
    "week42/inputs/arena-second/gate300.jsonl",
]


def material(w, which):
    if which in ("events", "isear"):
        ids, _, texts = roster(w, which)
        return ids, texts, VIEWS, None
    if which == "menus":
        from w39_dec18b_selector import records

        rows = records(w)
        assert len(rows) == 7334 and all(r["audit"] for r in rows)
        # Save candidate-only and pre-menu states separately. No selection is encoded.
        groups = [[r["prefix"], *r["menu"]] for r in rows]
        names = ["pre-menu", *[f"option-{i}" for i in range(5)]]
    else:
        assert which == "arena"
        assert (
            lane.pin(w / BATTLES[0])
            == lane.read(w / BATTLES[1])["payloadPin"]
            == "9bea195dfdfba74d019945406441821cd05babf35e67b8cf88d79740c29d5d6e"
        )
        assert (
            lane.pin(w / BATTLES[2])
            == "dbfe14567cb1ee84681e939a34ec8a2519ebb95c058dd658f0fe6f23a45f17a2"
        )
        rows = []
        for name in BATTLES[::2]:
            with (w / name).open("rb") as stream:
                rows.extend(map(json.loads, stream))
        assert len(rows) == len({r["id"] for r in rows}) == 20300
        groups = [[r["prompt"], r["a"], r["b"]] for r in rows]
        names = ["prompt sequence", "dialogue A", "dialogue B"]
    return [r["id"] for r in rows], [g[0] for g in groups], names, groups


def inputs(w, job):
    from w39_dec18b_gpu import BASE
    from w39_dec19c_data import inputs as sources

    which = JOBS[job]
    return [
        "workstation-gpu-hold.json",
        *[
            BASE + "/" + f
            for f in (
                "intake.json",
                "config.json",
                "tokenizer.json",
                "model.safetensors",
            )
        ],
        *[
            "week42/dec18b/runtime/onnxruntime/capi/" + s
            for s in (
                "DirectML.dll",
                "onnxruntime.dll",
                "onnxruntime_pybind11_state.pyd",
            )
        ],
        *(MENU if job == "G75" else BATTLES if job == "G76" else sources(which, False)),
    ]


def extract(w, out, safe, u):
    import shutil

    import torch
    from transformers import AutoModel

    torch.set_num_threads(1)
    then = time.monotonic()
    index = adapter()
    path = w / MODEL
    model = AutoModel.from_pretrained(
        path,
        local_files_only=True,
        trust_remote_code=False,
        attn_implementation="eager",
    ).eval()
    load = time.monotonic() - then
    which = JOBS[u["id"]]
    results = []
    for cap in [128, 512]:
        safe()
        tic = time.monotonic()
        enc = Tap(path, out, cap, index)
        tm = time.monotonic() - tic
        parity = enc.parity(model)
        if cap == 128:
            hook = hooktest(model, enc.token)
            ids, texts, views, groups = material(w, which)
            order = sorted(range(len(ids)), key=lambda j: digest(["dec19c", ids[j]]))
            assert (
                shutil.disk_usage(w).free
                > 25 * 2**30 + len(ids) * 2 * len(views) * 3 * 2 * 384 * 4
            )
            variants_by_row = [
                variants(texts[i], i + 224) if groups is None else (groups[i], 0, 0)
                for i in order
            ]
            batch = [z[0] for z in variants_by_row]
            n = len(batch)
        checkset = np.random.default_rng(224).choice(n, size=10, replace=False)
        binding = digest(
            [u["inputPins"], cap, TAPS, views, digest(order), lane.pin(__file__)]
        )
        pilots = []
        for pilot in range(3):
            start = time.monotonic()
            sample = sorted(texts, key=len)
            s = [sample[i] for i in np.linspace(0, n - 1, 128, dtype=int)]
            y = []
            for j in range(0, 128, enc.batch):
                safe()
                y.append(enc.encode(s[j : j + enc.batch])[0])
            target = out / f"bench-{cap}-{pilot}.npy"
            np.save(target, np.vstack(y))
            assert np.array_equal(np.load(target, allow_pickle=False), np.vstack(y))
            pilots.append(time.monotonic() - start)
        receipts = []
        for i in range(0, n, 256):
            safe()
            f = out / f"cap{cap}-{i:05d}.npz"
            meta = f.with_suffix(".json")
            key = digest([binding, i])
            if meta.exists():
                rec = lane.read(meta)
                assert rec["key"] == key and rec["pin"] == lane.pin(f)
            else:
                start = time.monotonic()
                x = [s for row in batch[i : i + 256] for s in row]
                unique = list(dict.fromkeys(x))
                ix = {s: j for j, s in enumerate(unique)}
                chunks = []
                stats = []
                busy = 0.0
                for j in range(0, len(unique), enc.batch):
                    safe()
                    a, flags, secs = enc.encode(unique[j : j + enc.batch])
                    chunks.append(a)
                    stats.append(flags)
                    busy += secs
                take = [ix[s] for s in x]
                z = np.vstack(chunks)[take].reshape(-1, len(views), 3, 2, 384)
                flags = np.vstack(stats)[take].reshape(-1, len(views), 2)
                assert np.isfinite(z).all()
                checked = []
                for idx in checkset:
                    if i <= idx < i + len(z):
                        ref = enc.reference(model, batch[idx][0])
                        checked.append(float(abs(z[idx - i, 0] - ref).max()))
                if checked and max(checked) > 0.001:
                    raise ValueError("Individual extraction mismatch")
                with f.with_suffix(".tmp").open("wb") as stream:
                    np.savez(stream, x=z, flags=flags, order=order[i : i + len(z)])
                os.replace(f.with_suffix(".tmp"), f)
                with np.load(f, allow_pickle=False) as saved:
                    assert np.array_equal(saved["x"], z)
                rec = {
                    "key": key,
                    "pin": lane.pin(f),
                    "rows": len(z),
                    "checked": checked,
                    "short": flags.sum(0).tolist(),
                    "wall": time.monotonic() - start,
                    "device": busy,
                    "bytes": f.stat().st_size,
                }
                lane.write(meta, rec)
            receipts.append(rec)
            lane.write(
                out / "progress.json",
                {
                    "cap": cap,
                    "rows": i + rec["rows"],
                    "total": n,
                    "at": lane.now(),
                    "seconds": sum(r["wall"] for r in receipts),
                },
            )
        checks = [e for r in receipts for e in r["checked"]]
        assert len(checks) == 10 and sum(r["rows"] for r in receipts) == n
        results.append(
            dict(
                cap=cap,
                parity=parity,
                compileSec=tm,
                checks=max(checks),
                pilot=pilots,
                pin=digest(receipts),
                short=np.sum([r["short"] for r in receipts], axis=0).tolist(),
                **{
                    key: sum(r[key] for r in receipts)
                    for key in ("device", "wall", "bytes")
                },
            )
        )
        del enc
        gc.collect()
    return {
        "source": which,
        "total": n,
        "views": views,
        "taps": TAPS,
        "hook": hook,
        "devicePasses": results,
        "loadSeconds": load,
        "maskHits": sum(z[1] for z in variants_by_row),
        "controls": sum(z[2] for z in variants_by_row),
        "orderPin": digest(order),
        "model": lane.pin(path / "model.safetensors"),
        "tokenizer": lane.pin(path / "tokenizer.json"),
    }
