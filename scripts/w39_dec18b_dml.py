"""Fixed-shape fp32 BERT graph for the two already held MiniLM checkpoints."""

import ctypes as C
import json
import time
import uuid
from pathlib import Path

import numpy as np

BATCH = 64
CAP = 128


def adapter():
    # Match the DXGI index DirectML consumes, avoiding assumptions about the integrated GPU.
    void = C.c_void_p

    def call(p, i, r, *args):
        return C.WINFUNCTYPE(r, void, *args)(
            C.cast(p, C.POINTER(C.POINTER(void)))[0][i]
        )

    fac = void()
    iid = (C.c_char * 16).from_buffer_copy(
        uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le
    )
    if C.windll.dxgi.CreateDXGIFactory1(C.byref(iid), C.byref(fac)) != 0:
        raise RuntimeError("DXGI")
    matches = []
    names = []
    try:
        for i in range(16):
            dev = void()
            if (
                call(fac, 12, C.c_long, C.c_uint, C.POINTER(void))(fac, i, C.byref(dev))
                != 0
            ):
                break
            try:
                buf = C.create_string_buffer(512)
                if call(dev, 10, C.c_long, void)(dev, buf) != 0:
                    raise RuntimeError("DXGI description")
                name = C.wstring_at(C.addressof(buf))
                vram = int.from_bytes(buf.raw[272:280], "little")
                flags = int.from_bytes(buf.raw[304:308], "little")
                names.append((name, vram, flags, buf.raw[296:304].hex()))
                if (
                    "NVIDIA GEFORCE RTX 4070 SUPER" in " ".join(name.upper().split())
                    and vram > 10 * 2**30
                    and not flags
                ):
                    matches.append(i)
            finally:
                call(dev, 2, C.c_ulong)(dev)
    finally:
        call(fac, 2, C.c_ulong)(fac)
    # Windows can present several display endpoints on the one physical board.
    # Admission independently checks nvidia-smi for exactly one matching card.
    if not matches or matches[0] != 0:
        raise ValueError(f"No registered primary adapter: {names}")
    return matches[0]


def graph(model):
    import onnx
    from onnx import TensorProto as T
    from onnx import helper as h
    from onnx import numpy_helper as nh
    from safetensors.numpy import load_file

    weights = load_file(model / "model.safetensors")
    config = json.loads((model / "config.json").read_bytes())
    assert [
        config[k]
        for k in (
            "hidden_size",
            "num_attention_heads",
            "num_hidden_layers",
            "hidden_act",
        )
    ] == [384, 12, 6, "gelu"]
    nodes = []
    init = []

    def val(a):
        key = "w" + str(len(init))
        init.append(nh.from_array(np.asarray(a), key))
        return key

    def op(kind, *args, **kw):
        name = "v" + str(len(nodes))
        nodes.append(h.make_node(kind, list(args), [name], name=name, **kw))
        return name

    def linear(x, k):
        return op(
            "Add",
            op("MatMul", x, val(weights[k + ".weight"].T.copy())),
            val(weights[k + ".bias"]),
        )

    def norm(x, k):
        return op(
            "LayerNormalization",
            x,
            val(weights[k + ".weight"]),
            val(weights[k + ".bias"]),
            epsilon=float(config["layer_norm_eps"]),
        )

    x = op("Gather", val(weights["embeddings.word_embeddings.weight"]), "ids", axis=0)
    x = norm(
        op(
            "Add",
            x,
            val(
                weights["embeddings.position_embeddings.weight"][:CAP]
                + weights["embeddings.token_type_embeddings.weight"][0]
            ),
        ),
        "embeddings.LayerNorm",
    )
    shape = val([BATCH, CAP, 12, 32])
    for i in range(6):
        key = f"encoder.layer.{i}."
        q, k, v = [
            op(
                "Transpose",
                op("Reshape", linear(x, key + "attention.self." + z), shape),
                perm=[0, 2, 3, 1] if z == "key" else [0, 2, 1, 3],
            )
            for z in ["query", "key", "value"]
        ]
        att = op(
            "Softmax",
            op("Add", op("Mul", op("MatMul", q, k), val(np.float32(32**-0.5))), "mask"),
            axis=-1,
        )
        merged = op(
            "Reshape",
            op("Transpose", op("MatMul", att, v), perm=[0, 2, 1, 3]),
            val([BATCH, CAP, 384]),
        )
        x = norm(
            op("Add", linear(merged, key + "attention.output.dense"), x),
            key + "attention.output.LayerNorm",
        )
        z = linear(x, key + "intermediate.dense")
        z = op(
            "Mul",
            op("Mul", z, val(np.float32(0.5))),
            op(
                "Add",
                op("Erf", op("Mul", z, val(np.float32(2**-0.5)))),
                val(np.float32(1)),
            ),
        )
        x = norm(
            op("Add", linear(z, key + "output.dense"), x), key + "output.LayerNorm"
        )
    pooled = op("ReduceSum", op("Mul", x, "pool"), val([1]), keepdims=0)
    inputs = [
        h.make_tensor_value_info(n, t, s)
        for n, t, s in [
            ("ids", T.INT32, [BATCH, CAP]),
            ("mask", T.FLOAT, [BATCH, 1, 1, CAP]),
            ("pool", T.FLOAT, [BATCH, CAP, 1]),
        ]
    ]
    g = h.make_graph(
        nodes,
        "frozen128",
        inputs,
        [h.make_tensor_value_info(pooled, T.FLOAT, [BATCH, 384])],
        init,
    )
    art = h.make_model(g, ir_version=9, opset_imports=[h.make_opsetid("", 17)])
    onnx.checker.check_model(art)
    return art.SerializeToString()


class Frozen:
    def __init__(self, model, device, out):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.tok = Tokenizer.from_file(str(model / "tokenizer.json"))
        self.tok.enable_truncation(max_length=CAP)
        self.tok.enable_padding(length=CAP, pad_id=0, pad_token="[PAD]")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        opts.inter_op_num_threads = 1
        opts.enable_mem_pattern = False
        opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        opts.enable_profiling = True
        opts.profile_file_prefix = str(out / "pilot")
        self.s = ort.InferenceSession(
            graph(model),
            sess_options=opts,
            providers=[("DmlExecutionProvider", {"device_id": str(device)})],
        )
        self.s.disable_fallback()
        if self.s.get_providers()[0] != "DmlExecutionProvider":
            raise ValueError("DirectML unavailable")

    def encode(self, items):
        n = len(items)
        if not 0 < n <= BATCH:
            raise ValueError("Batch size")
        t = self.tok.encode_batch(items + [""] * (BATCH - n))
        mask = np.array([x.attention_mask for x in t], np.float32)
        ids = np.array([x.ids for x in t], np.int32)
        x = self.s.run(
            None,
            {
                "ids": ids,
                "mask": (mask[:, None, None, :] - 1) * 10000,
                "pool": mask[:, :, None] / mask.sum(1)[:, None, None],
            },
        )[0][:n]
        return x / np.linalg.norm(x, axis=1, keepdims=True), sum(
            bool(x.overflowing) for x in t[:n]
        )

    def pilot(self, path):
        import torch
        from transformers import AutoModel

        torch.set_num_threads(1)
        model = AutoModel.from_pretrained(
            path,
            local_files_only=True,
            trust_remote_code=False,
            attn_implementation="eager",
        ).eval()
        texts = [
            "Keep the original.",
            "A café needs a second reader.",
            "",
            "One day at a time. " * 70,
            "The editor asked for fewer words.",
            "🌞",
        ]
        tt = self.tok.encode_batch(texts)
        ids = torch.tensor([x.ids for x in tt])
        m = torch.tensor([x.attention_mask for x in tt])
        with torch.inference_mode():
            y = model(ids, attention_mask=m).last_hidden_state
            cpu = torch.nn.functional.normalize(
                (y * m[..., None]).sum(1), dim=1
            ).numpy()
        ticks = []
        err = []
        for _ in range(2):
            t = time.monotonic()
            pred, truncated = self.encode(texts)
            ticks.append(time.monotonic() - t)
            err.append(float(abs(cpu - pred).max()))
            assert truncated == 1 and np.isfinite(pred).all()
        trace = json.loads(Path(self.s.end_profiling()).read_bytes())
        dml = sum(
            r.get("args", {}).get("provider") == "DmlExecutionProvider" for r in trace
        )
        if not dml or max(err) > 0.00015:
            raise ValueError(f"GPU parity failed: {dml}, {err}")
        return {
            "cold": ticks[0],
            "warm": ticks[1],
            "maxError": max(err),
            "directMLNodes": dml,
        }
