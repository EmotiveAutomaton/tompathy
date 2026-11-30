"""Recover only the unsaved CoSoWELL need-encoder vectors for the TP97 rotated controls."""

import os
import time

import numpy as np

import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_frozen import REG
from w39_rosters import staged
from w39_source import COSO

ORIGINAL = "19838c604b73166d94629c92414aa8791061b4eeaa55ebdab1351a3b78599b84"


def validate_vectors(vectors, ids, old_ids, logits, weights, bias):
    if not np.array_equal(ids, old_ids):
        raise ValueError("The original CoSoWELL batch order differs")
    if vectors.shape != (len(ids), weights.shape[1]) or not np.isfinite(vectors).all():
        raise ValueError("The recovered vectors are incomplete")
    if not np.allclose(vectors @ weights.T + bias, logits, rtol=1e-4, atol=1e-5):
        raise ValueError("The recovered vectors differ from the 19 original tag logits")


def run(week, out, name, guard):
    if name != COSO:
        raise ValueError("This recovery is registered for CoSoWELL only")
    old = week / "jobs/Q37" / COSO
    require_pin(old / "done.json", ORIGINAL)
    original = lane.read(old / "done.json")
    require_pin(fit.ROOT / "registration.json", REG)
    for key, digest in lane.read(fit.ROOT / "registration.json")["models"].items():
        if key.startswith("need/") or key == "tags.npz":
            require_pin(fit.MODELS / key, digest)
    with np.load(fit.MODELS / "tags.npz", allow_pickle=False) as head:
        weights, bias = head["weights"], head["bias"]
    rows = staged(week, name)
    if original["rows"] != len(rows) or original["source"] != name or original["registration"] != REG:
        raise ValueError("Original source roster changed")
    dest = out / "batches"
    dest.mkdir(exist_ok=True)
    pins = {}
    pos = 0
    encode = None
    start = time.monotonic()
    for filename, digest in sorted(original["batches"].items()):
        guard.check()
        source = old / "batches" / filename
        require_pin(source, digest)
        with np.load(source, allow_pickle=False) as data:
            ids, logits = data["id"], data["tagLogits"]
        batch = rows[pos:pos + len(ids)]
        ordered = np.array([row["id"] for row in batch])
        if not np.array_equal(ordered, ids):
            raise ValueError("Recovered source order differs")
        path = dest / filename
        if path.exists():
            with np.load(path, allow_pickle=False) as saved:
                validate_vectors(saved["needX"], saved["id"], ids, logits, weights, bias)
        else:
            if encode is None:
                encode = fit.encoder("need", 128)
            vectors = encode([row["text"] for row in batch])
            validate_vectors(vectors, ordered, ids, logits, weights, bias)
            temp = path.with_suffix(f".{time.time_ns()}.partial")
            fit.persist(temp, id=ordered, needX=vectors)
            os.replace(temp, path)
        pos += len(batch)
        pins[filename] = lane.pin(path)
        if len(pins) == 1:
            lane.write(out / "first100.json", {"rows":pos, "seconds":time.monotonic()-start})
        lane.write(out / "progress.json", {"at":lane.now(), "rows":pos, "total":len(rows)})
    if pos != len(rows):
        raise ValueError("Original batches did not exhaust the staged source")
    return dict(rows=pos, source=name, registration=REG, originalReceiptPin=ORIGINAL, batches=pins)
