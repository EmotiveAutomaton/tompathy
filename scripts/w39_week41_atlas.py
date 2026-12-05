"""TP157. Aggregate Q57 opening occurrences with the original Q45 marks and Q20 worry forecasts."""

import json
import os

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import Q20_PIN, Q45_PIN

Q57 = "f9c457ebe7889baacfb7c115feed2257c9bcac40a4a434e72b16d409036f8d95"
NEEDS = ("competence", "respect", "belonging", "meaning", "body", "romance", "money")


def fit_topics(x, inverse, check, out):
    from scipy.sparse import csr_matrix

    n, dim = x.shape
    weights = np.bincount(inverse, minlength=n)
    rng = np.random.default_rng(41)
    checkpoint = out / "lloyd.npz"
    if checkpoint.exists():
        with np.load(checkpoint, allow_pickle=False) as f:
            centres, start = f["centres"], int(f["step"])
            if str(f["source"]) != Q57 or centres.shape != (256, dim):
                raise ValueError("Atlas checkpoint source differs")
    else:
        # Sample distinct texts proportionally to opening count. Every assignment and update uses all openings.
        centres = x[rng.choice(n, 256, replace=False, p=weights / weights.sum())].copy()
        start = 0
    norm = np.einsum("ij,ij->i", x, x)

    def assign(c):
        labels = np.empty(n, dtype=np.int32)
        nearest = np.empty(n, dtype=np.float32)
        cn = np.einsum("ij,ij->i", c, c)
        for i in range(0, n, 4096):
            check()
            part = x[i : i + 4096]
            distances = norm[i : i + len(part), None] + cn - 2 * (part @ c.T)
            labels[i : i + len(part)] = j = distances.argmin(axis=1)
            nearest[i : i + len(part)] = distances[np.arange(len(part)), j]
        return labels, nearest

    for step in range(start, 300):
        labels, nearest = assign(centres)
        table = csr_matrix(
            (weights.astype(np.float64), (labels, np.arange(n))), shape=(256, n)
        )
        counts = np.bincount(labels, weights=weights, minlength=256)
        updated = (table @ x / np.maximum(counts[:, None], 1)).astype(x.dtype)
        empty = np.flatnonzero(counts == 0)
        if len(empty):
            updated[empty] = x[np.argsort(-nearest, kind="stable")[: len(empty)]]
        moved = float(np.linalg.norm(updated - centres))
        centres = updated
        with (out / "lloyd.partial").open("wb") as f:
            np.savez(f, centres=centres, step=step + 1, source=Q57)
        os.replace(out / "lloyd.partial", checkpoint)
        lane.write(
            out / "progress.json",
            {"phase": "k-means", "iteration": step + 1, "movement": moved},
        )
        if moved == 0:
            break
    labels, _ = assign(centres)
    return centres, labels, step + 1 if start < 300 else start


def atlas(week, check):
    import week_spark as fit
    from day_need import validate

    out = week / "cards/TP157-atlas"
    out.mkdir(exist_ok=True, parents=True)
    job = week / "jobs/Q57"
    require_pin(job / "done.json", Q57)
    proof = lane.read(job / "done.json")
    require_pin(job / "opening-keys.json", proof["orderPin"])
    pairs = lane.read(job / "opening-keys.json")
    ids = [r[0] for r in pairs]
    keys, inverse = np.unique([r[1] for r in pairs], return_inverse=True)
    if len(pairs) != 138833 or len(set(ids)) != len(pairs) or len(keys) != 124171:
        raise ValueError("Q57 census differs")
    source = fit.ROOT / "jobs/Q20"
    require_pin(source / "receipt.json", Q20_PIN)
    original = lane.read(source / "receipt.json")["outputs"]
    position = {k: i for i, k in enumerate(keys)}
    x = np.empty((len(keys), 384), dtype=np.float32)
    worry = np.full(len(keys), np.nan)
    for i, (name, pin) in enumerate(sorted(proof["batches"].items())):
        if i % 40 == 0:
            check()
            lane.write(
                out / "progress.json",
                {"phase": "binding", "batches": i, "total": len(proof["batches"])},
            )
        vectors = job / "batches" / name
        require_pin(vectors, pin)
        scores = source / ("scores-" + name)
        require_pin(scores, original[scores.name])
        with (
            np.load(vectors, allow_pickle=False) as v,
            np.load(scores, allow_pickle=False) as s,
        ):
            source_index = {k: j for j, k in enumerate(s["ids"].tolist())}
            if len(source_index) != len(s["ids"]):
                raise ValueError("Duplicate source score key")
            batch = v["id"].tolist()
            index = [position[k] for k in batch]
            if np.isfinite(worry[index]).any() or len(set(batch)) != len(batch):
                raise ValueError("Repeated Q57 content vector")
            x[index] = v["x"]
            worry[index] = s["worry"].reshape(-1)[[source_index[k] for k in batch]]
    if not np.isfinite(x).all() or not np.isfinite(worry).all():
        raise ValueError("Incomplete Q20 score coverage")
    q45 = week / "jobs/Q45"
    require_pin(q45 / "done.json", Q45_PIN)
    require_pin(q45 / "rows.jsonl", lane.read(q45 / "done.json")["rowsPin"])
    marks = {}
    wanted = set(ids)
    with (q45 / "rows.jsonl").open(encoding="utf8") as f:
        for line in f:
            row = json.loads(line)
            if row["id"] in wanted:
                value = row["values"]["B-need"]
                if row["id"] in marks or (
                    value is not None and validate(value) is None
                ):
                    raise ValueError("Invalid or duplicate Q45 opening")
                marks[row["id"]] = value
    if set(marks) != wanted:
        raise ValueError("Missing Q45 opening")
    centres, assignment, iterations = fit_topics(x, inverse, check, out)
    labels = assignment[inverse]
    valid = np.array([marks[k] is not None for k in ids])
    need = np.array(
        [
            NEEDS.index(marks[k]["need"])
            if marks[k] and marks[k]["need"] in NEEDS
            else -1
            for k in ids
        ]
    )
    change = np.array(
        [
            {"gain": 1, "loss": -1}.get(marks[k]["change"], 0) if marks[k] else 0
            for k in ids
        ]
    )
    rows = []
    for cl, centre in enumerate(centres):
        select = labels == cl
        total, denom = int(select.sum()), int((select & valid).sum())
        if (assignment == cl).sum() < 2 or np.any(
            np.all(x[assignment == cl] == centre, axis=1)
        ):
            raise ValueError("A proposed centre reproduces a source vector")
        parts = {}
        for group, flag in (("all", None), ("gain", 1), ("loss", -1)):
            base = select & valid
            group_rows = base if flag is None else base & (change == flag)
            # Joint shares of all valid marks. The gain and loss columns use that same denominator.
            parts[group] = {
                name: float(np.sum(group_rows & (need == j)) / denom)
                if denom >= 200
                else None
                for j, name in enumerate(NEEDS)
            }
        rows.append(
            {
                "centre": centre.tolist(),
                "openings": total,
                "validMarks": denom,
                "shares": parts,
                "meanWorry": float(worry[inverse[select]].mean()),
            }
        )
    result = {
        "schema": "ToMpathy-TP157-atlas-1",
        "encoder": "Q57 frozen Q20 base encoder",
        "seed": 41,
        "k": 256,
        "dimensions": 384,
        "openings": len(ids),
        "validMarks": int(valid.sum()),
        "iterations": iterations,
        "needNames": list(NEEDS),
        "denominator": "All valid reader B marks in the region, including none. Gain and loss are joint shares. Below 200 valid marks every share is null.",
        "worry": "Original Q20 forecasts from the trained worry encoder and head, matched to Q57 vectors by content key.",
        "sourceReceiptPins": {"Q20": Q20_PIN, "Q45": Q45_PIN, "Q57": Q57},
        "regions": rows,
    }
    lane.write(out / "ATLAS41.json", result)
    return {
        "atlasPin": lane.pin(out / "ATLAS41.json"),
        "openings": len(ids),
        "uniqueTexts": len(keys),
        "validMarks": int(valid.sum()),
        "regions": len(rows),
        "suppressedRegions": sum(r["validMarks"] < 200 for r in rows),
        "iterations": iterations,
        "sourceReceiptPins": result["sourceReceiptPins"],
    }
