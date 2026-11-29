"""TP77. Join verified event ratings in their registered order, reusing the human baseline."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from day_cpu import DAY
from day_g14_coverage import INPUT, PREFIX
from day_gpu import verified
from rapid_agreement import classification
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_event_features import Q28
from rapid_head_check import bound
from rapid_marks import core, digest
from rapid_outside import GENERATION
from rapid_responsibility import FIELD, comparison
from word_table_lane import read, write

W_SOURCE = "fbb692c9601c14df2de3226fabf0efa9d3569c81e8522219a31b327114c51678"
PRIOR = "d89187c7e46ecb1ed44bf215fe2cd614fff277be3e6df73b88e6f5e67b9de6f4"


def decode(raw, expected_pin, ident):
    if hashlib.sha256(raw).hexdigest() != expected_pin:
        raise ValueError("Saved appraisal answer changed")
    (row,) = json.loads(raw)
    parsed = core.valid_features(json.loads(row["response"]))
    if row["id"] != ident or parsed is None or parsed != row["values"]:
        raise ValueError("Unexpected appraisal ID, field order or answer")
    return parsed


def inputs(check):
    prior = ROOT / "TP77-responsibility-a"
    if confirmed(prior) != PRIOR:
        raise ValueError("Earlier responsibility return differs")
    old = read(prior / "receipt.json")["result"]
    full = DAY / "jobs/G14r"
    w = read(bound(full / "receipt.json", W_SOURCE))
    verified(full, w["owner"]["registration"])
    prefix = read(bound(full / "W-prefix.json", PREFIX))
    transfer = read(ROOT / "Q28-transfer.json")
    if (
        not transfer["nativeExited"]
        or not transfer["ownedFlockReleased"]
        or transfer["sourceReceiptPin"] != old["BReceipt"]
        or old["BReceipt"] != Q28
        or (prefix["firstOrdinal"], prefix["nextOrdinal"], prefix["valid"])
        != (0, 928, 928)
    ):
        raise ValueError("Unexpected B or W source binding")
    folder = Path(transfer["mirror"])
    b = read(bound(folder / "receipt.json", Q28))
    names = list(core.FEATURES)
    for role, file, h in (
        ("B", folder / "B/protocol.json", b["artifacts"]["B/protocol.json"]),
        ("W", full / "W/protocol.json", w["artifacts"]["W/protocol.json"]),
    ):
        protocol = read(bound(file, h))
        if (
            protocol["inputPin"] != INPUT
            or protocol["schema"]["required"] != names
            or protocol["width"] != 1
            or protocol["think"] is not False
            or protocol["options"]["temperature"] != 0
            or protocol["options"]["seed"] != 23
        ):
            raise ValueError(f"{role} source protocol differs")
    fields = ["text_id", "prolific_id", FIELD]
    frame = pd.read_csv(
        bound(GENERATION, old["generationPin"]),
        sep="\t",
        quoting=csv.QUOTE_NONE,
        dtype=str,
        usecols=fields,
        keep_default_na=False,
    )
    roster = [
        (digest("R37:23:envent:" + ident), person, value)
        for ident, person, value in frame[fields].itertuples(index=False, name=None)
    ]
    if (
        len(roster) != 6600
        or len({r[0] for r in roster}) != 6600
        or digest("\n".join(r[0] for r in roster)) != INPUT
        or len({r[1] for r in roster}) != 2379
        or any(not r[1] for r in roster)
    ):
        raise ValueError("Original event roster changed")
    bv, wv, target = [], [], []
    bchain = hashlib.sha256()
    wchain = hashlib.sha256()
    for i, (ident, _, human) in enumerate(roster):
        if i % 64 == 0:
            check()
        name = f"from-{i:06d}.json"
        bp = b["artifacts"]["B/" + name]
        bv.append(decode((folder / "B" / name).read_bytes(), bp, ident))
        bchain.update(bytes.fromhex(bp))
        if i < 928:
            path = ROOT / "jobs/G14/W" / name
            wp = prefix["files"][name]
            wchain.update(bytes.fromhex(wp))
        else:
            path = full / "W" / name
            wp = w["artifacts"]["W/" + name]
        wv.append(decode(path.read_bytes(), wp, ident))
        target.append(float(human) if human not in ("", "NA") else np.nan)
    y = np.asarray(target)
    if (
        not np.all(np.isnan(y) | np.isin(y, [1, 2, 3, 4, 5]))
        or int(np.isfinite(y).sum()) != old["tables"]["B-writer"]["paired"]
        or {"B": bchain.hexdigest(), "W": wchain.hexdigest()} != old["ratingPins"]
    ):
        raise ValueError("Human scale or original readout differs")
    source = {
        "BReceipt": Q28,
        "WReceipt": W_SOURCE,
        "originalPrefix": PREFIX,
        "roster": INPUT,
        "previousReceipt": PRIOR,
        "generation": old["generationPin"],
        "fields": names,
        "draws": 2000,
    }
    return (
        source,
        np.asarray(bv),
        np.asarray(wv),
        y,
        np.array([r[1] for r in roster]),
        old["tables"]["B-writer"],
    )


def run(out, check):
    from day_event_agreement_check import compare

    src, b, w, y, who, carried = inputs(check)
    write(out / "input.json", src)
    results = []
    for build, calc in (("a", comparison), ("b", compare)):
        result = {"fields": {}, "B-writer": carried}
        for i, field in enumerate(src["fields"]):
            check()
            cell = calc(b[:, i], w[:, i], who, check)
            cell["CW"] = classification(cell["kappa"]["value"])
            result["fields"][field] = cell
            write(out / f"{build}-{field}.json", cell)
        result["W-writer"] = calc(w[:, src["fields"].index(FIELD)], y, who, check)
        write(out / f"build-{build}.json", result)
        results.append(result)
    return src, results
