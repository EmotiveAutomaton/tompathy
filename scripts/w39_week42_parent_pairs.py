"""Round 42 form A for the original event-impact and recalled-story stress pairs."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cards import CHANNELS
from w39_event import FEATURES
from w39_week42_cards import agreement_stats, old_panels, qualified
from w39_week42_lead import answer_panel, claim_word, margins

PARENTS = {
    "TP163-TP94h": "f33706e95bdd1987b6aaa335c0aa78b59cf15ceb882c073b2e2e3611052263af",
    "TP163-TP104a": "65e0986e9179a43a12d76ddd9ce87952dc8e8edc9fff82c044de1e4dcb638b45",
}


def signed(values):
    return (
        values[:, FEATURES.index("pleasantness")]
        - values[:, FEATURES.index("unpleasantness")]
    )


def inputs(week, name, check):
    parent_path = week / "cards" / name.removeprefix("TP163-") / "result.json"
    require_pin(parent_path, PARENTS[name])
    parent = lane.read(parent_path)
    pins = {"parent": PARENTS[name]}
    if name == "TP163-TP94h":
        from w39_source import WAVES
        from w39_waves import frozen

        rows, data = frozen(week, WAVES, ("ten",), check)
        positions = [i for i, row in enumerate(rows) if row["kind"] == "event"]
        records = [rows[i] for i in positions]
        people, ids, first, second, reader_pins = old_panels(week, "waves-events")
        if ids.tolist() != [row["id"] for row in records] or people.tolist() != [
            row["writer"] for row in records
        ]:
            raise ValueError("The original event and reader rosters differ")
        target = np.asarray(
            [
                float(row["impact"]) if row["impact"] not in (None, "") else np.nan
                for row in records
            ]
        )
        if (abs(target[np.isfinite(target)]) > 10).any():
            raise ValueError("Impact outside its original scale")
        delta = (
            data["ten"][positions, CHANNELS.index("PLAY")]
            - data["ten"][positions, CHANNELS.index("SADNESS")]
        )
        readings = {"B-pleasantness": signed(first), "PLAY-minus-SADNESS": delta}
        original = {
            key: pair["own"]
            for key, pair in zip(
                readings, parent["tables"]["result"]["pairs"], strict=True
            )
        }
        agreement = {
            "agreement": agreement_stats(people, first, second),
            "shape": 511,
            "sourcePins": reader_pins,
        }
        pins.update(
            readers=reader_pins,
            frozen=lane.pin(week / "jobs/Q37" / WAVES / "done.json"),
        )
        cal_unit, source = "TP163-cal", "waves-events"
    else:
        from w39_story import panel

        records, scores, labels, _, worry, channels, *_ = panel(week, check)
        target = scores[:, labels.index("stressful")]
        people = np.asarray([row["writer"] for row in records])
        ratings, reader_pins = answer_panel(week, "G49", 2779)
        if list(ratings) != [row["id"] for row in records]:
            raise ValueError("The original story and reader orders differ")
        first = np.asarray([ratings[row["id"]] for row in records], float)
        readings = {"FEAR": channels[:, CHANNELS.index("FEAR")], "worry": worry}
        original = {
            "FEAR": parent["tables"]["channel"]["pairs"][0]["own"],
            "worry": parent["tables"]["worry"]["pairs"][0]["own"],
        }
        cal_unit, source = "TP160-cal-stories", "stories"
        cal_path = week / "cards" / cal_unit / "result.json"
        cal = lane.read(cal_path)
        require_pin(week / "bundle42/ops/op_lead.py", cal["operatorPin"])
        require_pin(week / "bundle42/pf_lead.py", cal["simulationPin"])
        entry = cal["sources"][source]
        agreement = {key: entry[key] for key in ("agreement", "shape", "sourcePins")}
        pins.update(
            G49=reader_pins,
            worry=lane.pin(week / "jobs/Q37s/done.json"),
            calibration=lane.pin(cal_path),
        )
    sizes = np.asarray([len(row["text"].split()) for row in records])
    if (sizes < 1).any():
        raise ValueError("Empty text in an original parent row")
    plain = np.column_stack((np.log(sizes), signed(first)))
    return target, readings, plain, people, original, agreement, cal_unit, source, pins


def finish(week, measurement, receipt_pin):
    """Apply the source calibration to saved aggregates without another numerical fit."""
    path = week / "cards" / measurement["calibrationUnit"] / "result.json"
    require_pin(path, receipt_pin)
    cal = lane.read(path)
    if (cal["operatorPin"], cal["simulationPin"]) != (
        measurement["pins"]["operator"],
        measurement["pins"]["simulation"],
    ):
        raise ValueError("The calibration's operator or simulation differs")
    entry = cal["sources"][measurement["source"]]
    observed = measurement["readerAgreement"]
    if observed["shape"] != entry["shape"] or observed["sourcePins"] != entry["sourcePins"]:
        raise ValueError("The source calibration's reader binding differs")
    left, right = observed["agreement"], entry["agreement"]
    if left.keys() != right.keys() or any(
        (left[key] is None) != (right[key] is None)
        or left[key] is not None and not np.allclose(left[key], right[key], rtol=0, atol=1e-12)
        for key in left
    ):
        raise ValueError("The source calibration's agreement differs")
    op = qualified(week, "lead")
    m, mc, _ = margins(entry)
    pairs = {}
    for key, pair in measurement["pairs"].items():
        measured = pair["forms"][pair["registered"]]
        rule = claim_word(op, measured, pair["forms"]["length"], entry)
        if pair["writers"] < 300:
            rule.update(
                forClaim="descriptive", reason="Fewer than 300 eligible writers."
            )
        pairs[key] = dict(
            pair,
            rule=rule,
            verdicts={
                kind: op.verdict(
                    measured, kind, {"leads": m, "leads_corrected": mc}.get(kind)
                )
                for kind in ("leads", "leads_corrected", "adds", "trails")
            },
        )
    return dict(
        measurement,
        pairs=pairs,
        calibration=entry,
        pins={**measurement["pins"], "calibration": receipt_pin},
    )


def fit(week, name, check):
    op = qualified(week, "lead")
    target, readings, plain, people, original, agreement, cal_unit, source, pins = (
        inputs(week, name, check)
    )
    pins.update(
        operator=lane.pin(Path(op.__file__)),
        simulation=lane.pin(week / "bundle42/pf_lead.py"),
    )
    reliability = agreement["agreement"]["textPearson"]
    pairs = {}
    for key, reading in readings.items():
        good = np.isfinite(target) & np.isfinite(reading)
        observed = op._spear(reading[good], target[good])
        replay = {
            "original": original[key],
            "reproduced": observed,
            "matches": bool(np.isclose(observed, original[key], rtol=0, atol=1e-10)),
        }
        forms = {}
        comparisons = [("length", plain[:, :1], [1.0])]
        if key != "B-pleasantness":
            comparisons.append(("signed", plain, [1.0, reliability]))
        for label, features, rel in comparisons:
            check()
            path = week / "cards" / name / f"{key}-{label}.json"
            binding = {"pins": pins, "pair": key, "form": label}
            if path.exists():
                saved = lane.read(path)
                if saved["binding"] != binding:
                    raise ValueError("The saved pair has different inputs")
                forms[label] = saved["result"]
            else:
                measured = op.run(
                    target[good],
                    reading[good],
                    features[good],
                    group=people[good],
                    rel_b=rel,
                    score_names=[key],
                )
                lane.write(path, {"binding": binding, "result": measured})
                forms[label] = measured
        pairs[key] = {
            "replay": replay,
            "texts": int(good.sum()),
            "writers": len(set(people[good])),
            "plainObserved": np.isfinite(plain[good]).sum(axis=0).tolist(),
            "registered": "length" if key == "B-pleasantness" else "signed",
            "forms": forms,
        }
    result = {
        "unit": name,
        "source": source,
        "pairs": pairs,
        "readerAgreement": agreement,
        "calibrationUnit": cal_unit,
        "pins": pins,
        "sourceRows": len(target),
        "limit": "The calibration uses a sixteen-column reading. Its margins stand in for these one-column readings. Retrospective reports establish an association with the writer's rating. Missing plain features receive the supplied operator's training-fold mean.",
    }
    path = week / "cards" / cal_unit / "result.json"
    return finish(week, result, lane.pin(path)) if path.exists() else result


def measure(week, name, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / name / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name]
    if not dest.exists() and guarded_child(cmd, check):
        raise RuntimeError("The registered pair comparison stopped before its result")
    result = lane.read(dest)
    if (
        result["unit"] != name
        or result["pins"]["parent"] != PARENTS[name]
        or result["pins"]["operator"] != lane.pin(week / "bundle42/ops/op_lead.py")
    ):
        raise ValueError("The saved pair result has different provenance")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    root, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(root)
    lane.write(
        root / "cards" / name / "operator-result.json",
        fit(root, name, lambda: check(root, Path(os.environ["W39_BLOCK_DIR"]))),
    )
