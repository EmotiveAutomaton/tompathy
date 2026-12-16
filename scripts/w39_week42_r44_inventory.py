"""Question labels and non-demographic source inventories for the Friday packet."""
import json
import re
from collections import Counter
from zipfile import ZipFile

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_topup_labels import COVERAGE_PIN, ROOT, question_id


def kappa(left, right):
    if not left or len(left) != len(right):
        raise ValueError("Unpaired reader labels")
    n = len(left)
    observed = sum(x == y for x, y in zip(left, right))
    expected = sum(Counter(left)[x] for x in right)
    return {"paired": n, "equal": observed, "left": dict(Counter(left)),
            "right": dict(Counter(right)),
            "kappa": (observed*n - expected)/(n*n - expected) if expected != n*n else None}


def agree(week, check):
    root = week / ROOT
    bpath = root / "B-codes-only.json"
    require_pin(bpath, "fce7bfe6a7e8beaa2d36ef17a8a033c3a2586cfc876e7b7722af5e2c7627016c")
    require_pin(root / "coverage.json", COVERAGE_PIN)
    src = lane.read(root / "coverage.json")["outcomes"]
    done = week / "jobs/G61/done.json"
    path = done.parent / "W-r43_outcome/rows.jsonl"
    require_pin(path, lane.read(done)["arms"]["r43_outcome"]["rowsPin"])
    w = [json.loads(x) for x in path.read_bytes().splitlines()]
    b = lane.read(bpath)
    if len(b) != 60 or [p[0] for p in b] != [z["id"] for z in w] or set(dict(b)) != {x["id"] for x in src}:
        raise ValueError("TP177 order differs")
    meta = {x["id"]: (x["source"], x["outcome"]) for x in src}
    result = {}
    for i, field in enumerate(("kind", "time")):
        check()
        left, right, conflicts = [], [], []
        for (key, code), item in zip(b, w, strict=True):
            if not code or not item["values"]:
                continue
            a, z = code.split()[i], item["values"][field]
            left.append(a)
            right.append(z)
            if a != z:
                conflicts.append(list(meta[key]))
        result[field] = {**kappa(left, right), "splitOutcomes": conflicts}
    return {"questions": len(w), "B": lane.pin(bpath), "W": lane.pin(path),
            "coveragePin": COVERAGE_PIN, "fields": result}


def diary(check):
    import csv
    import math
    from w39_source import DIARY, MARKERS, verify_stage

    root = verify_stage(DIARY, check) / "raw"
    by_person, records, counts = Counter(), {}, Counter()
    files = sorted(root.glob("*.csv"))
    if len(files) != 8:
        raise ValueError("Diary release changed")
    scales = ["emotions.daily_10", "str.satis_1", "str.satis_2", "str.satis_3"]
    for f in files:
        check()
        fields = ["ID"] + (scales if f.name.startswith("followup") else [])
        people = []
        with f.open(encoding="utf-8-sig", errors="replace", newline="") as stream:
            reader = csv.reader(stream)
            header = next(reader)
            selected = [header.index(k) for k in fields]
            for row in reader:
                if not row or not row[selected[0]].strip():
                    continue
                people.append(row[selected[0]].strip())
                for key, index in zip(fields[1:], selected[1:], strict=True):
                    try:
                        counts[key] += int(math.isfinite(float(row[index])))
                    except ValueError:
                        continue
        by_person.update(set(people))
        records[f.name] = {"rows": len(people), "distinct": len(set(people))}
    return dict(marker=MARKERS[DIARY], files=records, people=len(by_person),
                maxFiles=max(by_person.values()), ratingsObserved=dict(counts),
                distribution=dict(Counter(by_person.values())), narrativeFields=0, eligible=0,
                limit="The released diary files have seven follow-ups, no narrative field and no twenty-occasion roster. Numeric presence is not a scale interpretation. Reconcile the respondent key and occasion coding before linking releases.")


def blogs(week, check):
    # Never parse the archive names. Skip text and XML comments before identifying elements.
    path = week.parent / "readers/data/blogs-b/blogs.zip"
    fields, n, posts, dated, unknown = Counter(), 0, 0, 0, 0
    pattern = re.compile(rb"<\s*([A-Za-z][\w.-]*)\b[^>]*>", re.I)
    for_post = re.compile(rb"<post\b[^>]*>.*?</post\s*>", re.I | re.S)
    with ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir() or not info.filename.lower().endswith(".xml"):
                continue
            if n % 64 == 0:
                check()
            n += 1
            body = archive.read(info)
            posts += len(re.findall(rb"<post\b", body, re.I))
            dated += len(re.findall(rb"<date\b", body, re.I))
            schema = for_post.sub(b"<post>", body)
            names = [v.decode("ascii").lower() for v in pattern.findall(schema)]
            fields.update(k for k in names if k in {"blog", "date", "post", "mood", "rating", "score"})
            unknown += sum(k not in fields for k in names)
    if n == 0 or not posts:
        raise ValueError("Empty post roster")
    if any(k in fields for k in ("mood", "rating", "score")) or unknown:
        return dict(sourcePin=lane.pin(path), documents=n, postTags=posts, dateTags=dated,
                    fieldCounts=dict(fields), unknownTags=unknown, moodOrRating=None,
                    limit="Additional markup requires structural review before claiming absence.")
    return dict(sourcePin=lane.pin(path), documents=n, postTags=posts, dateTags=dated,
                fieldCounts=dict(fields), moodOrRating=False, writersWithTwenty=0,
                datedPostsWithRatingForThoseWriters=0, limit="Element names outside the post body only. No inference from filenames or prose.")


# Chosen against questionnaire wording before consulting any lead. An emotion,
# personality trait, cause or appraisal alone does not establish a named need.
NEEDS = {
    "coso": {"contact": "contact", "network": "contact", "loneliness": "contact"},
    "waves": {"financial": "savings", "physical_own": "health", "physical_lovedones": "health",
              "mental_own": "health", "mental_lovedones": "health",
              "safety_own": "tranquility", "safety_lovedones": "tranquility",
              "separatedfamily": "family"},
    "support": {"relatedness": "contact"},
}
FIELDS = {
    "coso": "contact loneliness network",
    "events": "Conscientiousness Extraversion Neuroticism accept_conseq attention effort goal_relevance goal_support not_consider predict_conseq predict_event self_control standards suddenness urgency",
    "stories": "Openness stressful",
    "support": "competence relatedness",
    "waves": "anger anxiety desire disgust domviolence fear financial gettingbasics life_event_impact losingjob mental_lovedones mental_own physical_lovedones physical_own relaxation sadness safety_lovedones safety_own separatedfamily socialunrest worry",
}


def singles(week, check):
    job = week / "jobs/Q89"
    f = job / "B-r43_outcome/rows.jsonl"
    require_pin(f, lane.read(job / "done.json")["arms"]["r43_outcome"]["rowsPin"])
    marked = [json.loads(line) for line in f.read_bytes().splitlines()]
    ids = {r["id"] for r in marked if r["values"] and r["values"]["kind"] == "SINGLE"}
    if len(marked) != 60 or ids != {question_id(s, k) for s, fields in FIELDS.items() for k in fields.split()}:
        raise ValueError("Frozen SINGLE roster differs")
    out, sources = [], {}
    for source, names in FIELDS.items():
        check()
        path = week / "cards" / ("TP160-" + source) / "result.json"
        data = lane.read(path) if path.exists() else {}
        scores = data.get("scoreNames", [])
        sources[source] = {"writers": data.get("writers"), "available": bool(data),
                           "receipt": lane.pin(path) if data else None}
        for key in names.split():
            out.append({"source": source, "outcome": key, "need": NEEDS.get(source, {}).get(key),
                        "listedInPrimary": key in scores})
    return dict(single=len(ids), labelsPin=lane.pin(f), sources=sources, mapping=out,
                mapped=sum(r["need"] is not None for r in out),
                limit="One reader selected the outcomes. Unmapped means the wording does not pick one of the seventeen tags unambiguously. The presence of a primary score does not certify that its reader panel or uncertainty is available.")
