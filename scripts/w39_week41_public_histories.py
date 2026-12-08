"""TP152. Bind dated talk and forum messages to their original nineteen tag forecasts."""

import hashlib
import json
import math
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_archive_jobs import AREA, FILES, WIKI, opaque
from rapid_gpu import require_pin
from w39_leg40_awards import ident
from w39_leg40_sources import STAGE
from w39_standing_inputs import Q33_RECEIPT
from w39_talk_order import SALT_PIN
from w39_week41_setpoint import forecast_halves, history_tables

Q64 = "9b2dbd27170faf13a08b39b253756dd23bf402c2c35e8b94b0cad948b7c41e05"


def join_talk_marks(answers, roster, tie_keys, order_pin):
    """Consume each source message once and retain the original chronological tie key."""
    from day_need import validate
    from w39_leg40_gpu import hash_ids
    from w39_week41_atlas import NEEDS

    order, kept = [], []
    missing = none = 0
    for row in answers:
        key, value = row["id"], row["values"]
        order.append(key)
        if key not in roster:
            raise ValueError("Repeated or unknown Q77 message")
        person_time = roster.pop(key)
        if value is not None and validate(value) is None:
            raise ValueError("Invalid Q77 mark on the original message")
        if person_time is None:
            continue
        if value is None:
            missing += 1
        elif value["need"] == "none":
            none += 1
        else:
            kept.append((*person_time, tie_keys[key], NEEDS.index(value["need"])))
    if roster or hash_ids(order) != order_pin:
        raise ValueError("Q77 answers differ from their complete ordered panel")
    return sorted(kept), missing, none


def marked_talk_history(week, unit, check):
    """Apply the TP152 chronology to the terminal Q77 reader panel."""
    import op_setpoint as op
    from w39_leg40_reader_roster import ordered_rows
    from w39_week41_atlas import NEEDS
    from w39_week41_gpu import talk_reader_key

    job = week / "jobs/Q77"
    done = lane.read(job / "done.json")
    binding = job / "input-binding.json"
    require_pin(binding, done["sourceBinding"])
    intake = lane.read(binding)
    parent = week / "cards/TP152-talk/result.json"
    previous = lane.read(parent)
    proof = lane.read(week / "week41/selftests/setpoint.json")
    require_pin(Path(op.__file__), proof["sha256"])
    if not proof["passed"] or previous["sourcePins"] != {
        "operator": proof["sha256"],
        "source": FILES[WIKI],
        "job": Q33_RECEIPT,
    }:
        raise ValueError("Original talk-page comparison or operator differs")
    salt = week.parent / "day-20261128/archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    secret = salt.read_bytes()
    require_pin(AREA / WIKI, FILES[WIKI])
    tie_keys = {}

    def reader_id(raw):
        key = talk_reader_key(raw)
        tie_keys[key] = opaque(secret, "message", raw)
        return key

    with (
        zipfile.ZipFile(AREA / WIKI) as archive,
        archive.open("wiki-corpus/utterances.jsonl") as stream,
    ):
        roster, excluded = metadata(stream, "talk", reader_id, check)
    arm = done["arms"]["B-need"]
    if (
        (len(roster), done["rows"], arm["rows"], intake["rows"]) != (391294,) * 4
        or previous["excluded"] != excluded
        or previous["sourceRows"] != len(roster) - sum(excluded.values())
        or intake["orderPin"]
        != "5ac65f9d2f08838de508a2ca4526cafe7b1f34c16b3a097a683ca7f845414dd5"
    ):
        raise ValueError("Q77 and TP152 source coverage differ")
    answers = ordered_rows(job / "B-need", arm, check, False)
    kept, missing, none = join_talk_marks(answers, roster, tie_keys, intake["orderPin"])
    if len(kept) + missing + none != previous["sourceRows"]:
        raise ValueError("Q77 dated-message accounting differs from TP152")
    pins = {
        "operator": proof["sha256"],
        "Q77": lane.pin(job / "done.json"),
        "source": FILES[WIKI],
        "parent": lane.pin(parent),
        "order": intake["orderPin"],
    }
    result = {
        "sourcePins": pins,
        "originalMessages": done["rows"],
        "validAnswers": arm["valid"],
        "excluded": excluded,
        "datedMissingAnswer": missing,
        "datedNone": none,
        "markedMessages": len(kept),
        "limit": "The forecast describes reader B’s named marks on dated, substantive talk-page messages. Speakers need 150 usable marked messages. The earlier tag panel used all eligible dated messages.",
    }
    if not kept:
        return {
            **result,
            "void": True,
            "eligibleWriters": 0,
            "reason": "No named marks on eligible dated messages.",
        }
    people, times, _, codes = zip(*kept, strict=True)
    who = np.unique(people, return_inverse=True)[1]
    days = np.floor(np.asarray(times) / 86400).astype(np.int64)
    months = days.astype("datetime64[D]").astype("datetime64[M]").astype(np.int64)
    x = np.eye(len(NEEDS))[np.asarray(codes)]
    fitted = history_tables(week, unit, check, x, who, days, months, pins)
    if fitted["eligibleWriters"] < 300:
        fitted["descriptiveOnly"] = True
        fitted["descriptiveForecastChecks"] = fitted.pop("rules")
    return {**fitted, **result}


def metadata(records, source, key_for, check):
    roster = {}
    excluded = Counter()
    for i, row in enumerate(map(json.loads, records)):
        if i % 2048 == 0:
            check()
        key = key_for(row["id"])
        if key in roster:
            raise ValueError("Repeated message in registered source")
        person = row["user"]
        if source == "forum":
            person = ident(person)
        raw = row.get("timestamp")
        seconds = float(raw) if raw not in (None, "") else 0.0
        if not math.isfinite(seconds):
            raise ValueError("Nonfinite source timestamp")
        # Both releases store Unix seconds. Nonpositive sentinels carry no date.
        if not isinstance(row["text"], str) or row["text"].strip().casefold() in (
            "",
            "[deleted]",
            "[removed]",
        ):
            reason = "missingText"
        elif not person or (
            source == "forum" and person in ("deltabot", "automoderator")
        ):
            reason = "missingPersonOrKnownBot"
        elif seconds <= 0:
            reason = "missingDate"
        else:
            reason = None
        roster[key] = None if reason else (person, seconds)
        if reason:
            excluded[reason] += 1
    return roster, dict(excluded)


def measure(week, unit, check):
    import op_setpoint as op

    slug = unit.rsplit("-", 1)[1]
    test = lane.read(week / "week41/selftests/setpoint.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Setpoint operator failed its registered checks")
    rotate = unit.startswith("TP159-")
    tag_batches = None
    tag_vectors = []
    if rotate:
        import week_spark as fit
        from scipy.special import expit
        from w39_frozen import REG
        from w39_week41_setpoint_rotation import rotation_bands

        head = fit.MODELS / "tags.npz"
        registration = fit.ROOT / "registration.json"
        require_pin(registration, REG)
        head_pin = lane.read(registration)["models"]["tags.npz"]
        require_pin(head, head_pin)
        with np.load(head, allow_pickle=False) as saved_head:
            weights, bias = saved_head["weights"], saved_head["bias"]
    if slug == "talk":
        job = week.parent / "day-20261128/archive-b/jobs/Q33"
        require_pin(job / "receipt.json", Q33_RECEIPT)
        salt = week.parent / "day-20261128/archive/Q33-private-salt"
        require_pin(salt, SALT_PIN)
        secret = salt.read_bytes()
        source_pin = FILES[WIKI]
        require_pin(AREA / WIKI, source_pin)

        def key_for(k):
            return opaque(secret, "message", k)

        with (
            zipfile.ZipFile(AREA / WIKI) as z,
            z.open("wiki-corpus/utterances.jsonl") as f,
        ):
            roster, excluded = metadata(f, slug, key_for, check)
        files = {
            k: v
            for k, v in lane.read(job / "receipt.json")["artifacts"].items()
            if k.startswith("frozen/from-") and k.endswith(".npz")
        }
        expected_total = expected_scored = 391294
        job_pin = Q33_RECEIPT
        if rotate:
            tag_job = week / "jobs/Q61"
            tag_receipt = lane.read(tag_job / "done.json")
            if (
                tag_receipt["sourceReceiptPin"] != job_pin
                or not tag_receipt["originalTagsReproduced"]
            ):
                raise ValueError("Talk tag-encoder receipt differs from the source")
            tag_batches = tag_receipt["batches"]
    elif slug == "forum":
        job = week / "jobs/Q64"
        require_pin(job / "done.json", Q64)
        done = lane.read(job / "done.json")
        folder = STAGE / "winning-args-corpus"
        marker = folder / "STAGED.json"
        require_pin(
            marker, lane.read(week / "cards/TP127-intake/result.json")["markerPin"]
        )
        file = folder / "utterances.jsonl"
        source_pin = next(
            r["sha256"] for r in lane.read(marker)["files"] if r["path"] == file.name
        )
        require_pin(file, source_pin)

        def key_for(k):
            return hashlib.sha256(("Q64:41:" + str(k)).encode()).hexdigest()

        with file.open(encoding="utf8") as f:
            roster, excluded = metadata(f, slug, key_for, check)
        files = done["batches"]
        job = job / done["batchDirectory"]
        expected_total, expected_scored = done["rows"], done["valid"]
        job_pin = Q64
    else:
        raise ValueError("Unknown public history source")

    if len(roster) != expected_total:
        raise ValueError("Source census differs from registered job")
    scores, persons, times, keys = [], [], [], []
    seen = set()
    for name, target in sorted(files.items()):
        check()
        path = job / name
        require_pin(path, target)
        with np.load(path, allow_pickle=False) as z:
            ids, tags = z["id"].tolist(), z["tags"]
            if rotate and slug == "forum":
                x = z["needX"]
        if rotate and tag_batches is not None:
            paired = tag_job / "batches" / path.name
            require_pin(paired, tag_batches[path.name])
            with np.load(paired, allow_pickle=False) as z:
                if z["id"].tolist() != ids:
                    raise ValueError("Talk vector messages are out of order")
                x = z["needX"]
        if rotate and (
            x.shape != (len(ids), weights.shape[1])
            or not np.allclose(expit(x @ weights.T + bias), tags, rtol=0, atol=1e-5)
        ):
            raise ValueError("Tag vectors fail to reproduce the original scores")
        if (
            len(ids) != len(set(ids))
            or seen.intersection(ids)
            or tags.shape != (len(ids), 19)
        ):
            raise ValueError("Duplicated or malformed original predictions")
        if not np.all(np.isfinite(tags) & (tags >= 0) & (tags <= 1)):
            raise ValueError("Invalid original tag probabilities")
        seen.update(ids)
        keep = []
        for i, key in enumerate(ids):
            person_time = roster[key]
            if person_time is not None:
                person, ts = person_time
                persons.append(person)
                times.append(ts)
                keys.append(key)
                keep.append(i)
        if keep:
            if rotate:
                tag_vectors.append(x[keep])
            else:
                scores.append(tags[keep])
    if len(seen) != expected_scored or len(keys) + sum(excluded.values()) != len(
        roster
    ):
        raise ValueError("An eligible dated message is missing its original tag scores")
    speaker_keys, who = np.unique(persons, return_inverse=True)
    time = np.asarray(times)
    order = np.lexsort((keys, time, who))
    days = np.floor(time[order] / 86400).astype(np.int64)
    month = days.astype("datetime64[D]").astype("datetime64[M]").astype(np.int64)
    pins = {"operator": test["sha256"], "source": source_pin, "job": job_pin}
    if unit == "TP153-TP152-talk":
        parent = week / "cards/TP152-talk/result.json"
        rotation = week / "cards/TP159-TP152-talk/result.json"
        ref = lane.read(parent)
        if (
            ref["sourcePins"] != pins
            or ref["sourceRows"] != len(order)
            or ref["excluded"] != excluded
            or ref["eligibleWriters"] < 300
            or lane.read(rotation)["parentPin"] != lane.pin(parent)
            or any(
                ref["rules"][k]["verdict"] != "met"
                for k in ("own_beats_stranger", "own_beats_community")
            )
        ):
            raise ValueError(
                "Parent talk-page forecast is ineligible for the halves check"
            )
        bits = np.array(
            [
                hashlib.sha256(str(key).encode("utf8")).digest()[-1] & 1
                for key in speaker_keys
            ]
        )
        return {
            "parentPin": lane.pin(parent),
            "rotationPin": lane.pin(rotation),
            "sourcePins": pins,
            "halves": forecast_halves(
                np.concatenate(scores)[order], who[order], days, bits, ref, check
            ),
            "split": "Low bit of SHA-256 of the original talk-page speaker key in UTF-8. Both comparison pools are recomputed within each half.",
            "limit": "Halves test the direction of the two original forecasts. Both full-sample gains fell inside the rotated-head bands.",
        }
    if rotate:
        parent = week / "cards" / unit.removeprefix("TP159-") / "result.json"
        observed = lane.read(parent)
        if (
            observed["sourcePins"] != pins
            or observed["sourceRows"] != len(order)
            or observed["excluded"] != excluded
        ):
            raise ValueError("Dated message panel differs from the original fit")
        x = np.concatenate(tag_vectors)[order]
        tag_vectors.clear()

        def rotated_scores(rotated):
            return expit(x @ rotated.T + bias)

        return {
            **rotation_bands(
                week / "cards" / unit,
                parent,
                observed,
                who[order],
                days,
                month,
                rotated_scores,
                weights,
                unit.removeprefix("TP159-"),
                check,
            ),
            "sourcePins": pins,
            "tagHeadPin": head_pin,
            "limit": "The reference preserves the fitted geometry of the nineteen tag heads. Writer counts and shuffle gates from the original history comparison still apply.",
        }
    result = history_tables(
        week, unit, check, np.concatenate(scores)[order], who[order], days, month, pins
    )
    return {
        **result,
        "unit": unit,
        "originalMessages": len(roster),
        "originalScores": len(seen),
        "excluded": excluded,
        "order": "Positive Unix timestamps in seconds, then opaque message key at a tie. UTC days and calendar months. Only named speakers with at least 150 usable dated messages enter the forecast.",
        "limit": "The outcome is the original nineteen tag scores on substantive messages. Known forum service accounts and unidentifiable speakers are excluded. Monthly drift is descriptive. A head-specific interpretation awaits the rotation control.",
    }
