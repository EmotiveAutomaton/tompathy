"""Paired agreement of the two original readers, released as aggregate counts only."""

import hashlib
import json

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

PANELS = {
    "TP142-gate": ("Q67", "G38", "standing", 300),
    "TP143-gate": ("Q69", "G40", "standards", 1104),
    "TP144-gate": ("Q70", "G41", "hurt", 1500),
}


def agreement(left, right, labels, target=None):
    a, b = (np.asarray(v) for v in (left, right))
    if a.ndim != 1 or b.shape != a.shape or len(set(labels)) != len(labels):
        raise ValueError("Unaligned reader panels")
    if not all(
        np.issubdtype(v.dtype, np.integer) and np.isin(v, range(-1, len(labels))).all()
        for v in (a, b)
    ):
        raise ValueError("Unknown reader code")
    paired = (a >= 0) & (b >= 0)
    original = np.zeros((len(labels), len(labels)), dtype=int)
    np.add.at(original, (a[paired], b[paired]), 1)
    confusion = original
    if target is not None:
        idx = labels.index(target)
        confusion = np.zeros((2, 2), dtype=int)
        np.add.at(
            confusion,
            ((a[paired] == idx).astype(int), (b[paired] == idx).astype(int)),
            1,
        )
    n = int(confusion.sum())
    # Integer arithmetic keeps a constant or empty panel explicitly undefined.
    chance = int(confusion.sum(axis=0) @ confusion.sum(axis=1))
    denominator = n * n - chance
    kappa = (
        (n * int(np.trace(confusion)) - chance) / denominator if denominator else None
    )
    return {
        "labels": labels,
        "BbyW": original.tolist(),
        "gateLabels": labels if target is None else ["other", target],
        "gateBbyW": confusion.tolist(),
        "paired": n,
        "Bmissing": int((a < 0).sum()),
        "Wmissing": int((b < 0).sum()),
        "bothMissing": int(((a < 0) & (b < 0)).sum()),
        "kappa": kappa,
        "passed": kappa is not None and kappa >= 0.60,
    }


def measure(week, name, check):
    q, g, kind, count = PANELS[name]
    verified = week / "week41/verified"
    path = verified / "panels" / (q + ".json")
    panel = lane.read(path)
    qs = verified / "03" / (q + ".json")
    require_pin(qs, panel["sourceReceiptPin"])
    gdir = week / "jobs" / g
    gs = gdir / "done.json"
    receipt = lane.read(gs)
    bind = gdir / "input-binding.json"
    require_pin(bind, receipt["sourceBinding"])
    source = lane.read(bind)
    arm = receipt["arms"]["W-r41_" + kind]
    qarm = lane.read(qs)["arms"]["B-r41_" + kind]
    if (
        panel["inputBinding"] != source
        or panel["arm"] != qarm
        or source["rows"] != count
    ):
        raise ValueError("Different source texts, order or reader receipt")
    folder = gdir / ("W-r41_" + kind)
    require_pin(folder / "protocol.json", arm["protocolPin"])
    require_pin(folder / "rows.jsonl", arm["rowsPin"])
    schema = lane.read(folder / "protocol.json")["schema"]["properties"]
    fields = sorted(schema)
    labels = {k: schema[k]["enum"] for k in fields}
    if panel["fields"] != fields or panel["choices"] != labels:
        raise ValueError("Answer forms differ between readers")
    ids = []
    codes = []
    with (folder / "rows.jsonl").open(encoding="utf8") as f:
        for i, line in enumerate(f):
            row = json.loads(line)
            if row["index"] != i or row["binding"] != arm["protocolPin"]:
                raise ValueError("Workstation row protocol differs")
            ids.append(row["id"])
            val = row["values"]
            codes.append(
                [labels[k].index(val[k]) for k in fields]
                if val is not None
                else [-1] * len(fields)
            )
    b, w = np.asarray(panel["ordinalCodes"]), np.asarray(codes)
    if (
        len(set(ids)) != count
        or b.shape != w.shape
        or w.shape != (count, len(fields))
        or hashlib.sha256("\n".join(ids).encode()).hexdigest() != source["orderPin"]
        or not all(
            (np.all(x < 0, axis=1) | np.all(x >= 0, axis=1)).all()
            and int((x[:, 0] >= 0).sum()) == ar["valid"]
            for x, ar in ((w, arm), (b, qarm))
        )
    ):
        raise ValueError("Invalid complete-pair or original row binding")
    check()
    targets = {"standing": "fall", "hurt_who": "close"}
    return {
        "unit": name,
        "threshold": 0.60,
        "rows": count,
        "inputBinding": source,
        "sourceReceiptPins": {"B": lane.pin(qs), "W": lane.pin(gs)},
        "fields": {
            k: agreement(b[:, i], w[:, i], labels[k], targets.get(k))
            for i, k in enumerate(fields)
        },
        "limit": "Agreement measures consistency between these two readers. They can make the same mistake.",
    }
