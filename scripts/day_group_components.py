"""TP87: reproduce TP70's original blog panel and assess split-author component stability."""

import hashlib
from pathlib import Path

import numpy as np
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_group_return import DESIGN, DISPLAY, rotation
from rapid_head_check import HEAD, bound, read
from rapid_worry_repeat import PREP, ROSTER, WEEK, vector_return
from scipy.optimize import linear_sum_assignment
from scipy.stats import rankdata
from word_table_lane import write

TABLE = "84c2cdd1d4ffa45c2b02f918ff725436054c6ca145e61b35a5cde8f87337a2d6"


def inputs():
    table = read(
        bound(Path("engine/validation/readers-tp70-groups-2026-11.json"), TABLE)
    )
    old = ROOT / "TP70-design-a"
    if (
        confirmed(old) != DESIGN
        or table["designReceiptPin"] != DESIGN
        or table["tagHeadPin"] != HEAD
    ):
        raise ValueError("Different TP70 author design or tag heads")
    original = read(old / "receipt.json")["result"]
    folder, vector = vector_return()
    if original["blogSource"] != PREP:
        raise ValueError("TP70 and TP61 author sources differ")
    with np.load(
        bound(folder / "author-index.npz", vector["files"]["author-index.npz"]),
        allow_pickle=False,
    ) as f:
        ids = f["authors"].astype(str)[f["all"] > 0]
    with np.load(
        bound(old / "blog.npz", original["files"]["blog.npz"]), allow_pickle=False
    ) as f:
        x = f["x"]
        if (
            x.shape != (5426, 384)
            or len(set(ids)) != len(x)
            or not np.array_equal(f["owner"], np.arange(len(x)))
        ):
            raise ValueError("Blog authors differ from the TP70 input order")
    with np.load(bound(WEEK / "TP58-candidate-b/payload/models/tags.npz", HEAD)) as f:
        scores = x @ f["weights"].T
    half = np.array(
        [hashlib.sha256(("TP87:fold:" + name).encode()).digest()[0] % 2 for name in ids]
    )
    blog = table["sources"]["blog"]
    n = blog["full"]["floors"]["rot"]["count"]
    if blog["pairOrder"] != DISPLAY or n != 3 or not np.isfinite(scores).all():
        raise ValueError("TP70 original column order, floor or panel differs")
    source = {
        "tp70Aggregate": TABLE,
        "designReceipt": DESIGN,
        "authorVectors": PREP,
        "roster": ROSTER,
        "tagHead": HEAD,
        "lengthAdjustedAuthorFile": original["files"]["blog.npz"],
        "authors": len(x),
        "halfCounts": np.bincount(half, minlength=2).tolist(),
    }
    return source, scores, half, np.asarray(blog["pairCorrelations"]), n


def loadings(matrix, n):
    if n == 1:
        values, vectors = np.linalg.eigh(matrix)
        return vectors[:, -1:] * np.sqrt(values[-1])
    rows = rotation(matrix, n)["tags"]
    return np.array([rows[tag]["loadings"] for tag in DISPLAY])


def align(a, b):
    cosine = a.T @ b / np.outer(np.linalg.norm(a, axis=0), np.linalg.norm(b, axis=0))
    row, col = linear_sum_assignment(-np.abs(cosine))
    return col, cosine[row, col]


def first(scores, half, original, floor, check):
    matrices = [
        np.corrcoef(rankdata(rows, axis=0), rowvar=False)
        for rows in (scores, scores[half == 0], scores[half == 1])
    ]
    if not np.allclose(matrices[0], original, rtol=0, atol=1e-8):
        raise ValueError("TP70 full-panel rank matrix did not reproduce")
    result = {}
    for k in range(max(0, floor - 1), min(len(DISPLAY), floor + 1) + 1):
        check()
        if k == 0:
            result["0"] = []
            continue
        full, left, right = (loadings(m, k) for m in matrices)
        left_order, _ = align(full, left)
        _, congruence = align(left[:, left_order], right)
        rows = []
        for i in range(k):
            v = full[:, i]
            anchor = int(np.argmax(np.abs(v)))
            v = v * np.sign(v[anchor])
            c = float(abs(congruence[i]))
            rows.append(
                {
                    "anchor": DISPLAY[anchor],
                    "loadings": dict(zip(DISPLAY, v.tolist(), strict=True)),
                    "salient": [
                        t for t, val in zip(DISPLAY, v, strict=True) if abs(val) >= 0.40
                    ],
                    "halfCongruence": c,
                    "keptForNaming": c >= 0.85,
                }
            )
        result[str(k)] = sorted(
            rows, key=lambda r: (r["anchor"], tuple(r["loadings"].values()))
        )
    return {"rotatedFloor": floor, "components": result}


def run(out, check):
    from day_group_components_check import independent

    source, scores, half, original, n = inputs()
    write(out / "input.json", source)
    results = []
    for key, fn in (("a", first), ("b", independent)):
        check()
        table = fn(scores, half, original, n, check)
        write(out / f"build-{key}.json", table)
        results.append(table)
    return source, results
