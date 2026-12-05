"""Round 41 release-field checks. Public outputs contain field names and counts only."""

import csv
import gzip
import json
import re
from collections import Counter

import word_table_lane as lane
from rapid_gpu import require_pin


def value_words(week, check):
    import numpy as np
    from w39_leg40_vectors import save_batch

    source = week.parent / "rapid-20261127"
    require_pin(
        source / "registration.json",
        "2aaa9e0fc722a48e40e854b61dddc9b9c2a03828233e2c0fc3175afdcffa7f6a",
    )
    manifest = source / "inputs/inputs.json"
    require_pin(manifest, lane.read(source / "registration.json")["inputManifest"])
    events = source / "inputs/envent.jsonl.gz"
    require_pin(events, lane.read(manifest)["files"][events.name])
    p = week / "bundle41/tools41/value_words.txt"
    words = [
        v.strip()
        for v in p.read_text(encoding="utf8").splitlines()
        if v.strip() and not v.startswith("#")
    ]
    if len(set(words)) != len(words) or "right thing" not in words:
        raise ValueError("Invalid value-word list")
    terms = [
        re.compile(
            r"\b" + r"\s+".join(re.escape(t) for t in word.split()) + r"\b",
            re.IGNORECASE,
        )
        for word in words
    ]
    occurrence, documents = np.zeros(len(words), int), np.zeros(len(words), int)
    flags = {}
    with gzip.open(events, "rt", encoding="utf8") as f:
        for i, line in enumerate(f):
            if i % 250 == 0:
                check()
            row = json.loads(line)
            if row["id"] in flags:
                raise ValueError("Repeated recalled event")
            hits = np.array([len(term.findall(row["text"])) for term in terms], int)
            occurrence += hits
            documents += hits > 0
            flags[row["id"]] = bool(hits.any())
    carry = week / "copies/carry"
    inputs = lane.read(carry / "manifest.json")["files"]
    for f in ("envent-ids.npy", "envent-mark.npz"):
        require_pin(carry / f, inputs[f])
    ids = np.load(carry / "envent-ids.npy", allow_pickle=False)
    with np.load(carry / "envent-mark.npz", allow_pickle=False) as data:
        writers = data["writer"]
    if (
        len(flags) != 6600
        or set(ids.tolist()) != flags.keys()
        or len(np.unique(writers)) != 2379
    ):
        raise ValueError("Event word counts disagree with the source roster")
    flag = np.asarray([flags[k] for k in ids], bool)
    dest = week / "cards/TP145-list/word-flags.npz"
    save_batch(dest, id=ids, flag=flag)
    return {
        "people": 2379,
        "texts": len(flags),
        "textsNamingAValue": int(flag.sum()),
        "writersNamingAValue": len(np.unique(writers[flag])),
        "registeredTerms": len(words),
        "sourcePin": lane.pin(events),
        "dictionaryPin": lane.pin(p),
        "privateFlagPin": lane.pin(dest),
        "table": [
            {"term": word, "texts": int(d), "occurrences": int(o)}
            for word, d, o in zip(words, documents, occurrence, strict=True)
        ],
        "limit": "A dictionary match establishes the presence of a term. Appraisal contrasts require the writer’s independent ratings.",
    }


def belonging(week, check):
    from w39_social import SURVEY
    from w39_source import ARCHIVE, COSO, SUPPORT

    folder = ARCHIVE / COSO
    survey = folder / "raw/cosowell_survey_v2_numericVar.csv"
    require_pin(survey, SURVEY)
    support = ARCHIVE / SUPPORT / "STAGED.json"
    fields = (
        "num_friends",
        "rely_friend",
        "loneliness",
        "companion",
        "leftout",
        "isolated",
        "rely_family",
        "rely_spouse",
        "num_household",
        "social_meet_freq",
    )
    people, eligible = set(), set()
    occasions = Counter()
    with survey.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not set(fields) <= set(reader.fieldnames):
            raise ValueError("Survey field list differs")
        for row in reader:
            subject = row["id"]
            people.add(subject)
            if not all(
                row[k].strip().lower() not in ("", "na", "nan") for k in fields[:3]
            ):
                continue
            count, help_rating, loneliness = (float(row[k]) for k in fields[:3])
            if count < 0 or help_rating not in (1, 2, 3, 4) or not 3 <= loneliness <= 9:
                raise ValueError("Released survey coding differs")
            eligible.add(subject)
            occasions[subject] += 1
    check()
    return {
        "surveyPin": SURVEY,
        "needSupportStagePin": lane.pin(support),
        "fields": list(fields),
        "people": len(people),
        "peopleWithThreeProxyFields": len(eligible),
        "completeOccasions": sum(occasions.values()),
        "nearbySimilarCount": False,
        "directOtherPersonWillingness": False,
        "productFitRun": False,
        "sourceCheck": "Friend count, frequency of being able to rely on friends, and self-reported loneliness are present. The pooled need-support writing sets carry personal autonomy, competence and relatedness ratings.",
        "limit": "Friend count does not identify similar people nearby. Perceived reliance is the respondent's report. The specified product is unmeasured.",
    }
