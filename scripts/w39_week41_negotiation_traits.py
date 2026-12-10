"""Five negotiation trait ratings against display tags and the frozen worry score."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_frozen import REG
from w39_leg40_vectors import save_batch
from w39_week41_dyads import ROLES, turn_roles, turn_vectors
from w39_week41_trait_rotations import cpu_encoder
from w39_week41_traits import NEEDS, TRAITS, summarize_routes


def panel_inputs(week, check, reader=None):
    import op_trait_need as op
    from tompathy_engine.packs.trigger import TAGS
    from week_display_contract import GROUPS

    test = lane.read(week / "week41/selftests/trait_need.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Trait operator failed its selftest")
    source = week.parent / "readers/data/casino/data/casino.json"
    raw_pin = lane.read(week / "cards/TP129-binding/result.json")["sourcePin"]
    require_pin(source, raw_pin)
    roles, who = turn_roles(week)
    data, tags = turn_vectors(week, roles, check)
    fields = (
        "openness-to-experiences",
        "extraversion",
        "agreeableness",
        "conscientiousness",
        "emotional-stability",
    )
    traits = np.array(
        [
            [
                float(d["participant_info"][role]["personality"]["big-five"][k])
                for k in fields
            ]
            for d in lane.read(source)
            for role in ROLES
        ]
    )
    if traits.shape != (2060, 5) or not np.all((traits >= 1) & (traits <= 7)):
        raise ValueError("Incomplete or out-of-range role trait ratings")
    traits[:, -1] = 8 - traits[:, -1]

    folder = week / "leg40/inputs"
    manifest = folder / "q62-turns.json"
    meta = lane.read(manifest)
    if meta["tp20SourcePin"] != raw_pin:
        raise ValueError("Traits and Q62 turns come from different releases")
    worry, worry_x, ww, wb, head_pin = turn_worry(week, roles, meta, folder, check)
    marks = np.column_stack(
        [
            *(
                data["tags"][:, [TAGS.index(tag) for tag in GROUPS[need]]].mean(axis=1)
                for need in NEEDS[:4]
            ),
            worry,
        ]
    )
    if marks.shape != (11919, 5) or not np.isfinite(marks).all():
        raise ValueError("Incomplete turn readings")
    pins = {
        "operatorPin": test["sha256"],
        "sourcePin": raw_pin,
        "turnManifestPin": lane.pin(manifest),
        "turnVectorReceiptPin": lane.pin(folder / "Q62-source/done.json"),
        "tagHeadPin": lane.pin(tags),
        "worryHeadPin": head_pin,
        "worryRegistration": REG,
    }
    if reader is not None:
        marks, reader_info = reader_marks(week, reader, worry, check)
        pins.update(reader_info)
    return data, who, traits, marks, worry_x, ww, wb, pins


def reader_columns(codes, worry):
    from day_need import NEEDS as choices

    names = ("competence", "respect", "belonging", "meaning")
    if any(code is not None and code not in choices for code in codes):
        raise ValueError("Unknown negotiation need code")
    marked = np.array([code is not None and code != "none" for code in codes])
    columns = np.array(
        [[code == need for need in names] for code in codes], dtype=float
    )
    columns[~marked] = np.nan
    return np.column_stack((columns, worry))


def reader_marks(week, reader, worry, check):
    from day_need import validate
    from w39_leg40_gpu import hash_ids

    job = week / "jobs" / {"B": "Q75", "W": "G46"}[reader]
    if reader == "B" and not (job / "done.json").exists():
        from w39_week41_gpu import filler_rows
        from w39_week41_paired_needs import NEED, decode, delivered

        blob, receipt = delivered(week, "Q75")
        turns = filler_rows(week, "turns", check)
        if receipt["input"] != {
            "rows": len(turns),
            "orderPin": hash_ids(r["id"] for r in turns),
            "textPin": hash_ids(hashlib.sha256(r["text"].encode()).hexdigest() for r in turns),
        }:
            raise ValueError("Delivered reader B codes differ from the workstation's original turn order")
        need, _ = decode(blob, receipt)
        values = [None if i < 0 else NEED[i] for i in need]
        return reader_columns(values, worry), {
            "readerJobPin": receipt["sourceReceiptPin"],
            "readerCodesPin": receipt["codesPin"],
            "validAnswers": receipt["valid"],
            "namedMarks": sum(c is not None and c != "none" for c in values),
        }
    receipt = lane.read(job / "done.json")
    binding_file = job / "input-binding.json"
    require_pin(binding_file, receipt["sourceBinding"])
    binding = lane.read(binding_file)
    arm = reader + "-need"
    meta = receipt["arms"][arm]
    answers = job / arm / "rows.jsonl"
    require_pin(answers, meta["rowsPin"])
    require_pin(job / arm / "protocol.json", meta["protocolPin"])
    inputs = week / "leg40/inputs"
    manifest = lane.read(inputs / "q62-turns.json")
    source = inputs / manifest["file"]
    require_pin(source, manifest["sha256"])
    keys, texts, codes = [], [], []
    with (
        gzip.open(source, "rt", encoding="utf-8") as rows,
        answers.open(encoding="utf-8") as scored,
    ):
        for i, (turn, row) in enumerate(
            zip(map(json.loads, rows), map(json.loads, scored), strict=True)
        ):
            if i % 500 == 0:
                check()
            key = hashlib.sha256(f"R41:turn:{i}".encode()).hexdigest()
            if (row["index"], row["id"], row["binding"]) != (
                i,
                key,
                meta["protocolPin"],
            ):
                raise ValueError(
                    "Reader answer differs from the original turn order or protocol"
                )
            keys.append(key)
            texts.append(hashlib.sha256(turn[2].encode()).hexdigest())
            answer = row["values"]
            if answer is not None and validate(answer) is None:
                raise ValueError("Invalid saved paired need/change reading")
            codes.append(None if answer is None else answer["need"])
    if (
        binding
        != {"rows": 11919, "orderPin": hash_ids(keys), "textPin": hash_ids(texts)}
        or len(keys) != 11919
        or sum(code is not None for code in codes) != meta["valid"]
    ):
        raise ValueError("The completed reader panel differs from its source binding")
    return reader_columns(codes, worry), {
        "readerJobPin": lane.pin(job / "done.json"),
        "readerRowsPin": meta["rowsPin"],
        "readerProtocolPin": meta["protocolPin"],
        "validAnswers": meta["valid"],
        "namedMarks": sum(c is not None and c != "none" for c in codes),
    }


def trait_panel(week, check, reader=None):
    import op_trait_need as op

    data, who, traits, marks, _, _, _, pins = panel_inputs(week, check, reader)
    scope = "Table G. The first four columns average the registered display tags."
    if reader is not None:
        scope = f"Table M. The first four columns use reader {reader}'s named need marks. Missing and none answers contribute no named mark."
    result = op.run(
        data["x"],
        who,
        traits,
        marks=marks,
        pairing=(0, 1, 2, 3, 4),
        k=16,
        direct=True,
        seed=41,
        trait_names=TRAITS,
        need_names=NEEDS,
    )
    return {
        **pins,
        "people": None,
        "dialogueRoles": len(traits),
        "dialogues": 1030,
        "texts": len(who),
        "traits": TRAITS,
        "needs": ["Competence", "Respect", "Acceptance", "Meaning", "Stress"],
        "void": result["void"],
        "reason": result["reason"],
        "routes": summarize_routes(op, result),
        "scope": scope
        + " Stress uses the separately trained worry encoder and linear head. Neuroticism is eight minus the released emotional-stability rating.",
        "limit": "The source identifies roles within each negotiation. A participant may appear in more than one role, and partners can enter different folds. All rule outputs are descriptive for dialogue roles.",
    }


def turn_worry(week, roles, meta, folder, check):
    models = week.parent / "week-20261122"
    require_pin(models / "registration.json", REG)
    pins = lane.read(models / "registration.json")["models"]
    encoder = week.parent / "trigger/export-worry-a/rp-worry-1/encoder"
    for name, expected in pins.items():
        if name.startswith("worry/"):
            require_pin(encoder / name.removeprefix("worry/"), expected)
    head = models / "TP58-candidate-b/payload/models/worry.npz"
    require_pin(head, pins["worry.npz"])
    with np.load(head, allow_pickle=False) as d:
        weights, bias = d["weights"].reshape(1, -1), d["bias"].reshape(-1)
    path = folder / meta["file"]
    require_pin(path, meta["sha256"])
    with gzip.open(path, "rt", encoding="utf8") as f:
        turns = list(map(json.loads, f))
    if len(turns) != len(roles) or not np.array_equal(
        roles, np.array([r[:2] for r in turns])
    ):
        raise ValueError("Worry inputs and turn encodings differ in order")
    cache = week / "week41/rotation-inputs/worry-negotiation"
    cache.mkdir(parents=True, exist_ok=True)
    encode = None
    scores, values = [], []
    for start in range(0, len(roles), 100):
        check()
        batch = turns[start : start + 100]
        file = cache / f"from-{start:05}.npz"
        if not file.exists():
            if encode is None:
                encode = cpu_encoder(encoder, check)
            save_batch(
                file,
                x=encode([r[2] for r in batch]),
                start=np.asarray(start),
                source=np.asarray(meta["sha256"]),
                registration=np.asarray(REG),
            )
        with np.load(file, allow_pickle=False) as z:
            if (
                int(z["start"]),
                str(z["source"]),
                str(z["registration"]),
                z["x"].shape,
            ) != (start, meta["sha256"], REG, (len(batch), weights.shape[1])):
                raise ValueError("Changed cached worry input or model")
            x = z["x"]
            values.append(x)
            scores.append((x @ weights.T + bias).ravel())
    return (
        np.concatenate(scores),
        np.concatenate(values),
        weights,
        bias,
        pins["worry.npz"],
    )
