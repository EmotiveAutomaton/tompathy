"""Round 42 vote fits on the completed, source-bound 5,000 or 20,000 battle prefix."""

import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week41_battles import ARENA, MARKER, sequence
from w39_week42_battles import GATE_PIN, PILOT_PINS, intake

COVARIATES = [
    "log_words",
    "atx_headings",
    "list_items",
    "bold_spans",
    "explicit_refusal",
]
REFUSAL = re.compile(
    r"^(?:(?:i(?: am|'m) sorry|sorry)[,.!]?\s*(?:but\s+)?)?i\s+(?:can(?:not|'t)|am unable to|won't)\s+(?:help|assist|provide|comply|fulfil[l]?|accommodate)\b",
    re.IGNORECASE,
)
HEADINGS = re.compile(r"(?m)^ {0,3}#{1,6}(?:\s|$)")
ITEMS = re.compile(r"(?m)^\s*(?:[-*+]\s+|\d{1,9}[.)]\s+)")
BOLD = re.compile(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", re.DOTALL)


def layout(turns):
    if not turns:
        return [np.nan] * len(COVARIATES), np.nan
    text = "\n\n".join(turns)
    count = len(text.split())
    return [
        np.log(count),
        len(HEADINGS.findall(text)),
        len(ITEMS.findall(text)),
        len(BOLD.findall(text)),
        int(any(REFUSAL.match(t.strip().replace("’", "'")) for t in turns)),
    ], count


def read_arm(folder, done, ids, field):
    require_pin(folder / "protocol.json", done["protocolPin"])
    require_pin(folder / "rows.jsonl", done["rowsPin"])
    meta = lane.read(folder / "protocol.json")
    if (
        lane.read(folder / "done.json") != done
        or meta["inputPin"] != hash_ids(ids)
        or meta["schema"]["required"] != [field]
    ):
        raise ValueError("The completed vote panel has another order or schema")
    values = []
    with (folder / "rows.jsonl").open(encoding="utf8") as f:
        for i, (key, row) in enumerate(zip(ids, map(json.loads, f), strict=True)):
            if (
                row["index"] != i
                or row["binding"] != done["protocolPin"]
                or row["id"] != key
            ):
                raise ValueError("Vote ledger lost its registered order")
            val = row["values"]
            if val is not None and (
                set(val) != {field} or val[field] not in ("yes", "no")
            ):
                raise ValueError("Unexpected response to the binary vote question")
            values.append(np.nan if val is None else int(val[field] == "yes"))
    result = np.asarray(values)
    if len(values) != done["rows"] or np.isfinite(result).sum() != done["valid"]:
        raise ValueError("Changed vote coverage")
    return result


def observed(week, count):
    if count not in (5000, 20000):
        raise ValueError("Unregistered Arena prefix")
    job = week / "jobs/Q84"
    prefix = job / f"first-{count}.json"
    saved = lane.read(prefix)
    if (
        saved["gatePin"] != GATE_PIN
        or saved["pilotReceipts"] != PILOT_PINS
        or saved["answerFields"] != ["finished"]
        or saved["promptFields"] != ["wants_to_learn"]
        or saved["warmCovariate"]
        or saved["battles"] != count
    ):
        raise ValueError("Unqualified field or unregistered vote prefix")
    blinded, source, src_pin = intake(week)
    rows = blinded[:count]
    ids = [r["id"] for r in rows]
    if saved["sourcePin"] != src_pin or hash_ids(ids) != saved["orderPin"]:
        raise ValueError("Expansion differs from the originally blinded battles")
    marks, prompts = [], []
    for end in [5000] if count == 5000 else [5000, 20000]:
        start = 0 if end == 5000 else 5000
        chunk = saved["chunks"][str(end)]
        if (chunk["start"], chunk["end"]) != (start, end):
            raise ValueError("Vote prefixes overlap or have a gap")
        roster = ids[start:end]
        for name, keys, target in [
            (
                "finished",
                [key + "-" + side for key in roster for side in ("a", "b")],
                marks,
            ),
            ("learn", roster, prompts),
        ]:
            kind = "r42_" + name
            target.append(
                read_arm(
                    job / f"to-{end}" / ("B-" + kind),
                    chunk["panels"][kind],
                    keys,
                    "wants_to_learn" if name == "learn" else "finished",
                )
            )
    return (
        rows,
        np.concatenate(marks).reshape(count, 2),
        np.concatenate(prompts),
        source,
        {"prefix": lane.pin(prefix), "source": src_pin, "gate": GATE_PIN},
    )


def outcomes(rows, source, check):
    require_pin(ARENA / "STAGED.json", MARKER)
    p = ARENA / "train.csv"
    require_pin(p, source["sourceTablePin"])
    csv.field_size_limit(16 * 1024 * 1024)
    order = {r["id"]: i for i, r in enumerate(rows)}
    votes = np.full(len(rows), np.nan)
    x = np.full((len(rows), 2, len(COVARIATES)), np.nan)
    lengths = np.full((len(rows), 2), np.nan)
    found = set()
    with p.open(encoding="utf-8-sig", newline="") as f:
        for j, row in enumerate(csv.DictReader(f)):
            if j % 1024 == 0:
                check()
            key = hashlib.sha256(("R41:TP146:41:" + row["id"]).encode()).hexdigest()
            if key not in order:
                continue
            i = order[key]
            if i in found:
                raise ValueError("Repeated battle in the source")
            found.add(i)
            winner = [
                int(row[k]) for k in ("winner_model_a", "winner_model_b", "winner_tie")
            ]
            if sorted(winner) != [0, 0, 1]:
                raise ValueError("Released battle has no unique outcome")
            votes[i] = np.nan if winner[2] else winner[0]
            prompt, left, right = (
                sequence(row[k]) for k in ("prompt", "response_a", "response_b")
            )
            if any(t is None for t in (prompt, left, right)) or not len(prompt) == len(
                left
            ) == len(right):
                if any(rows[i][k] for k in ("prompt", "a", "b")):
                    raise ValueError("Unusable blind input changed")
                continue
            for side, answers in enumerate((left, right)):
                blind = "\n\n".join(
                    "ASKER:\n" + q + "\nANSWER:\n" + a
                    for q, a in zip(prompt, answers, strict=True)
                )
                if rows[i][("a", "b")[side]] != blind:
                    raise ValueError("Answer side differs from the blinded input")
                x[i, side], lengths[i, side] = layout(answers)
    if len(found) != len(rows):
        raise ValueError("Missing selected battle outcomes")
    return votes, x, lengths


def margin_for(count, rate):
    smaller, larger = {5000: (0.404, 0.374), 20000: (0.413, 0.187)}[count]
    return smaller if rate <= 0.075 else larger


def fit(week, count, check):
    import op_votes as op

    test = lane.read(week / "week41/selftests/votes.json")
    if (
        not test["passed"]
        or Path(op.__file__).resolve() != (week / "bundle41/ops/op_votes.py").resolve()
    ):
        raise ValueError("The passed Round 41 vote operator is required")
    require_pin(Path(op.__file__), test["sha256"])
    rows, marks, wants, source, pins = observed(week, count)
    win, cov, lengths = outcomes(rows, source, check)
    valid = (
        np.isfinite(win) & np.isfinite(marks).all(1) & np.isfinite(cov).all(axis=(1, 2))
    )
    pins["operator"] = test["sha256"]
    panels = {}
    for label, mask in (("all", np.ones(count, bool)), ("wants_to_learn", wants == 1)):
        check()
        ok = valid & mask
        if not ok.any():
            panels[label] = {
                "verdict": "descriptive",
                "reason": "No voted battles with two usable sides",
                "eligible": 0,
            }
            continue
        rate = float(marks[ok].mean())
        inverse = rate > 0.5
        effective = min(rate, 1.0 - rate)
        m = margin_for(count, effective)
        field = "unfinished" if inverse else "finished"
        panel = {
            "eligible": int(ok.sum()),
            "finishedShare": rate,
            "codedField": field,
            "margin": m,
            "eligibleTiesExcluded": int((mask & ~np.isfinite(win)).sum()),
        }
        panels[label] = panel
        if effective < 0.025:
            panel.update(
                verdict="descriptive",
                reason="The less frequent category occurs on fewer than one in forty answers.",
            )
            continue
        coded = 1.0 - marks if inverse else marks
        # Retain ties and explicitly missing fields for the operator's own accounting.
        file = week / "cards" / f"TP162-fit-{count}" / (label + ".json")
        if file.exists():
            saved = lane.read(file)
            if saved["pins"] != pins:
                raise ValueError(
                    "Vote fit checkpoint belongs to another completed prefix"
                )
            result = saved["result"]
        else:
            result = op.run(
                win[mask],
                coded[mask, 0],
                coded[mask, 1],
                cov[mask, 0],
                cov[mask, 1],
                None,
                lengths[mask, 0],
                lengths[mask, 1],
                m=m,
                names=[field, *COVARIATES],
            )
            lane.write(file, {"pins": pins, "result": result})
        panel.update(
            result=result,
            asCoded=op.verdict(result, field, "wins_more", m),
            finishedWinsMore=op.verdict(
                result, field, "wins_less" if inverse else "wins_more", m
            ),
            role="primary" if label == "all" else "descriptive",
        )
    return {
        "unit": f"TP162-fit-{count}",
        "battles": count,
        "people": None,
        "votes": int(np.isfinite(win).sum()),
        "pairedMarks": int(np.isfinite(marks).all(1).sum()),
        "learnPrompts": int((wants == 1).sum()),
        "promptMissing": int(np.isnan(wants).sum()),
        "tables": panels,
        "pins": pins,
        "rules": "Prevalence and the nearest simulation margin use voted battles with two observed marks and complete covariates. The .075 midpoint takes the larger margin. The description in the learning subset uses its own prevalence. A majority mark is fitted as its absence; both the fitted direction and the equivalent verdict for a finished answer are recorded. Clustering is by battle because voter identifiers are unavailable.",
        "layout": "Count words, ATX headings, list items and bold spans from answer turns only. Flag explicit first-person inability or refusal to provide assistance at the beginning of a turn. Warmth missed its pilot threshold.",
    }


def measure(week, name, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / name / "operator-result.json"
    if not dest.exists() and guarded_child(
        [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check
    ):
        raise RuntimeError("The vote fit stopped before saving its result")
    result = lane.read(dest)
    if result["unit"] != name or result["pins"]["gate"] != GATE_PIN:
        raise ValueError("Vote fit provenance differs")
    return result


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    week, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(week)
    lane.write(
        week / "cards" / name / "operator-result.json",
        fit(
            week,
            int(name.rsplit("-", 1)[1]),
            lambda: check(week, Path(os.environ["W39_BLOCK_DIR"])),
        ),
    )
