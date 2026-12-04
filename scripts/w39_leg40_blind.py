"""Score the explicit entries of G36's single frozen, uncounted response."""

import re

import word_table_lane as lane
from day_need import NEEDS
from rapid_gpu import require_pin
from w39_cards import CHANNELS
from w39_key_events import load_panels
from w39_leg40 import write
from w39_leg40_matrix import as_keys

WORDS = ("competence", "respect", "belonging", "meaning", "body", "romance", "money")


def parse(answer):
    profiles = {c: [] for c in CHANNELS}
    issues, seen = [], set()
    headers = []
    for line in answer.splitlines():
        line = (
            line.lower().replace("**", "").replace("↑", " up ").replace("↓", " down ")
        )
        cols = [s.strip() for s in line.strip().strip("|").split("|")]
        if len(cols) < 2:
            continue
        if "channel" in cols[0]:
            headers = cols
            continue
        channel = cols[0].strip(" *" + chr(96)).upper()
        if channel not in profiles:
            continue
        if channel in seen:
            raise ValueError("Duplicated blind channel row")
        seen.add(channel)
        needs = {}
        directions = {
            s
            for i, s in enumerate(cols)
            if i < len(headers) and headers[i] == "direction" and s in ("up", "down")
        }
        for i, s in enumerate(cols[1:], 1):
            title = headers[i] if i < len(headers) else ""
            if title in WORDS and s in ("up", "down"):
                needs.setdefault(title, set()).add(s)
                continue
            scope = re.findall(r"\b(up|down)\b", title)
            for word in WORDS:
                if not re.search(rf"\b{word}\b", s):
                    continue
                if len(set(scope)) == 1:
                    signs = scope
                elif len(directions) == 1 and "need" in title:
                    signs = list(directions)
                else:
                    signs = re.findall(rf"\b{word}\b\s*[(:=\-]?\s*\b(up|down)\b", s)
                    if not signs:
                        signs = re.findall(rf"\b(up|down)\b\s*[:=\-]?\s*\b{word}\b", s)
                needs.setdefault(word, set()).update(signs)
        for word, signs in needs.items():
            if len(signs) == 1:
                profiles[channel].append(
                    ["need", list(NEEDS).index(word), next(iter(signs))]
                )
            else:
                issues.append(f"{channel}/{word} has a missing or ambiguous direction")
        timing = {
            v for s in cols[1:] for v in re.findall(r"\b(ahead|landed|neither)\b", s)
        }
        if len(timing) == 1 and "neither" not in timing:
            profiles[channel].append(["timing", next(iter(timing))])
        elif len(timing) != 1:
            issues.append(f"{channel} has missing or ambiguous timing")
    issues.extend(f"{c} has no table row" for c in CHANNELS if c not in seen)
    return profiles, issues


def prepare(week, filename="G36-profile.json"):
    out = week / "jobs/G36"
    terminal = lane.read(out / "done.json")
    answer = out / "blind-response.json"
    require_pin(answer, terminal["answerPin"])
    original = lane.read(answer)
    claim = lane.read(out / "one-call.json")
    if original["prompt"] != claim["prompt"] or original["modelPin"] != claim["digest"]:
        raise ValueError("Blind response does not match its sole call")
    try:
        sketch, issues = parse(original["response"])
    except ValueError as exc:
        sketch, issues = {c: [] for c in CHANNELS}, [str(exc)]
    if filename not in ("G36-profile.json", "G36-explicit.json"):
        raise ValueError("Unknown blind-table destination")
    file = week / "copies" / filename
    record = {
        "sketch": sketch,
        "issues": issues,
        "finish": original["finish"],
        "answerPin": terminal["answerPin"],
        "donePin": lane.pin(out / "done.json"),
        "modelPin": original["modelPin"],
    }
    if file.exists():
        if lane.read(file) != record:
            raise ValueError("The first saved blind interpretation differs")
    else:
        write(file, record)
    return file


def score(week, check):
    import op_sign_match as op

    source = week / "copies/G36-profile.json"
    parsed = lane.read(source)
    panels, counts = load_panels(week, False, False, False, check)
    levels = list(range(list(NEEDS).index("none")))
    positive = {"SEEKING", "PLAY", "CARE", "LUST", "PRIDE"}
    tables = {}
    for panel, d in zip(("chat", "events"), panels, strict=True):
        names = d["labels"]
        scores = {ch: d["scores"][:, j] for j, ch in enumerate(names)}
        sketch = {ch: parsed["sketch"][ch] for ch in names}
        for role, marks in as_keys(d).items():
            check()
            key = panel + "/" + role
            file = week / "cards/TP116-blind/cells" / (panel + "-" + role + ".json")
            if not file.is_file():
                z = op.run(
                    scores,
                    marks,
                    levels,
                    sketch,
                    names,
                    d["writer"],
                    valence={ch: 1 if ch in positive else -1 for ch in names},
                    n_shuffle=1000,
                    B=2000,
                    seed=23,
                )
                write(file, z)
            tables[key] = lane.read(file)
    write(
        week / "cards/TP116-blind/result.json",
        {
            "card": "TP116-blind",
            "counts": counts,
            "interpretation": parsed,
            "profilePin": lane.pin(source),
            "tables": tables,
            "counted": False,
            "limit": "One blind model guess. Its score is descriptive and has no effect on the prespecified sketch’s verdict.",
        },
    )
    return 0
