"""Round 44 source census. No fitting, reader inference, or release of keyed rows."""
import gzip
import hashlib
import json
import os
import re
from collections import Counter, defaultdict

import word_table_lane as lane
from rapid_gpu import require_pin

EVENTS = "bebf23d257d5f8f2efe6304c2adf21979ba0a02e7a43cc5affcc031b5066049c"
TEXTS = "ccb314d8d700e08aaed526e287868204df0a2d5a82d6c7c3c07b8701967e4f92"
PROJECTION = "be3af21ed38c64510e469139d739ae365e1d4c219baf108d37c792dee268f9e7"
FORMS = {
    "joy": "joy|joyful|joyfully|joyous|happy|happier|happiest|happily|happiness",
    "fear": "fear|fears|feared|fearing|fearful|afraid",
    "anger": "anger|angered|angry|angrier|angriest|angrily",
    "sadness": "sad|sadly|sadder|saddest|sadness|saddened|saddening",
    "disgust": "disgust|disgusts|disgusted|disgusting|disgustingly",
    "shame": "shame|shamed|shameful|ashamed",
    "guilt": "guilt|guilty|guiltier|guiltiest|guiltily",
}


def digest(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def frozen(path, data):
    if path.is_file():
        if path.read_bytes() != data:
            raise ValueError("Different prior intake: " + path.name)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".preparing")
    if temp.exists():
        if temp.read_bytes() != data:
            raise ValueError("Interrupted intake differs")
    else:
        with temp.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    if os.name == "nt":
        temp.rename(path)  # Windows rejects existing destinations.
    else:
        os.link(temp, path)
        temp.unlink()


def event_roster(week, dest, check):
    import numpy as np

    source = week / "copies/events.npz"
    texts = week.parent / "rapid-20261127/inputs/envent.jsonl.gz"
    require_pin(source, EVENTS)
    require_pin(texts, TEXTS)
    with np.load(source, allow_pickle=False) as array:
        selected = {i: e for i, e in zip(array["id"].tolist(), array["emotion"].tolist(), strict=True)
                    if e in ("anger", "sadness", "fear")}
    if Counter(selected.values()) != dict.fromkeys(("anger", "sadness", "fear"), 550):
        raise ValueError("Recalled event panel differs")
    keyed = {}
    with gzip.open(texts, "rt", encoding="utf8") as stream:
        for j, line in enumerate(stream):
            if j % 256 == 0:
                check()
            item = json.loads(line)
            if set(item) != {"id", "text"} or item["id"] in keyed or not item["text"].strip():
                raise ValueError("Blind input schema or uniqueness differs")
            keyed[item["id"]] = item["text"]
    if len(keyed) != 6600:
        raise ValueError("Incomplete Q28 input")
    order = sorted(selected, key=digest)
    payload = "".join(json.dumps({"id": key, "text": keyed[key]}, ensure_ascii=False) + "\n"
                      for key in order).encode("utf8")
    output = dest / "blind.jsonl"
    frozen(output, payload)
    return {"rows": len(order), "perFeeling": dict(Counter(selected.values())),
            "orderedIds": digest("\n".join(order)), "eventPin": EVENTS, "sourcePin": TEXTS,
            "blindPin": lane.pin(output), "textField": "hidden_emo_text"}


def coping_rows(week, dest, check):
    import pandas as pd
    from w39_week42_topup_bindings import isear_rows

    folder = week.parent / "person-teacher/cb"
    report = folder / "isear.json"
    meta = folder / "isear-meta.json"
    pins = lane.read(folder / "inputs.json")["isear"]
    require_pin(report, pins["reports"])
    require_pin(meta, pins["metadata"])
    projection = week / "week42/intake/TP185-projection-keyed.tsv"
    require_pin(projection, PROJECTION)
    cells = defaultdict(list)
    for line in projection.read_text().splitlines():
        token, answer = line.split("\t")
        cells[token].append(answer)
    if any(len(set(opts)) != 1 for opts in cells.values()):
        raise ValueError("Conflicting options on a repeated response")
    cols = "SUBJ EMOT SIT PLEA EXPC INTS CAUS".split()
    frame = pd.read_csv(folder / "isear.csv", usecols=cols, dtype=str, keep_default_na=False)[cols]
    def clean(x):
        return x.strip().replace("\r\n", "\n").replace("\r", "\n")
    options = defaultdict(dict)
    tokens = Counter()
    for row in frame.itertuples(index=False, name=None):
        subj, *values = map(clean, row)
        token = digest("\x1f".join([subj, *values]))
        tokens[token] += 1
        options[tuple(values)][subj] = cells[token][0]
    if tokens != Counter({k: len(v) for k, v in cells.items()}) or sum(tokens.values()) != 7666:
        raise ValueError("Coping source multiset differs")
    # SUBJ can repeat across sites. Resolve only within an already anonymized
    # person's complete set of responses. Never project site or other attributes.
    candidates, hold = {}, []
    for j, (record, item) in enumerate(zip(isear_rows(meta), lane.read(report), strict=True)):
        if j % 512 == 0:
            check()
        key, person, feeling, pleasant, expect, intensity, cause = record
        if key != item["id"]:
            raise ValueError("Metadata order differs")
        text = clean(item["text"])
        opts = options[feeling, text, pleasant, expect, intensity, cause]
        candidates[person] = candidates.get(person, set(opts)) & set(opts)
        hold.append((key, person, feeling, text, pleasant, expect, intensity, cause, opts))
    rows = []
    for key, person, feeling, text, pleasant, expect, intensity, cause, opts in hold:
        answers = {opts[z] for z in candidates[person]}
        if len(answers) != 1:
            raise ValueError("Unresolved response alignment")
        rows.append((key, person, feeling, text, pleasant, expect, intensity, cause, answers.pop()))
    if len(rows) != 7666 or len({z[0] for z in rows}) != 7666:
        raise ValueError("Incomplete or duplicated reports")
    path = dest / "coping.jsonl"
    frozen(path, "".join(json.dumps([r[0], r[-1]]) + "\n" for r in rows).encode())
    return rows, lane.pin(path)


def isear_census(week, dest, check):
    rows, alignment = coping_rows(week, dest, check)
    patterns = {k: re.compile(r"\b(?:" + v + r")\b", re.I) for k, v in FORMS.items()}
    groups = {}
    for code in "1234567":
        sample = [x for x in rows if x[2] == code]
        hits = {k: sum(bool(p.search(x[3])) for x in sample) for k, p in patterns.items()}
        groups[code] = dict(n=len(sample), hits=hits, pleasant=sum(x[4] == "1" for x in sample),
                            coping=dict(Counter(x[-1] for x in sample)))
    for g in groups.values():
        word, runner = sorted(g["hits"], key=g["hits"].get, reverse=True)[:2]
        unique = all(g["hits"][word] * z["n"] > z["hits"][word] * g["n"]
                     for z in groups.values() if z is not g)
        g["feeling"] = word if unique and g["hits"][word] >= 2*g["hits"][runner] else None
    pleasant = [k for k, g in groups.items() if g["pleasant"] * 2 > g["n"]]
    if len(pleasant) != 1 or groups[pleasant[0]]["feeling"] != "joy":
        for g in groups.values():
            if g["feeling"] == "joy":
                g["feeling"] = None
    valid = {k: [r[i] for r in rows if r[i] in codes] for k, i, codes in
             [("cause", 7, set("1234")), ("expect", 5, set("123")), ("coping", 8, set("12345"))]}
    return {"rows": len(rows), "respondents": len({x[1] for x in rows}), "groups": groups,
            "forms": FORMS, "projectionPin": PROJECTION, "alignmentPin": alignment,
            "valid": {k: dict(Counter(z)) for k, z in valid.items()},
            "missing": {k: len(rows)-len(z) for k, z in valid.items()},
            "copingOverall": dict(Counter(x[-1] for x in rows)), "providerEndpointsHeld": False}


def decide_coping(census):
    groups = census["groups"]
    joy = [key for key, g in groups.items() if g["feeling"] == "joy"]
    choices = groups[joy[0]]["coping"] if len(joy) == 1 else {}
    counts = [choices.get(i, 0) for i in "12345"]
    eligible = bool(sum(counts)) and 3*sum(counts[3:]) >= 2*sum(counts)
    return dict(joyCode=joy[0] if len(joy) == 1 else None, valid=sum(counts), counts=counts,
                fourFive=sum(counts[3:]), passed=eligible, powerless=1 if eligible else None,
                able=5 if eligible else None,
                copingByCode={k: v["coping"] for k, v in groups.items()})


def bind(week, name, dest, check):
    if name.startswith("TP189-list-"):
        return event_roster(week, dest, check)
    if name == "TP185-bind":
        return isear_census(week, dest, check)
    if name == "TP185-coping-table":
        path = week / "cards/TP185-bind/result.json"
        return dict(decide_coping(lane.read(path)), sourcePin=lane.pin(path))
    raise ValueError("Unknown binding " + name)
