"""Amendment II: local holding and coverage counts. No models or outcome comparisons."""
import itertools
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin

SHEET = "TOMPATHY_0.3_ENGINE_INTERRUPT_2026-12-16.md"
SHEET_PIN = "b1446f609faba8216549be37b42ed3a30473c608b75ab5e9bd5e033de5a6a0f6"
TRIO = ("anger", "sadness", "fear")
TALK = Path("E:/EmotiveAutomaton/Projects/SoundingLine/sounding-line/corpora/store/external/"
            "convokit_wiki_corpus/wiki-corpus.zip")
WIKI_PIN = "9995d3b885338e9332496193a0b7b01453174c2d6008ec88634ad7cb884f8f41"


def paired(people, feelings, coping, intensity, valid_tags):
    rows = defaultdict(dict)
    seen = set()
    for key, label, c, i, tags in zip(people, feelings, coping, intensity, valid_tags, strict=True):
        if (key, label) in seen:
            raise ValueError("Ambiguous respondent and feeling")
        seen.add((key, label))
        if label in TRIO and c in range(1, 6) and i in range(1, 5) and tags:
            rows[key][label] = i
    result = {}
    for a, b in itertools.combinations(TRIO, 2):
        tied = [v[a] == v[b] for v in rows.values() if a in v and b in v]
        result[a+"-"+b] = dict(pairs=len(tied), tiedINTS=int(sum(tied)))
    return dict(respondents=sum(len(v) >= 2 for v in rows.values()), byPair=result)


def second(week, check):
    from w39_week42_r44_pairs import projection
    from w39_week42_topup_bindings import isear_rows

    root = week.parent / "person-teacher/cb"
    parent = week / "cards/TP175-bind/result.json"
    census = lane.read(parent)
    ans, feelings, people, pin = projection(week)
    ids = [r[0] for r in isear_rows(root / "isear-meta.json")]
    ok = []
    for start in range(0, len(ids), 128):
        check()
        path = root / "frozen-b/isear" / f"{start:07d}.npz"
        require_pin(path, census["frozenBatchPins"][path.name])
        with np.load(path, allow_pickle=False) as z:
            values = z["values"]
            if z["ids"].tolist() != ids[start:start+128] or values.shape != (len(z["ids"]), 28):
                raise ValueError("Tag and coping keys differ")
            ok.extend(np.isfinite(values).all(axis=1))
    return dict(paired(people, feelings, ans["coping"], ans["intensity"], ok),
                tagsPin=lane.pin(parent), projectionPin=pin, taggedRows=int(sum(ok)))


def holdings(week, check):
    from w39_week42_r44_bind import EVENTS, PROJECTION
    from w39_week41_paired_needs import delivered
    from w39_leg40_negotiation import INTAKE

    casino = week.parent / "readers/data/casino"
    require_pin(casino / "intake.json", INTAKE)
    source = casino / "data/casino.json"
    isear = week.parent / "person-teacher/cb/isear.csv"
    events = week / "copies/events.npz"
    files = {}
    for p, pin in [(source, lane.read(casino / "intake.json")["files"]["data/casino.json"]),
                   (events, EVENTS), (isear, None), (TALK, WIKI_PIN),
                   (week / "week42/intake/TP185-projection-keyed.tsv", PROJECTION)]:
        check()
        found = lane.pin(p) if p.is_file() else None
        if found and pin and found != pin:
            raise ValueError("Changed source " + p.name)
        files[p.name] = found
    tables = {}
    for job in ("Q61", "Q62", "Q75", "G46", "G51", "Q77", "G47", "Q79", "G53", "G58",
                "Q80", "Q81", "Q82", "Q83"):
        path = week / "jobs" / job / "done.json"
        if job == "Q62":
            path = week / "leg40/inputs/Q62-source/done.json"
        if job == "Q75" and (week / "week41/inputs/paired-need-codes/Q75/delivery.json").is_file():
            _, proof = delivered(week, job)
            tables[job] = proof["sourceReceiptPin"]
        elif path.is_file():
            tables[job] = lane.pin(path)
        else:
            segments = sorted((week / "week42/inputs/appraisals" / job).glob("*/manifest.json"))
            if segments:
                tables[job] = [lane.pin(p) for p in segments]
    return dict(files=files, tables=tables, readerSources=lane.read(week / "copies/events.json")["readerSources"])


def frequency(values):
    total = len(values)
    return [{"level": x, "count": n, "share": n/total}
            for x, n in sorted(Counter(values).items(), key=lambda p: (p[0] is None, p[0]))]


def casino_counts(raw, check):
    """Project only strategy coding, terminal actions and the three requested outcome fields."""
    from w39_leg40_negotiation import LIKING, SATISFACTION

    db = sqlite3.connect(":memory:")
    try:
        db.execute("create table source as select key as id,value as doc from json_each(?)", (raw,))
        outcomes = db.execute("""
          select json_extract(r.value,'$.outcomes.points_scored'),
                 json_extract(r.value,'$.outcomes.satisfaction'),
                 json_extract(r.value,'$.outcomes.opponent_likeness')
          from source d, json_each(d.doc,'$.participant_info') r
          where r.key in ('mturk_agent_1','mturk_agent_2') order by d.id,r.key""").fetchall()
        if any((x is not None and type(x) != int) or (s is not None and s not in SATISFACTION)
               or (o is not None and o not in LIKING) for x, s, o in outcomes):
            raise ValueError("Unexpected outcome value")
        check()
        turns = defaultdict(list)
        for key, text, task in db.execute("""
          select d.id,json_extract(t.value,'$.text'),json_extract(t.value,'$.task_data')
          from source d,json_each(d.doc,'$.chat_logs') t order by d.id,t.key"""):
            turns[key].append((text, task not in (None, "", "{}", "[]", 0)))
        labelled = set()
        labels = set()
        pairs = Counter()
        empty = 0
        for key, text, label in db.execute("""
          select d.id,json_extract(a.value,'$[0]'),json_extract(a.value,'$[1]')
          from source d,json_each(d.doc,'$.annotations') a order by d.id,a.key"""):
            if not label or not label.strip():
                empty += 1
                continue
            items = [x.strip() for x in label.split(",") if x.strip()]
            if not items or any(not re.fullmatch("[a-zA-Z_-]{1,40}", x) for x in items):
                raise ValueError("Unexpected strategy code")
            labels.update(items)
            labelled.add(key)
            pairs[(key, text)] += 1
        available = Counter((k, t) for k, rows in turns.items() for t, _ in rows)
        matched = sum((available & pairs).values())
        actions = Counter()
        for rows in turns.values():
            terminal = [t for t, _ in rows if t in ("Accept-Deal", "Walk-Away")]
            actions[terminal[-1] if terminal else "unclassified"] += 1
        if len(outcomes) != 2 * len(turns):
            raise ValueError("Incomplete role roster")
        cols = ("points_scored", "satisfaction", "opponent_likeness")
        return dict(dialogues=len(turns), participants=len(outcomes), field="annotations",
                    labelledDialogues=len(labelled), labels=sorted(labels), labelledTurns=matched,
                    unmatchedAnnotations=sum(pairs.values())-matched, emptyAnnotations=empty,
                    deals=actions["Accept-Deal"], walkAway=actions["Walk-Away"],
                    unclassified=actions["unclassified"],
                    levels={name: frequency([row[i] for row in outcomes]) for i, name in enumerate(cols)},
                    turnQuartiles=np.quantile([len(rows) for rows in turns.values()], [.25, .5, .75]).tolist(),
                    ordinaryQuartiles=np.quantile([sum(not task for _, task in rows) for rows in turns.values()],
                                                  [.25, .5, .75]).tolist())
    finally:
        db.close()


def measure(week, name, check):
    check()
    if name == "TP197-bind":
        result = holdings(week, check)
        result["second"] = second(week, check)
    elif name == "TP198-bind":
        prior = week / "cards/TP197-bind/result.json"
        inv = lane.read(prior)
        if inv["interruptPin"] != SHEET_PIN:
            raise ValueError("Inventory mismatch")
        src = week.parent / "readers/data/casino/data/casino.json"
        require_pin(src, inv["files"][src.name])
        result = casino_counts(src.read_text("utf8"), check)
        result.update(sourcePin=inv["files"][src.name], inventoryPin=lane.pin(prior),
                      tables=sorted(set(inv["tables"]) & {"Q62", "Q75", "G46", "G51"}))
    else:
        raise ValueError("Outside the binding request")
    return dict(result, interruptPin=SHEET_PIN, intakeOnly=True)

