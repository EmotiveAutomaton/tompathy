"""Recover only missing tag-encoder vectors for the original Q57 opening panel."""

import hashlib

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit
from w39_frozen import REG
from w39_leg40_vectors import save_batch
from w39_week41_atlas import Q57
from w39_week41_trait_rotations import cpu_encoder


def recover(week, models, check):
    import rapid_q24b as original

    job = week / "jobs/Q57"
    require_pin(job / "done.json", Q57)
    info = lane.read(job / "done.json")
    require_pin(job / "opening-keys.json", info["orderPin"])
    pairs = lane.read(job / "opening-keys.json")
    ids = [row[0] for row in pairs]
    keys, index = np.unique([row[1] for row in pairs], return_inverse=True)
    if len(ids) != 138833 or len(set(ids)) != len(ids) or len(keys) != 124171:
        raise ValueError("Q57 opening roster differs")
    reg = models.parent / "registration.json"
    require_pin(reg, REG)
    pins = lane.read(reg)["models"]
    for name, h in pins.items():
        if name.startswith("need/") or name == "tags.npz":
            require_pin(models / name, h)
    with np.load(models / "tags.npz", allow_pickle=False) as d:
        weights, bias = d["weights"], d["bias"]
    by_key = {key: i for i, key in enumerate(keys)}
    vectors = np.empty((len(keys), weights.shape[1]), dtype=np.float32)
    seen = np.zeros(len(keys), bool)
    cache = week / "week41/rotation-inputs/blog-tag-vectors"
    cache.mkdir(exist_ok=True, parents=True)
    encode = texts = None
    worst = 0.0
    for name, h in sorted(info["batches"].items()):
        check()
        source = job / "batches" / name
        require_pin(source, h)
        with np.load(source, allow_pickle=False) as z:
            selected = z["id"]
            real = z["tags"]
        dest = cache / name
        if not dest.exists():
            if encode is None:
                original.check = check
                _, texts = original.load_inputs()
                encode = cpu_encoder(models / "need", check)
            part = [texts[k] for k in selected]
            if any(
                hashlib.sha256(t.encode()).hexdigest() != k
                for t, k in zip(part, selected, strict=True)
            ):
                raise ValueError("Q57 content keys differ")
            x = encode(part)
            if not np.allclose(expit(x @ weights.T + bias), real, rtol=0, atol=1e-5):
                raise ValueError("Recovered vectors fail the original tag readout")
            save_batch(
                dest,
                id=selected,
                x=x,
                source=np.asarray(h),
                registration=np.asarray(REG),
            )
        with np.load(dest, allow_pickle=False) as z:
            if (
                str(z["registration"]) != REG
                or str(z["source"]) != h
                or not np.array_equal(z["id"], selected)
            ):
                raise ValueError("Stale blog tag-encoder vectors")
            x = z["x"]
        positions = [by_key[k] for k in selected]
        if (
            len(set(positions)) != len(positions)
            or seen[positions].any()
            or x.shape != (len(positions), weights.shape[1])
        ):
            raise ValueError("Repeated or incomplete Q57 tag vectors")
        gap = float(np.max(np.abs(expit(x @ weights.T + bias) - real)))
        if not np.isfinite(gap) or gap > 1e-5:
            raise ValueError("Tag forecasts differ from Q57")
        worst = max(worst, gap)
        seen[positions] = True
        vectors[positions] = x
    if not seen.all():
        raise ValueError("Incomplete Q57 reconstruction")
    return ids, vectors[index], weights, bias, worst
