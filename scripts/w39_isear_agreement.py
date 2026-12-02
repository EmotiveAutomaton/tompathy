"""TP77 paired sentence labels, clustered on the ISEAR respondent."""

import json
import os

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

G23 = "9b0ebd37c17ea38fab20c0daf1a7c899c95ab86a80424625083db41882c5cb79"
META = "3fa1f9025cfa2157baeb7fdddb642e7e574c312e7c7f6915ac021954424c12a4"
Q29_PIN = "87208aafd6bc6345d6a8a3babf98e648d323b93823289b617d01cceb7c66653e"
WHEN = ("none", "ahead", "already", "ongoing")
WHO = ("nobody", "writer", "someone_else")


def prepare(week, check):
    from rapid_q29_agreement import JOINS, REG, decode
    from rapid_sentence_data import CLASSES, WHO as source_who, classes

    if WHEN != CLASSES or WHO != source_who:
        raise ValueError("Registered sentence categories differ")
    rapid = week.parent / "rapid-20261127"
    cfg = rapid / "Q29-registration.json"
    require_pin(cfg, REG)
    bdir = rapid / "verified-Q29-87208aafd6bc"
    require_pin(bdir / "receipt.json", Q29_PIN)
    br = lane.read(bdir / "receipt.json")
    if br["status"] != "complete" or br["owner"]["registration"] != REG:
        raise ValueError("Original B reader did not complete its registration")
    gdir = week / "jobs/G23"
    require_pin(gdir / "done.json", G23)
    wr = lane.read(gdir / "done.json")
    require_pin(gdir / "rows.jsonl", wr["rowsPin"])
    links = rapid / "Q29-inputs/local-parent-joins.json"
    require_pin(links, JOINS)
    by_source = lane.read(links)
    offset = len(by_source["go"])
    source = by_source["isear"]
    meta = week.parent / "person-teacher/cb/isear-meta.json"
    require_pin(meta, META)
    persons = {r[0]: r[1] for r in lane.read(meta)}
    if (offset != 17755 or len(persons) != 7666 or {r[1] for r in source} != persons.keys()
            or len(source) != wr["rows"] or len(source) != 21247):
        raise ValueError("ISEAR roster differs from the source census")
    a, b, writers = [], [], []
    with (gdir / "rows.jsonl").open(encoding="utf8") as stream:
        for i, (ref, response) in enumerate(zip(source, map(json.loads, stream), strict=True)):
            if i % 128 == 0:
                check()
            name = f"B/from-{offset + i:06}.json"
            require_pin(bdir / name, br["artifacts"][name])
            (row,) = lane.read(bdir / name)
            if not row["id"] == response["id"] == ref[0]:
                raise ValueError("B, W and parent roster disagree on sentence order")
            a.append(decode(row))
            b.append(classes(response["values"]["W-sentence"]))
            writers.append(persons[ref[1]])
    _, groups = np.unique(writers, return_inverse=True)
    folder = week / "copies"
    file = folder / "isear-agreement.npz"
    tmp = file.with_suffix(".partial.npz")
    np.savez_compressed(tmp, B=np.array(a, dtype="int8"), W=np.array(b, dtype="int8"), cluster=groups)
    check()
    os.replace(tmp, file)
    lane.write(folder / "isear-agreement.json", {
        "file": file.name, "pin": lane.pin(file), "BReceipt": Q29_PIN, "WReceipt": G23,
        "sentences": len(groups), "reports": len(persons), "writers": len(np.unique(groups)),
    })


def primary(left, right, writers, levels, check):
    _, group = np.unique(writers, return_inverse=True)
    n, k = int(group.max()) + 1, len(levels)
    valid = (left >= 0) & (right >= 0)
    counts = np.zeros((n, k, k), dtype=np.int64)
    np.add.at(counts, (group[valid], left[valid], right[valid]), 1)

    def kappa(tables):
        total = tables.sum(axis=(1, 2))
        expected = (tables.sum(1) * tables.sum(2)).sum(1)
        denom = total**2 - expected
        return np.divide(total * np.trace(tables, axis1=1, axis2=2) - expected, denom,
                         where=denom > 0, out=np.full(len(denom), np.nan))

    total = counts.sum(0)
    value = kappa(total[None])[0]
    rng = np.random.default_rng(23)
    draws = []
    if n >= 2:
        for _ in range(40):
            check()
            weights = rng.multinomial(n, np.full(n, 1 / n), size=50)
            draws.extend(kappa((weights @ counts.reshape(n, -1)).reshape(-1, k, k)))
    finite = np.asarray(draws)[np.isfinite(draws)]
    return {"value": float(value) if np.isfinite(value) else None,
            "interval": np.percentile(finite, [2.5, 97.5]).tolist() if len(finite) else None,
            "validDraws": len(finite), "contingency": total.tolist()}


def measure(week, card, check):
    from day_standing_prefix_check import agreement

    meta = lane.read(week / "copies/isear-agreement.json")
    file = week / "copies/isear-agreement.npz"
    require_pin(file, meta["pin"])
    if (meta["BReceipt"], meta["WReceipt"]) != (Q29_PIN, G23):
        raise ValueError("ISEAR comparison bound to different readers")
    with np.load(file, allow_pickle=False) as f:
        a, b, who = f["B"], f["W"], f["cluster"]
    if (a.shape != b.shape or a.shape != (21247, 2) or who.shape != (len(a),)
            or meta["writers"] != len(np.unique(who)) or meta["writers"] != 1096
            or (meta["reports"], meta["sentences"]) != (7666, len(a))):
        raise ValueError("Paired sentence matrix differs")
    tables = {}
    for field, left, right, levels in (
        ("change", np.sign(a[:, 0]), np.sign(b[:, 0]), ["no change", "change"]),
        ("when", a[:, 0], b[:, 0], list(WHEN)), ("whose", a[:, 1], b[:, 1], list(WHO)),
    ):
        one = primary(left, right, who, levels, check)
        two = agreement(left, right, who, levels, check)
        for key in ("value", "interval", "contingency", "validDraws"):
            if one[key] is None and two[key] is None:
                continue
            if one[key] is None or two[key] is None or not np.allclose(one[key], two[key], atol=1e-10, rtol=0):
                raise ValueError("Independent agreement build differs on " + field + "/" + key)
        tables[field] = {"primary": one, "independent": two}
    return {"card": card, "counts": {k: meta[k] for k in ("sentences", "reports", "writers")},
            "control": {"bothBuildsAgree": True}, "tables": tables, "sourcePins": meta,
            "limit": "Agreement measures reproducibility of the readers’ sentence marks on ISEAR."}
