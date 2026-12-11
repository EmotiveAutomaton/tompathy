"""Round 42's descriptive four-fold adjustment of the TP97b time-prompt contrasts."""

import hashlib
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cards import CHANNELS
from w39_source import COSO
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed

PARENT = "7768c57030c09771b87da8c52898a5e89626048e1203375f931e0b213647d59f"


def folds(people, parent="TP97b"):
    ordered = sorted(
        set(people),
        key=lambda p: hashlib.sha256(("R42:" + parent + ":fold:" + str(p)).encode()).digest(),
    )
    lookup = {person: i % 4 for i, person in enumerate(ordered)}
    return np.asarray([lookup[p] for p in people])


def adjust(reading, plain, group, people, parent="TP97b"):
    """Subtract only the held-out prediction's plain-feature contribution."""
    fold = folds(people, parent)
    adjusted = np.empty_like(reading, dtype=float)
    for held in range(4):
        train, test = fold != held, fold == held
        means = np.nanmean(plain[train], axis=0)
        if not np.isfinite(means).all() or not test.any():
            raise ValueError("The cross-fit has an empty feature or fold")
        x = np.where(np.isfinite(plain), plain, means)
        design = np.column_stack((np.ones(len(x)), group, ~group, x))
        coefficient = np.linalg.lstsq(design[train], reading[train], rcond=None)[0]
        adjusted[test] = reading[test] - x[test] @ coefficient[-plain.shape[1] :]
    return adjusted, fold


def measure(week, check):
    import op_cell_contrast as op
    from w39_waves import frozen

    parent_path = week / "cards/TP97b/result.json"
    require_pin(parent_path, PARENT)
    parent = lane.read(parent_path)
    selftest = lane.read(week / "week41/selftests/cell_contrast.json")
    if not selftest["passed"]:
        raise ValueError("The parent's contrast operator failed its selftest")
    require_pin(Path(op.__file__), selftest["sha256"])
    rows, data = frozen(week, COSO, ("ten",), check)
    selected = np.asarray([r["kind"] in ("future", "past") for r in rows])
    records = [r for r, keep in zip(rows, selected, strict=True) if keep]
    people = np.asarray([r["writer"] for r in records])
    future = np.asarray([r["kind"] == "future" for r in records])
    session = np.asarray([r["session"] for r in records])
    if len(records) != 5888 or future.sum() != 2944:
        raise ValueError("The parent's two time-prompt groups differ")
    ratings, reader_pins = answer_panel(week, "G50", 8832)
    values = np.asarray([ratings[r["id"]] for r in records], float)
    plain = np.column_stack(
        (np.log([len(r["text"].split()) for r in records]), signed(values))
    )
    cal_path = week / "cards/TP160-cal-coso/result.json"
    cal = lane.read(cal_path)["sources"]["coso"]
    pins = {
        "parent": PARENT,
        "reader": reader_pins,
        "calibration": lane.pin(cal_path),
        "operator": lane.pin(Path(op.__file__)),
        "frozen": lane.pin(week / "jobs/Q37" / COSO / "done.json"),
    }
    tables = {}
    folder = week / "cards/TP163-TP97b"
    for channel in ("SEEKING", "SADNESS", "PRIDE"):
        check()
        reading = data["ten"][selected, CHANNELS.index(channel)]
        left = future if channel == "SEEKING" else ~future
        original_key = (
            "futureMinusPast/" if channel == "SEEKING" else "pastMinusFuture/"
        ) + channel
        cleared, fold = adjust(reading, plain, left, people)
        comparisons = {}
        for label, outcome in (
            ("original", reading),
            ("length", plain[:, 0]),
            ("pleasantness", plain[:, 1]),
            ("adjusted", cleared),
        ):
            check()
            path = folder / f"{channel}-{label}.json"
            binding = {"pins": pins, "channel": channel, "form": label}
            if path.exists():
                saved = lane.read(path)
                if saved["binding"] != binding:
                    raise ValueError("The saved contrast has different inputs")
                result = saved["result"]
            else:
                result = op.run(outcome, left, ~left, session, people, B=2000, seed=23)
                lane.write(path, {"binding": binding, "result": result})
            comparisons[label] = result
        old = parent["tables"][original_key]["result"]
        correlations = []
        for x in plain.T:
            good = np.isfinite(x)
            correlations.append(float(np.corrcoef(x[good], left[good])[0, 1]))
        tables[channel] = {
            "comparisons": comparisons,
            "parentContrast": old["strat"],
            "replayMatches": bool(
                np.isclose(
                    old["strat"], comparisons["original"]["strat"], rtol=0, atol=1e-12
                )
            ),
            "plainGroupCorrelations": correlations,
        }
    return {
        "unit": "TP163-TP97b",
        "pins": pins,
        "tables": tables,
        "texts": len(records),
        "writers": len(set(people)),
        "foldWriters": [len(set(people[fold == k])) for k in range(4)],
        "missingPlain": (~np.isfinite(plain)).sum(axis=0).tolist(),
        "readerAgreement": cal["agreement"],
        "adjustment": "Four writer-disjoint folds, balanced in SHA-256 order using R42:TP97b:fold:. Linear least squares includes both prompt indicators and an intercept. Only the two plain-feature contributions are removed. Missing plain features use training-fold means.",
        "limit": "The reader's pleasantness can be noisy, leaving too little adjustment. This form has no registered simulation or verdict. The cohort consists of older adults writing to assigned prompts.",
    }
