"""Measure the sensitivity of talk-page coverage to reader B's missing answers."""
import json
import zipfile
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES
from w39_leg40_gpu import hash_ids
from w39_week42_lead import answer_panel


def compare(groups, check):
    """Each row holds scheduled messages, usable answers and the signed score sum for one speaker."""
    reports, missing_rates = {}, []
    for label in ("other", "administrator"):
        counts = np.asarray(groups[label], dtype=float)
        if counts.ndim != 2 or counts.shape[1] != 3 or not np.isfinite(counts).all():
            raise ValueError("Missing or invalid speaker group")
        size, valid, total = counts.T
        if ((size < 1) | (valid < 0) | (valid > size) | (np.abs(total) > 4 * valid)).any():
            raise ValueError("Speaker coverage or signed scale is impossible")
        lost = size - valid
        fractions = lost / size
        missing_rates.append(fractions)
        available = valid > 0
        reports[label] = {
            "speakers": len(size),
            "messages": int(size.sum()),
            "usable": int(valid.sum()),
            "fullyUnscoredSpeakers": int((~available).sum()),
            "equalSpeakerMissing": float(fractions.mean()),
            "messageMissing": float(lost.sum() / size.sum()),
            "availableSpeakerMean": float(np.mean(total[available] / valid[available])) if available.any() else None,
            "fullMeanBounds": [float(np.mean((total + endpoint * lost) / size)) for endpoint in (-4, 4)],
        }
    other, admin = missing_rates
    rng = np.random.default_rng(42181)
    draws = []
    for i in range(2000):
        if i % 100 == 0:
            check()
        draws.append(rng.choice(admin, len(admin)).mean() - rng.choice(other, len(other)).mean())
    left, right = reports["other"], reports["administrator"]
    lo, hi = right["fullMeanBounds"]
    bounds = [lo - left["fullMeanBounds"][1], hi - left["fullMeanBounds"][0]]
    difference = None
    if all(row["availableSpeakerMean"] is not None for row in reports.values()):
        difference = right["availableSpeakerMean"] - left["availableSpeakerMean"]
    return {
        "groups": reports,
        "missingDifference": float(admin.mean() - other.mean()),
        "missingInterval": np.quantile(draws, [.025, .975]).tolist(),
        "availableMeanDifference": difference,
        "fullDifferenceBounds": bounds,
        "zeroInBounds": bounds[0] <= 0 <= bounds[1],
        "bootstrapDraws": len(draws),
    }


def measure(week, check):
    from day_archive_jobs import AREA, FILES, WIKI, opaque
    from w39_standing_inputs import Q33_RECEIPT
    from w39_talk_order import SALT_PIN
    from w39_week41_gpu import talk_reader_key

    spec = Path(__file__).with_name("w39_week42_talk_coverage_registration.json")
    require_pin(spec, "0203b4277f5d7a9f7f97f09d97b6a8f93c2852b53fa022c968aaaff6f50d5169")
    archive = AREA / WIKI
    require_pin(archive, FILES[WIKI])
    old = week.parent / "day-20261128"
    require_pin(old / "archive-b/jobs/Q33/receipt.json", Q33_RECEIPT)
    salt = old / "archive/Q33-private-salt"
    require_pin(salt, SALT_PIN)
    secret = salt.read_bytes()
    early, ep = answer_panel(week, "Q80", 58960)
    rest, rp = answer_panel(week, "Q81", 131408)
    ratings = early | rest
    roster = week / "week42/rosters/talk-full.json"
    if len(ratings) != 190368 or hash_ids(ratings) != lane.read(roster)["orderPin"]:
        raise ValueError("Combined answer panels differ from the registered talk roster")
    census = {}
    pos, neg = FEATURES.index("pleasantness"), FEATURES.index("unpleasantness")
    seen = set()
    with zipfile.ZipFile(archive) as z, z.open("wiki-corpus/utterances.jsonl") as stream:
        for i, row in enumerate(map(json.loads, stream)):
            if i % 2048 == 0:
                check()
            key = talk_reader_key(row["id"])
            if key not in ratings:
                continue
            person = opaque(secret, "speaker", row["user"])
            admin = row["meta"]["is-admin"]
            if key in seen or type(admin) is not bool:
                raise ValueError("Repeated message or invalid administrator indicator")
            seen.add(key)
            counts = census.setdefault(person, [admin, 0, 0, 0])
            if counts[0] != admin:
                raise ValueError("Administrator status varies within a registered speaker")
            counts[1] += 1
            values = ratings[key]
            if values[pos] is not None:
                counts[2] += 1
                counts[3] += values[pos] - values[neg]
    if len(census) != 2948 or min(x[1] for x in census.values()) < 20 or seen != ratings.keys():
        raise ValueError("Speaker coverage does not reproduce the original population")
    groups = {"administrator": [], "other": []}
    for person in sorted(census):
        admin, *row = census[person]
        groups["administrator" if admin else "other"].append(row)
    result = compare(groups, check)
    return {
        "unit": "TP160-talk-coverage", "parent": "Q81", "status": "exploratory",
        "pins": {"registration": lane.pin(spec), "roster": lane.pin(roster), "Q80manifests": ep,
                 "Q81manifests": rp, "Q81receipt": lane.pin(week / "jobs/Q81/done.json"), "archive": FILES[WIKI]},
        **result,
    }
