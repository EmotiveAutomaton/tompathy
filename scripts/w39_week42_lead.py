"""Bind the registered first- and second-reader panels for the Round 42 lead tests."""

import gzip
import json
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES
from w39_leg40_gpu import hash_ids
from w39_week42_cards import agreement_stats, calibrate_shape, old_panels, qualified


def answer_segment(manifest, meta):
    """Validate one complete interval, including missing rows, in its original order."""
    if meta["fields"] != list(FEATURES):
        raise ValueError("Unexpected appraisal schema")
    codes = manifest.parent / "codes.jsonl"
    require_pin(codes, meta["codesPin"])
    result = {}
    with codes.open(encoding="utf8") as stream:
        for row in map(json.loads, stream):
            key = row["id"]
            if set(row) != {"id", *FEATURES} or key in result:
                raise ValueError("Unexpected appraisal fields or repeated key")
            values = [row[f] for f in FEATURES]
            if not (
                all(v is None for v in values)
                or all(type(v) is int and 1 <= v <= 5 for v in values)
            ):
                raise ValueError("Invalid or partly missing appraisal")
            result[key] = values
    if len(result) != meta["stop"] - meta["start"] or hash_ids(result) != meta["orderPin"]:
        raise ValueError("Delivered order differs from the source interval")
    return result


def answer_panel(week, job, count):
    """Read contiguous T1 deliveries and prove that they reconstruct the entire source order."""
    root = week / "week42/inputs/appraisals" / job
    chunks = [(lane.read(path), path) for path in root.glob("*/manifest.json")]
    chunks.sort(key=lambda item: item[0]["start"])
    ratings, pins = {}, {}
    order, protocol = None, None
    for meta, path in chunks:
        if (
            meta["job"] != job
            or meta["fields"] != list(FEATURES)
            or meta["start"] != len(ratings)
            or meta["stop"] > count
            or (
                order is not None
                and (order, protocol) != (meta["sourceOrderPin"], meta["protocolPin"])
            )
        ):
            raise ValueError("Gapped, overlapping or mixed answer delivery for " + job)
        order, protocol = meta["sourceOrderPin"], meta["protocolPin"]
        segment = answer_segment(path, meta)
        if not ratings.keys().isdisjoint(segment):
            raise ValueError("Repeated key across appraisal intervals")
        ratings.update(segment)
        pins[path.parent.name] = lane.pin(path)
    if len(ratings) != count or hash_ids(ratings) != order:
        raise ValueError("Incomplete original appraisal roster: " + job)
    return ratings, pins


def sample_writers(week, source, check=lambda: None, *, talk_inputs=None):
    if source == "waves":
        from w39_rosters import staged
        from w39_source import WAVES
        from w39_week42_rosters import sample

        rows = [r for r in staged(week, WAVES) if r["kind"] in ("long", "short")]
        if len(rows) != 6693 or len({r["writer"] for r in rows}) != 1152:
            raise ValueError("The Worry Waves non-event roster differs from TP94a")
        selected = sample(rows, source)
        manifest = week / "week42/rosters/agree-waves.json"
        ids = [r["id"] for r in selected]
        info = lane.read(manifest)
        if len(ids) != info["rows"] or hash_ids(ids) != info["orderPin"]:
            raise ValueError("The reconstructed Worry Waves agreement sample differs from Q79")
        return ids, np.array([r["writer"] for r in selected]), lane.pin(manifest)
    if source == "talk":
        from w39_week42_rosters import digest, talk

        first, _ = talk(week, check) if talk_inputs is None else talk_inputs
        chosen = set(sorted({r["writer"] for r in first},
                            key=lambda k: (digest("R42:agree:talk:" + k), k))[:300])
        selected = [r for r in first if r["writer"] in chosen]
        ids = [r["id"] for r in selected]
        who = np.asarray([r["writer"] for r in selected])
        manifest = week / "week42/rosters/talk-sample.json"
        if (hash_ids(ids) != lane.read(manifest)["orderPin"] or len(ids) != 6000
                or not np.all(np.unique(who, return_counts=True)[1] == 20)):
            raise ValueError("Talk agreement sample differs from its frozen 300-by-20 roster")
        return ids, who, lane.pin(manifest)
    if source in ("negotiation", "forum"):
        from w39_week42_rosters import all_turns, forum, sample

        turns = all_turns(week) if source == "negotiation" else forum(week, check)
        selected = sample(turns, source)
        ids = [r["id"] for r in selected]
        roster, _ = answer_panel(week, "Q79", 8536)
        known = {row["id"] for row in turns}
        if [key for key in roster if key in known] != ids:
            raise ValueError("The reconstructed role sample differs from Q79")
        return ids, np.array([r["writer"] for r in selected]), hash_ids(ids)
    if source == "coso":
        root = week / "week42/inputs/rosters/people-agree-coso"
        manifest = root / "manifest.json"
        info = lane.read(manifest)
        require_pin(root / "roster.jsonl", info["sha256"])
        with (root / "roster.jsonl").open(encoding="utf8") as stream:
            rows = list(map(json.loads, stream))
        if info["scope"] != "T3" or any(set(row) != {"id", "writer"} for row in rows):
            raise ValueError("Unregistered CoSoWELL roster schema")
    elif source == "stories":
        from w39_rosters import Q30_PIN

        root = week / "week42/rosters"
        manifest = root / "agree-stories.json"
        info = lane.read(manifest)
        path = root / "agree-stories.jsonl.gz"
        require_pin(path, info["sha256"])
        archive = week.parent / "day-20261128/archive-b/jobs/Q30"
        require_pin(archive / "receipt.json", Q30_PIN)
        require_pin(
            archive / "stories.json",
            lane.read(archive / "receipt.json")["artifacts"]["stories.json"],
        )
        writers = {
            row["id"]: row["writer"] for row in lane.read(archive / "stories.json")
        }
        with gzip.open(path, "rt", encoding="utf8") as stream:
            rows = [
                {"id": row["id"], "writer": writers[row["id"]]}
                for row in map(json.loads, stream)
            ]
    else:
        raise ValueError("Unknown source agreement roster")
    ids = [row["id"] for row in rows]
    who = np.asarray([row["writer"] for row in rows])
    if (
        len(ids) != len(set(ids))
        or len(ids) != info["rows"]
        or hash_ids(ids) != info["orderPin"]
        or len(set(who)) != 300
    ):
        raise ValueError("The registered Q79 agreement sample differs")
    return ids, who, lane.pin(manifest)


def new_calibration(week, name, check):
    qualified(week, "lead")
    source = "waves" if name == "TP163-cal-waves" else name.removeprefix("TP160-cal-")
    job, count, shape, parent = {
        "stories": (
            "G49",
            2779,
            2589,
            "63d123096920a0327a013ded1acc3c1a449db7477ced7464a0c156f432b5dd4f",
        ),
        # The three endpoints have 1,259, 1,260 and 1,261 writers. Use their median.
        "coso": (
            "G50",
            8832,
            1260,
            "07fb38169fd501868162ebf72a2f433e9333bb57eee0cfcca784772fe9f47bfd",
        ),
        "negotiation": (
            "G51",
            11919,
            2060,
            "28fa30221714e31880b9601b5d60136eed95012295b86952b63b46badbed281c",
        ),
        "forum": (
            "G52",
            26282,
            1854,
            "e18367354a95eef0e592ac262bff92fea6c9889f776b9e6d19c8e5c063630eee",
        ),
        "talk": ("G53", 6000, 2948,
                 "a17db39aed325a717d91394f1b2d44c6e76322615bb8664ba809275bc0937b74"),
        "waves": ("G54", 6693, 1152,
                  "099c8029e6721fb25f572b6e6524499fdd4c6b2a208d7af0b9d00dbcdbcc3ac6"),
    }[source]
    parent_unit = "TP156-TP117-coso" if source == "coso" else "TP156-TP141-" + source
    if source == "waves":
        parent_unit = "TP94a"
    require_pin(week / "cards" / parent_unit / "result.json", parent)
    ids, who, roster_pin = sample_writers(week, source, check)
    arrays, pins = [], {"sample": roster_pin, "parent": parent}
    first = ("Q80", 58960) if source == "talk" else ("Q79", 8536)
    for reader_job, total in (first, (job, count)):
        check()
        panel, pins[reader_job] = answer_panel(week, reader_job, total)
        if reader_job == "G53" and list(panel) != ids:
            raise ValueError("G53 answer order differs from the registered agreement sample")
        arrays.append(np.asarray([panel[key] for key in ids], dtype=float))
    stats = agreement_stats(who, *arrays)
    stats["sampleTexts"] = len(ids)
    stats["sampleWriters"] = len(set(who))
    dest = week / "cards" / name
    result = calibrate_shape(week, dest, source, shape, stats, pins, check)
    return {
        "sources": {source: result},
        "worldsPerCell": 20,
        "simulationPin": lane.pin(week / "bundle42/pf_lead.py"),
        "operatorPin": lane.pin(week / "bundle42/ops/op_lead.py"),
    }


def agreement_table(week, check):
    """Five new samples and three historical panels; every pair stays on its source."""
    rows, pins = {}, {}
    for key in ("stories", "coso", "negotiation", "forum", "talk", "events", "waves-events", "support"):
        check()
        if key in ("events", "waves-events", "support"):
            people, ids, b, w, source_pins = old_panels(week, key)
            job_b, job_w = {"events": ("prior B", "prior W")}.get(key, ("Q41", "G22"))
        else:
            ids, people, roster = sample_writers(week, key, check)
            job_b, n_b = ("Q80", 58960) if key == "talk" else ("Q79", 8536)
            job_w, n_w = {"stories": ("G49", 2779), "coso": ("G50", 8832),
                          "negotiation": ("G51", 11919), "forum": ("G52", 26282),
                          "talk": ("G53", 6000)}[key]
            b_panel, b_pins = answer_panel(week, job_b, n_b)
            w_panel, w_pins = answer_panel(week, job_w, n_w)
            if key == "talk" and list(w_panel) != ids:
                raise ValueError("Talk agreement answer order differs from the paired sample")
            b, w = (np.array([panel[i] for i in ids], dtype=float) for panel in (b_panel, w_panel))
            source_pins = {"sample": roster, job_b: b_pins, job_w: w_pins}
        rows[key] = {"agreement": agreement_stats(people, b, w), "sampleWriters": len(set(people)),
                     "sampleTexts": len(ids), "readers": [job_b, job_w]}
        pins[key] = source_pins
    return {"sources": rows, "pins": pins, "readerOrder": ["B", "W"],
            "measure": "Signed pleasantness; both readers observed on the same texts. Means and standard deviations across equally weighted writers."}


def margins(entry):
    if entry["state"] == "correction unavailable":
        return None, None, {}
    cells = entry["cells"]

    def one(name):
        values = {r[name] for r in cells}
        if len(values) != 1:
            raise ValueError("Calibration cells disagree about the margin")
        value = values.pop()
        return float(value) if value not in ("", "nan", "NA", "None") else None

    false_kept = {
        r["cell"]: round(float(r["kept"]) * int(r["N_REP"]))
        for r in cells
        if r["cell"] in ("NOTHING", "SAME", "CLEANER", "LENGTH")
    }
    if len(false_kept) != 4:
        raise ValueError("Missing null calibration cells")
    return one("m_leads"), one("m_corr"), false_kept


def claim_word(op, measured, replay, calibration):
    m, mc, false_kept = margins(calibration)
    raw = op.word(measured, m, mc)
    word, reason = raw["word"], raw["reason"]
    trails = op.verdict(measured, "trails")["verdict"] == "met"
    length_verdict = op.verdict(replay, "leads", m)
    if calibration["state"] == "correction unavailable":
        word = "gone" if trails else "undecided"
        reason = "Reader agreement did not qualify a correction. " + (
            "Plain features predicted better."
            if trails
            else "Only an uncorrected lead is available."
        )
    elif word == "kept" and max(false_kept.values()) >= 3:
        word, reason = (
            "undecided",
            "The null calibration reached three or more false kept calls in a cell.",
        )
    elif (
        word == "gone"
        and not trails
        and (m is None or length_verdict["verdict"] != "met")
    ):
        word, reason = (
            "undecided",
            "Gone by the interval, uncounted because the length replay missed its registered margin.",
        )
    return {
        "operator": raw,
        "forClaim": word,
        "reason": reason,
        "trails": trails,
        "lengthReplayVerdict": length_verdict,
        "handoffLeads": op.verdict(measured, "leads"),
        "mLeads": m,
        "mCorrected": mc,
        "nullKeptCounts": false_kept,
    }


def finish_with_calibration(op, measurement, entry, calibration_pin):
    """Apply the registered decision to saved aggregate estimates without refitting."""
    source = measurement["unit"].removeprefix("TP160-")
    observed = measurement.get("readerAgreement")
    if observed is not None:
        if observed["sourcePins"] != entry["sourcePins"] or observed["shape"] != entry["shape"]:
            raise ValueError("Historical calibration comes from different reader panels")
        left, right = observed["agreement"], entry["agreement"]
        if left.keys() != right.keys() or any(
            (left[key] is None) != (right[key] is None)
            or left[key] is not None and not np.allclose(left[key], right[key], rtol=0, atol=1e-12)
            for key in left
        ):
            raise ValueError("Historical calibration reader agreement differs")
    m, mc, _ = margins(entry)
    panels = {}
    for key, saved in measurement["panels"].items():
        outputs = saved["results"]
        measured = outputs["registered"]
        decision = claim_word(op, measured, outputs["length"], entry)
        decision["countsTowardFive"] = source in (
            "coso", "stories", "negotiation", "forum", "talk"
        ) and key == measurement["primary"]
        decision["nonlinearVerdicts"] = {
            kind: op.verdict(outputs["nonlinear"], kind)
            for kind in ("leads", "adds", "trails")
        }
        if min(measurement["counts"]) < 300:
            decision.update(forClaim="descriptive", reason="Fewer than 300 writers supply at least one outside score.")
        panels[key] = dict(saved, rule=decision, verdicts={
            kind: op.verdict(measured, kind, {"leads": m, "leads_corrected": mc}.get(kind))
            for kind in ("leads", "leads_corrected", "adds", "trails")
        })
    return {
        **measurement, "panels": panels, "calibration": entry,
        "pins": {**measurement["pins"], "calibration": calibration_pin},
    }


def finish_historical(week, measurement, receipt_pin):
    """Finish a Spark measurement beside the original workstation calibration."""
    key = {"TP160-waves": "waves-events", "TP160-support": "support"}[measurement["unit"]]
    if measurement["calibrationUnit"] != "TP163-cal" or "readerAgreement" not in measurement:
        raise ValueError("Missing historical reader binding")
    path = week / "cards/TP163-cal/result.json"
    require_pin(path, receipt_pin)
    cal = lane.read(path)
    op = qualified(week, "lead")
    if not (
        measurement["pins"]["operator"] == cal["operatorPin"] == lane.pin(Path(op.__file__))
        and measurement["pins"]["simulation"] == cal["simulationPin"] == lane.pin(week / "bundle42/pf_lead.py")
    ):
        raise ValueError("Historical operator or simulation binding differs")
    return finish_with_calibration(op, measurement, cal["sources"][key], receipt_pin)


def fit_source(week, name, check):
    from w39_week42_forecasts import source_data

    if name == "TP160-talk-missing":
        from w39_week42_talk_sensitivity import fit

        return fit(week, check)
    if name.startswith("TP171-"):
        from w39_week42_second import fit

        return fit(week, name, check)

    source = name.removeprefix("TP160-")
    op = qualified(week, "lead")
    family = source.removesuffix("-early")
    current = family in ("coso", "stories", "negotiation", "forum", "talk")
    cal_unit = "TP160-cal-" + family if current else "TP163-cal"
    cal_path = week / "cards" / cal_unit / "result.json"
    historical_key = "waves-events" if source == "waves" else family
    op_pin = lane.pin(week / "bundle42/ops/op_lead.py")
    simulation_pin = lane.pin(week / "bundle42/pf_lead.py")
    split = source in ("waves", "support") and not cal_path.is_file()
    if split:
        who, ids, first, second, source_pins = old_panels(week, historical_key)
        shape = {"waves": 511, "support": 1104}[source]
        if len(set(who)) != shape or len(set(ids)) != len(ids):
            raise ValueError("Historical calibration roster differs")
        stats = agreement_stats(who, first, second)
        agreement = {"agreement": stats, "shape": shape, "sourcePins": source_pins}
    else:
        cal = lane.read(cal_path)
        if (cal["operatorPin"], cal["simulationPin"]) != (op_pin, simulation_pin):
            raise ValueError("Calibration and registered operator differ")
        entry = cal["sources"][historical_key]
        stats = entry["agreement"]
    r = stats["writerPearson"]
    rel = [1.0, r] if stats["writers"] >= 100 and r is not None and r > 0 else None
    y, folds, plain, names, panels, main, pins = source_data(week, source, check)
    pins["operator"] = op_pin
    if split:
        pins.update(readers=source_pins, simulation=simulation_pin)
    else:
        pins["calibration"] = lane.pin(cal_path)
    # Reproduce all original forecasts before restricting the historical Worry
    # Waves comparison to writers whose event pleasantness was actually observed.
    eligible = np.isfinite(plain[:, 1]) if source == "waves" else np.ones(len(y), dtype=bool)
    if source == "waves" and int(eligible.sum()) != stats["writers"]:
        raise ValueError("Worry Waves event-rating roster differs from its calibration")
    dest = week / "cards" / name
    cells = {}
    for key, (forecast, earlier) in panels.items():
        for i, score in enumerate(names):
            mask = np.isfinite(y[:, i])
            expected = earlier[score]["original"]
            actual = op._spear(forecast[mask, i], y[mask, i])
            if not np.isfinite(forecast[mask, i]).all() or not np.isclose(
                actual, expected, rtol=0, atol=1e-10
            ):
                raise ValueError(
                    f"Original skill mismatch for {key}/{score}: reproduced {actual}, expected {expected}"
                )
        common = {"folds": np.asarray(folds)[eligible], "score_names": names, "reading_pred": forecast[eligible]}
        outputs = {}
        for label, features, reliability in (
            ("length", plain[:, :1], [1.0]),
            ("registered", plain, rel),
            (
                "nonlinear",
                np.column_stack((plain, plain**2, plain[:, 0] * plain[:, 1])),
                None,
            ),
        ):
            check()
            checkpoint = dest / f"{key}-{label}.json"
            binding = {"pins": pins, "panel": key, "form": label, "source": source}
            if checkpoint.exists():
                saved = lane.read(checkpoint)
                if saved["binding"] != binding:
                    raise ValueError("Saved operator output belongs to another input")
                result = saved["result"]
            else:
                result = op.run(y[eligible], None, features[eligible], rel_b=reliability, **common)
                lane.write(checkpoint, {"binding": binding, "result": result})
            outputs[label] = result
        cells[key] = {"results": outputs, "previous": earlier}
    measurement = {
        "unit": name,
        "primary": main,
        "panels": cells,
        "counts": np.isfinite(y[eligible]).sum(axis=0).tolist(),
        "writers": int(eligible.sum()),
        "scoreNames": names,
        "plainObserved": np.isfinite(plain[eligible]).sum(axis=0).tolist(),
        "calibrationUnit": cal_unit,
        "pins": pins,
        "limit": "Both readers can share measurement error. A predictive lead does not identify what in the text produced it.",
    }
    if source == "waves":
        measurement["originalForecastWriters"] = len(y)
    if source == "talk-early":
        measurement["provisionalFor"] = "TP160-talk"
    if split:
        return dict(measurement, readerAgreement=agreement)
    return finish_with_calibration(op, measurement, entry, lane.pin(cal_path))


def measure(week, name, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / name / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name]
    if not dest.exists() and guarded_child(cmd, check):
        raise RuntimeError("Lead comparison stopped before saving the result")
    result = lane.read(dest)
    if result["unit"] != name or result["pins"]["operator"] != lane.pin(
        week / "bundle42/ops/op_lead.py"
    ):
        raise ValueError("Saved lead result has different provenance")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    root, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(root)
    result = fit_source(
        root, unit, lambda: check(root, Path(os.environ["W39_BLOCK_DIR"]))
    )
    lane.write(root / "cards" / unit / "operator-result.json", result)
