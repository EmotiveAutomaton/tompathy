"""Apply Round 42's form A comparison to the four original TP95 event readings."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES, RATINGS
from w39_week41_plain import event_plain_rows
from w39_week42_cards import agreement_stats, qualified
from w39_week42_lead import claim_word, margins

PARENT_FILE = "docs/exchange/r39/block-01/results/TP95.json"
PARENT_PIN = "944855230e79df51f78df664dd1a9e67e3d468eb5426118faebe55ab1e9ac6cb"


def half_mask(people, half):
    """Select whole writers using the packet's fixed, row-order-independent split."""
    from w39_week42_blocks import writer_halves

    if half is None:
        return np.ones(len(people), dtype=bool)
    if half not in (0, 1):
        raise ValueError("Writer half must be zero or one")
    keys = sorted(set(people.tolist()))
    selected = dict(zip(keys, writer_halves(keys), strict=True))
    return np.asarray([selected[key] == half for key in people])


def checkpoint_folder(week, unit):
    folder = week / "cards" / unit
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def fit(week, check, *, half=None):
    unit = "TP163-TP95" if half is None else f"TP168-TP163-TP95/half-{half}"
    op = qualified(week, "lead")
    parent_file = week.parent.parent / PARENT_FILE
    require_pin(parent_file, PARENT_PIN)
    parent = lane.read(parent_file)["result"]
    if (
        parent["card"] != "TP95"
        or parent["readerFields"] != list(FEATURES)
        or parent["writerFields"] != RATINGS
    ):
        raise ValueError("The released parent compares different fields")
    calibration_path = week / "cards/TP163-cal/result.json"
    calibration = lane.read(calibration_path)
    cal = calibration["sources"]["events"]
    p = week / "copies/events.npz"
    require_pin(p, lane.read(p.with_suffix(".json"))["pin"])
    with np.load(p, allow_pickle=False) as f:
        ids, people, y, b, w = (f[k] for k in ("id", "writer", "Y", "B", "W"))
    if (len(set(ids)), len(set(people))) != (6600, 2379) or agreement_stats(
        people, b, w
    ) != cal["agreement"]:
        raise ValueError("The parent and calibration writer populations differ")
    if calibration["operatorPin"] != lane.pin(week / "bundle42/ops/op_lead.py"):
        raise ValueError("The calibration used a different operator")
    plain, src = event_plain_rows(week, ids.tolist())
    agreement = cal["agreement"]["textPearson"]
    if (
        np.max(
            np.abs(
                plain[:, 1]
                - (
                    b[:, FEATURES.index("pleasantness")]
                    - b[:, FEATURES.index("unpleasantness")]
                )
            )
        )
        > 0
    ):
        raise ValueError("First-reader valence differs from the source")
    pins = {
        "parent": PARENT_PIN,
        "events": lane.pin(p),
        "calibration": lane.pin(calibration_path),
        "lengthSource": lane.pin(src),
        "operator": calibration["operatorPin"],
    }
    result = {}
    selected = half_mask(people, half)
    base = checkpoint_folder(week, unit)
    check()
    for reader, codes in (("B", b), ("W", w)):
        for field in ("pleasantness", "self_responsblt"):
            index = FEATURES.index(field)
            reading, target = codes[:, index], y[:, RATINGS.index(field)]
            good = np.isfinite(reading) & np.isfinite(target)
            old_pair = next(
                c for c in parent["readers"][reader]["pairs"] if c["j"] == index
            )
            observed = op._spear(reading[good], target[good])
            if not np.isclose(observed, old_pair["own"], rtol=0, atol=1e-10):
                raise ValueError(
                    f"Parent skill differs for {reader}/{field}: {observed} versus {old_pair['own']}"
                )
            good &= selected
            forms = {}
            for label, x, reliability in (
                ("length", plain[:, :1], [1.0]),
                ("signed", plain, [1.0, agreement]),
            ):
                if field == "pleasantness" and label != "length":
                    continue
                check()
                checkpoint = base / f"{reader}-{field}-{label}.json"
                binding = {
                    "pins": pins,
                    "reader": reader,
                    "field": field,
                    "form": label,
                    **({"half": half} if half is not None else {}),
                }
                if checkpoint.exists():
                    saved = lane.read(checkpoint)
                    if saved["binding"] != binding:
                        raise ValueError("Private form A checkpoint differs")
                    forms[label] = saved["result"]
                    continue
                measured = op.run(
                    target[good],
                    reading[good],
                    x[good],
                    group=people[good],
                    rel_b=reliability,
                    score_names=[field],
                )
                lane.write(checkpoint, {"binding": binding, "result": measured})
                forms[label] = measured
            registered = "length" if field == "pleasantness" else "signed"
            measured = forms[registered]
            m, mc, _ = margins(cal)
            result[reader + "-" + field] = {
                "parentAssociation": observed,
                "texts": int(good.sum()),
                "writers": len(set(people[good])),
                "registered": registered,
                "plainReliability": [1.0]
                if registered == "length"
                else [1.0, agreement],
                "role": "primary" if field == "pleasantness" else "descriptive",
                "forms": forms,
                "rule": claim_word(op, measured, forms["length"], cal),
                "verdicts": {
                    kind: op.verdict(
                        measured, kind, {"leads": m, "leads_corrected": mc}.get(kind)
                    )
                    for kind in ("leads", "leads_corrected", "adds", "trails")
                },
            }
    return {
        "unit": unit,
        "pairs": result,
        "pins": pins,
        "agreement": agreement,
        "textRows": int(selected.sum()),
        "writers": len(set(people[selected])),
        "marginSource": calibration["sources"]["events"]["tablePin"],
        "limit": "The outcome is the writer’s retrospective rating of an event. Folds, intervals and donor shuffles keep writers together.",
    }


def measure(week, check):
    from w39_cpu import guarded_child

    dest = week / "cards/TP163-TP95/operator-result.json"
    if not dest.exists():
        cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week)]
        if guarded_child(cmd, check):
            raise RuntimeError("TP95 comparison stopped before saving its result")
    result = lane.read(dest)
    if result["pins"]["parent"] != PARENT_PIN or result["pins"]["operator"] != lane.pin(
        week / "bundle42/ops/op_lead.py"
    ):
        raise ValueError("The saved form A result differs from the registered inputs")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    week = Path(sys.argv[1])
    use_operators(week)
    lane.write(
        week / "cards/TP163-TP95/operator-result.json",
        fit(week, lambda: check(week, Path(os.environ["W39_BLOCK_DIR"]))),
    )
