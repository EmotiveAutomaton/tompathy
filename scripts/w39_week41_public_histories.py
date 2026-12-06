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
from w39_week41_setpoint import history_tables

Q64 = "9b2dbd27170faf13a08b39b253756dd23bf402c2c35e8b94b0cad948b7c41e05"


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
            scores.append(tags[keep])
    if len(seen) != expected_scored or len(keys) + sum(excluded.values()) != len(
        roster
    ):
        raise ValueError("An eligible dated message is missing its original tag scores")
    _, who = np.unique(persons, return_inverse=True)
    time = np.asarray(times)
    order = np.lexsort((keys, time, who))
    days = np.floor(time[order] / 86400).astype(np.int64)
    month = days.astype("datetime64[D]").astype("datetime64[M]").astype(np.int64)
    pins = {"operator": test["sha256"], "source": source_pin, "job": job_pin}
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
