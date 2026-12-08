"""Rotate the original event head weights jointly, keeping the component encoders separate."""

import gzip
import json
from contextlib import chdir
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from scipy.special import expit
from w39_leg40_vectors import save_batch
from w39_week41_traits import NEEDS, TRAITS, inputs


def cpu_encoder(encoder, check):
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(2)
    tokenizer = AutoTokenizer.from_pretrained(
        encoder, local_files_only=True, trust_remote_code=False
    )
    model = (
        AutoModel.from_pretrained(
            encoder,
            local_files_only=True,
            trust_remote_code=False,
            torch_dtype=torch.float32,
            attn_implementation="eager",
        )
        .to("cpu")
        .eval()
    )

    def encode(texts):
        piece = []
        with torch.inference_mode():
            for j in range(0, len(texts), 32):
                check()
                tokens = tokenizer(
                    texts[j : j + 32],
                    max_length=128,
                    padding=True,
                    truncation=True,
                    return_tensors="pt",
                )
                hidden = model(**tokens).last_hidden_state
                piece.append(
                    lane.core.pooled(hidden, tokens.attention_mask, torch).numpy()
                )
        return np.concatenate(piece)

    return encode


def worry_vectors(week, models, expected, check):
    from rapid_outside import REG as RAPID_REGISTER
    from w39_frozen import REG

    week_models = week.parent / "week-20261122/registration.json"
    require_pin(week_models, REG)
    model_pins = lane.read(week_models)["models"]
    encoder = week.parent / "trigger/export-worry-a/rp-worry-1/encoder"
    for f, h in model_pins.items():
        if f.startswith("worry/"):
            check()
            require_pin(encoder / f.removeprefix("worry/"), h)
    require_pin(models / "worry.npz", model_pins["worry.npz"])
    rapid = week.parent / "rapid-20261127"
    reg = rapid / "registration.json"
    require_pin(reg, RAPID_REGISTER)
    manifest = rapid / "inputs/inputs.json"
    require_pin(manifest, lane.read(reg)["inputManifest"])
    source = rapid / "inputs/envent.jsonl.gz"
    require_pin(source, lane.read(manifest)["files"][source.name])
    ids = np.load(week / "copies/carry/envent-ids.npy", allow_pickle=False)
    with gzip.open(source, "rt", encoding="utf8") as f:
        rows = {r["id"]: r["text"] for r in map(json.loads, f)}
    if len(rows) != 6600 or set(rows) != set(ids.tolist()):
        raise ValueError("Worry source rows differ from the bound event marks")
    cache = week / "week41/rotation-inputs/worry-events"
    cache.mkdir(parents=True, exist_ok=True)
    with np.load(models / "worry.npz", allow_pickle=False) as d:
        weights, bias = d["weights"].reshape(1, -1), d["bias"].reshape(-1)
    encode = None
    chunks = []
    worst = 0.0
    for i in range(0, len(ids), 100):
        check()
        keys = ids[i : i + 100]
        file = cache / f"from-{i:05}.npz"
        if not file.exists():
            if encode is None:
                encode = cpu_encoder(encoder, check)
            piece = encode([rows[k] for k in keys])
            save_batch(file, id=keys, x=piece, source=np.asarray(REG))
        with np.load(file, allow_pickle=False) as d:
            if str(d["source"]) != REG or not np.array_equal(d["id"], keys):
                raise ValueError("Changed saved worry-vector source")
            x = d["x"]
        gap = float(
            np.max(np.abs((x @ weights.T + bias).ravel() - expected[i : i + len(x)]))
        )
        if not np.isfinite(gap) or gap > 1e-4:
            raise ValueError(
                "CPU worry vectors fail to reconstruct the saved Q34 scores"
            )
        worst = max(worst, gap)
        chunks.append(x)
    return np.concatenate(chunks), weights, bias, worst


def measure(week, name, check):
    import op_trait_need as op
    from tompathy_engine.packs.trigger import TAGS
    from week_display_contract import GROUPS

    main = name.removeprefix("TP159-")
    source = main.split("-")[1]
    kind = main.rsplit("-", 1)[1]
    parent = week / "cards" / main / "result.json"
    summary = lane.read(parent)
    require_pin(Path(op.__file__), summary["operatorPin"])
    models = week.parent / "week-20261122/TP58-candidate-b/payload/models"
    if source == "negotiation":
        from w39_week41_negotiation_traits import panel_inputs

        data, who, traits, marks, worry, ww, wb, pins = panel_inputs(
            week, check, None if kind == "tags" else kind
        )
        if any(summary.get(key) != value for key, value in pins.items()):
            raise ValueError("Negotiation control and parent input bindings differ")
        x, tag_vectors = data["x"], data["needX"]
        sizes = {
            key: summary[key]
            for key in ("people", "dialogueRoles", "dialogues", "texts")
        }
        if (len(traits), len(who)) != (sizes["dialogueRoles"], sizes["texts"]):
            raise ValueError("Negotiation control and parent role counts differ")
    else:
        with chdir(week.parent.parent):
            x, who, traits, marks, _ = inputs(week, kind, check)
        worry, ww, wb, worst = worry_vectors(week, models, marks[:, -1], check)
        tag_vectors = x
        sizes = {"people": 2379, "texts": 6600, "maxWorryScoreDifference": worst}
    rotation_id = "TP159-TP139-" + source
    if kind == "tags":
        from rapid_head_check import HEAD

        tags = models / "tags.npz"
        require_pin(tags, HEAD)
        with np.load(tags, allow_pickle=False) as d:
            tw, tb = d["weights"], d["bias"]
        group = [[TAGS.index(t) for t in GROUPS[n]] for n in NEEDS[:4]]
        prob = expit(tag_vectors @ tw.T + tb)
        reconstructed = np.column_stack([prob[:, g].mean(axis=1) for g in group])
        if not np.allclose(reconstructed, marks[:, :4], atol=1e-5, rtol=0):
            raise ValueError("Original tag readout differs from the source marks")
    out = week / "cards" / name / "draws"
    out.mkdir(exist_ok=True)
    parent_pin = lane.pin(parent)
    selected = {}
    for i in range(200):
        check()
        file = out / f"{i:03}.json"
        if not file.exists():
            draw = marks.copy()
            if kind == "tags":
                rotated = heads(np.vstack([ww, tw]), rotation_id, "rot", i)
                prob = expit(tag_vectors @ rotated[1:].T + tb)
                draw[:, :4] = np.column_stack([prob[:, g].mean(axis=1) for g in group])
                rw = rotated[:1]
            else:
                rw = heads(ww, rotation_id, "rot", i)
            draw[:, -1] = (worry @ rw.T + wb).ravel()
            sample = op.run(
                x,
                who,
                traits,
                marks=draw,
                k=16,
                direct=True,
                B=1,
                n_perm=1,
                n_shuffle=0,
                seed=41,
                trait_names=TRAITS,
                need_names=NEEDS,
            )
            values = {
                r: {
                    "diagonal": sample[r]["contrast_all"],
                    "pairs": sample[r]["contrast"],
                    "assignment": sample[r]["assignment"]["essay_score"],
                }
                for r in ("direct", "topic")
                if sample.get(r)
            }
            lane.write(file, {"draw": i, "parentPin": parent_pin, "values": values})
        item = lane.read(file)
        if item["draw"] != i or item["parentPin"] != parent_pin:
            raise ValueError("Rotated trait comparison belongs to a different fit")
        for route, values in item["values"].items():
            target = selected.setdefault(route, [])
            target.append([values["diagonal"], *values["pairs"], values["assignment"]])
    bands = {}
    for route, values in selected.items():
        a = np.asarray(values, float)
        if a.shape != (200, 7) or not np.isfinite(a).all():
            raise ValueError("Incomplete rotated trait statistics")
        bands[route] = dict(
            zip(
                ["diagonal", *TRAITS, "assignment"],
                np.quantile(a, [0.025, 0.975], axis=0).T.tolist(),
            )
        )
    return {
        "parentPin": parent_pin,
        "operatorPin": summary["operatorPin"],
        **sizes,
        "draws": 200,
        "bands": bands,
        "limit": "Rotated heads retain their geometry and separate original encoders.",
    }
