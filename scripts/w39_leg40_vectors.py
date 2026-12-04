"""Complete the missing talk tag-encoder vectors and encode ordinary negotiation turns."""

import gzip
import itertools
import json
import os
import time

import numpy as np
import week_spark as fit
import word_table_lane as lane
from day_archive_jobs import AREA, FILES, WIKI, wiki_rows
from rapid_gpu import require_pin
from scipy.special import expit
from w39_frozen import REG
from w39_leg40_gpu import pride
from w39_standing_inputs import Q33_RECEIPT
from w39_talk_order import SALT_PIN


def tag_encoder(guard):
    reg = fit.ROOT / "registration.json"
    require_pin(reg, REG)
    for key, value in lane.read(reg)["models"].items():
        if key.startswith("need/") or key == "tags.npz":
            guard.check()
            require_pin(fit.MODELS / key, value)
    with np.load(fit.MODELS / "tags.npz", allow_pickle=False) as h:
        weights, bias = h["weights"], h["bias"]
    return fit.encoder("need", 128), weights, bias


def save_batch(file, **arrays):
    temp = file.with_name(file.name + "." + str(time.time_ns()) + ".partial")
    fit.persist(temp, **arrays)
    os.replace(temp, file)


def q61(week, out, guard):
    source = week.parent / "day-20261128/archive-b/jobs/Q33"
    receipt = source / "receipt.json"
    require_pin(receipt, Q33_RECEIPT)
    scope_file = week / "cards/TP126-source/result.json"
    scope = lane.read(scope_file)
    if (
        not scope["checked"]
        or not scope["textReadable"]
        or scope["completeTagEncoderVectors"]
    ):
        raise ValueError("Missing-vector condition does not hold")
    salt = week.parent / "day-20261128/archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    require_pin(AREA / WIKI, FILES[WIKI])
    iterator = wiki_rows(AREA / WIKI, salt.read_bytes())
    enc, weights, bias = tag_encoder(guard)
    outdir = out / "batches"
    outdir.mkdir(exist_ok=True)
    files, maximum, count = {}, 0.0, 0
    started = time.monotonic()
    for name, digest in sorted(lane.read(receipt)["artifacts"].items()):
        if not name.startswith("frozen/from-") or not name.endswith(".npz"):
            continue
        guard.check()
        original = source / name
        require_pin(original, digest)
        with np.load(original, allow_pickle=False) as old:
            ids, tags = old["id"], old["tags"]
        rows = list(itertools.islice(iterator, len(ids)))
        if [r["id"] for r in rows] != ids.tolist() or tags.shape != (len(rows), 19):
            raise ValueError("Talk roster differs from the observed TP108 order")
        file = outdir / original.name
        if not file.exists():
            save_batch(file, id=ids, needX=enc([r["text"] for r in rows]))
        with np.load(file, allow_pickle=False) as new:
            x = new["needX"]
            if (
                x.shape != (len(ids), 384)
                or not np.array_equal(new["id"], ids)
                or not np.isfinite(x).all()
            ):
                raise ValueError("Invalid saved talk batch")
            error = float(
                np.max(np.abs(expit(x.astype(float) @ weights.T + bias) - tags))
            )
        maximum = max(maximum, error)
        count += len(rows)
        files[file.name] = lane.pin(file)
        lane.write(
            out / "progress.json",
            {
                "rows": count,
                "total": scope["counts"]["messages"],
                "batches": len(files),
                "at": lane.now(),
            },
        )
        if len(files) == 1 and not (out / "first100.json").exists():
            lane.write(
                out / "first100.json",
                {"rows": count, "seconds": time.monotonic() - started},
            )
    if next(iterator, None) is not None or count != scope["counts"]["messages"]:
        raise ValueError("Original and observed message totals differ")
    return {
        "rows": count,
        "width": 384,
        "tagCount": 19,
        "batches": files,
        "sourceReceiptPin": Q33_RECEIPT,
        "inputPin": lane.pin(scope_file),
        "models": REG,
        "maxTagAbsError": maximum,
        "originalTagsReproduced": maximum <= 1e-5,
        "originalBaseAndTagsReused": True,
    }


def q62(week, out, guard):
    folder = week / "leg40/inputs"
    receipt = folder / "q62-turns.json"
    proof = lane.read(receipt)
    if proof["file"] != "q62-turns.jsonl.gz" or (
        proof["dialogues"],
        proof["participants"],
    ) != (1030, 2060):
        raise ValueError("Negotiation binding differs")
    file = folder / proof["file"]
    require_pin(file, proof["sha256"])
    need, theta, bias = tag_encoder(guard)
    pride_head = pride()
    base = fit.encoder("base", 128)
    outdir = out / "batches"
    outdir.mkdir(exist_ok=True)
    count, files, people = 0, {}, set()
    started = time.monotonic()
    with gzip.open(file, "rt", encoding="utf8") as stream:
        records = map(json.loads, stream)
        while rows := list(itertools.islice(records, 100)):
            guard.check()
            who = np.array([[r[0], r[1]] for r in rows], dtype=np.int64)
            people.update(map(tuple, who.tolist()))
            batch = outdir / f"from-{count:06}.npz"
            if not batch.exists():
                texts = [r[2] for r in rows]
                x, nx = base(texts), need(texts)
                ten = np.column_stack(
                    (fit.channels(x), expit(x @ pride_head[:-1] + pride_head[-1]))
                )
                save_batch(
                    batch,
                    who=who,
                    x=x,
                    needX=nx,
                    ten=ten,
                    tagLogits=nx @ theta.T + bias,
                )
            with np.load(batch, allow_pickle=False) as d:
                if not np.array_equal(who, d["who"]) or any(
                    d[k].shape != (len(who), width) or not np.isfinite(d[k]).all()
                    for k, width in (
                        ("x", 384),
                        ("needX", 384),
                        ("ten", 10),
                        ("tagLogits", 19),
                    )
                ):
                    raise ValueError("Negotiation batch binding or shape differs")
            files[batch.name] = lane.pin(batch)
            count += len(rows)
            lane.write(
                out / "progress.json",
                {
                    "rows": count,
                    "total": proof["ordinaryTurns"],
                    "batches": len(files),
                    "at": lane.now(),
                },
            )
            if len(files) == 1 and not (out / "first100.json").exists():
                lane.write(
                    out / "first100.json",
                    {"rows": count, "seconds": time.monotonic() - started},
                )
    if count != proof["ordinaryTurns"] or len(people) != proof["participants"]:
        raise ValueError("Incomplete negotiation run")
    return {
        "rows": count,
        "participants": len(people),
        "dialogues": proof["dialogues"],
        "batches": files,
        "inputPin": lane.pin(receipt),
        "sourceReceiptPin": proof["bindingPin"],
        "models": REG,
    }
