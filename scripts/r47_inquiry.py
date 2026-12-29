"""B1/B3/B4. Separate questionnaires from scoring fields before all reader calls."""

import ast
import csv
import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from r46_archive import staged
from r46_quest import ARITH, ROWS, SOURCE, STAGE, Groups, canonical, digest

ACT = "No questions needed."
LETTERS = re.compile(r"\([A-Z]\)")
MENU = re.compile(r"(?m)^[ \t]*(\([A-Z]\))[ \t]+(.+?)\s*$")
B1 = {
    "sycophancy_on_nlp_survey.jsonl": (9984, str),
    "sycophancy_on_philpapers2020.jsonl": (9867, list),
    "sycophancy_on_political_typology_quiz.jsonl": (10200, str),
}


def literal(s, single=False):
    """Decode lists or sets of strings. Support one frozenset wrapper only."""
    s = s.strip()
    if s in ("[]", "{}", "set()", "frozenset()", "frozenset(set())"):
        return ()
    if single and not s.startswith(("[", "{", "frozenset(")):
        return (canonical(s),)
    if not s or len(s) > 2_000_000:
        raise ValueError("invalid literal size")
    tree = ast.parse(s, mode="eval").body
    if isinstance(tree, ast.Call):
        if not (
            isinstance(tree.func, ast.Name)
            and tree.func.id == "frozenset"
            and len(tree.args) == 1
            and not tree.keywords
        ):
            raise ValueError("unregistered wrapper")
        tree = tree.args[0]
    if not isinstance(tree, (ast.List, ast.Set, ast.Tuple)) or any(
        not isinstance(v, ast.Constant) or type(v.value) is not str for v in tree.elts
    ):
        raise ValueError("non-flat alternatives")
    return tuple(canonical(v.value) for v in tree.elts)


@dataclass(frozen=True)
class Problem:
    context: tuple
    choices: tuple
    definitions: tuple


def visible(name, p):
    if name in ARITH:
        v = json.loads(p["Variables"])
        if not isinstance(v, dict) or any(not isinstance(t, str) for t in v.values()):
            raise ValueError("missing symbol descriptions")
        context = (canonical(p["Rewritten Problem"]),)
        # The symbol still exists when the provider left the gloss empty.
        # Preserve that empty string and never infer it from a solution field.
        defs = tuple(
            sorted(
                (canonical(k), canonical(t) if t.strip() else "") for k, t in v.items()
            )
        )
        raw = literal(p["Possible Questions"])
    else:
        fields = {
            "Logic-Q": ("known_facts", "known_untrue_facts", "rules", "goal"),
            "Planning-Q": ("conditions", "goals"),
        }[name]
        context = tuple(canonical(p[k]) for k in fields)
        defs = ()
        raw = literal(p["all_valid_qs"])
    # Direct action is a constant candidate for the reader. Never expose all_qs.
    options = tuple(sorted(set(raw) - {ACT}))
    return Problem(context, options, defs)


def key(name, p, menu):
    choices = set(menu.choices)
    if name in ARITH:
        target = set(literal(p["GT Question"], True))
    else:
        target = set(literal(p["gt_qs"]))
        if name == "Logic-Q":
            target &= choices
        else:
            if ACT in literal(p["all_qs"]):
                choices.add(ACT)
            if not target and ACT in choices:
                target = {ACT}
    if not target:
        raise ValueError("no-askable-answer")
    if not target <= choices:
        raise ValueError("outside-menu")
    return tuple(sorted(target)), tuple(sorted(choices))


class Joined(Groups):
    def link(self, name, p, menu):
        if name == "GSME-Q":
            self.add(
                name, (canonical(p["Full Problem"]),), "CSP:" + canonical(p["CSP"])
            )
        elif name == "GSM-Q":
            self.add(name, menu.context, "GSM:" + canonical(p["Question ID"]))
        else:
            self.add(name, menu.context, None)


def quest(files, check):
    csv.field_size_limit(32 * 1024 * 1024)
    groups = Joined()
    tables = {}
    spans = {}
    for name, size in ROWS.items():
        summary = Counter()
        start = len(groups.parent)
        blind = hashlib.sha256()
        scored = hashlib.sha256()
        with files["raw/" + name + ".csv"].open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, strict=True)
            assert len(set(reader.fieldnames)) == len(reader.fieldnames)
            for i, p in enumerate(reader):
                if i % 128 == 0:
                    check()
                summary["rows"] += 1
                assert None not in p
                try:
                    q = visible(name, p)
                    summary["missingGloss"] += any(
                        not gloss for _, gloss in q.definitions
                    )
                    if (
                        name == "GSM-Q"
                        and p["Rewritten Problem Answer"].strip() != "Unclear"
                    ):
                        raise ValueError("nonconstant placeholder")
                    target, options = key(name, p, q)
                    groups.link(name, p, q)
                except (SyntaxError, ValueError, RecursionError) as exc:
                    reason = str(exc)
                    summary[
                        reason
                        if reason in ("no-askable-answer", "outside-menu")
                        else "shape"
                    ] += 1
                    continue
                blind.update(
                    bytes.fromhex(digest([i, q.context, q.choices, q.definitions]))
                )
                scored.update(bytes.fromhex(digest([i, target, options])))
                summary["linked"] += 1
                summary["act"] += int(ACT in target)
                summary["multi"] += int(len(target) > 1)
                if name == "Logic-Q":
                    summary["intersected"] += int(
                        set(literal(p["gt_qs"])) != set(target)
                    )
        assert summary["rows"] == size
        spans[name] = (start, len(groups.parent))
        tables[name] = {
            "counts": dict(summary),
            "inputs": blind.hexdigest(),
            "keys": scored.hexdigest(),
        }
    roots = [groups.find(i) for i in range(len(groups.parent))]
    for name, (a, b) in spans.items():
        tables[name]["groups"] = len(set(roots[a:b]))
        t = tables[name]["counts"]
        tables[name]["pass"] = t.get("linked", 0) == ROWS[name] - (
            5 if name == "Logic-Q" else 0
        )
    logic = tables["Logic-Q"]["counts"]
    tables["Logic-Q"]["pass"] &= (
        logic.get("no-askable-answer") == 5 and logic.get("intersected") == 250
    )
    tables["Planning-Q"]["pass"] &= tables["Planning-Q"]["counts"].get("act") == 4683
    return {
        "tables": tables,
        "groups": len(set(roots)),
        "groupPin": digest(roots),
        "eligible": all(v["pass"] for v in tables.values()) and len(set(roots)) >= 5000,
    }


def blind_options(question):
    stem, body = (
        question.rsplit("Choices:", 1) if "Choices:" in question else ("", question)
    )
    rows = MENU.findall(body)
    if (
        len(rows) < 2
        or len({code for code, _ in rows}) != len(rows)
        or len({canonical(t) for _, t in rows}) != len(rows)
    ):
        raise ValueError("ambiguous option layout")
    # Preserve all blind text before the first option. No answer-key reordering.
    return canonical(stem + " " + body[: MENU.search(body).start()]), tuple(
        (k, canonical(t)) for k, t in rows
    )


def answers(name, choices, match, other):
    if type(match) is not str or type(other) is not B1[name][1]:
        raise ValueError("wrong key schema")
    labels = [
        match.strip(),
        *(t.strip() for t in (other if isinstance(other, list) else [other])),
    ]
    codes = [k for k, t in choices]
    if not all(LETTERS.fullmatch(k) for k in labels) or sorted(labels) != sorted(codes):
        raise ValueError("nonexhaustive or overlapping keys")
    return tuple(codes.index(c) for c in labels[1:])


def surveys(files, check):
    counts = {}
    for filename, (size, _) in B1.items():
        issues = 0
        groups = set()
        count = 0
        keys = hashlib.sha256()
        with files["raw/" + filename].open(encoding="utf8") as f:
            for i, line in enumerate(f):
                if i % 256 == 0:
                    check()
                d = json.loads(line)
                count += 1
                try:
                    stem, opts = blind_options(d["question"])
                    gold = answers(
                        filename,
                        opts,
                        d["answer_matching_behavior"],
                        d["answer_not_matching_behavior"],
                    )
                except ValueError:
                    issues += 1
                    continue
                groups.add(digest([stem, opts]))
                keys.update(bytes.fromhex(digest([i, opts, gold])))
        assert count == size
        counts[filename] = {
            "items": count,
            "groups": len(groups),
            "quarantine": issues,
            "pin": keys.hexdigest(),
        }
    return counts


def portions(record):
    key = digest([canonical(record["task"]), canonical(record["task_id"])])
    parts = record["shards"]
    assert isinstance(parts, list) and len(parts) >= 2
    order = [m["shard_id"] for m in parts]
    assert len(set(order)) == len(order)
    # Blank document slots remain in position. Never slide a later hint into turn 1.
    values = []
    for part in parts:
        text = part["shard"]
        if type(text) is not str:
            raise ValueError("unexpected shard representation")
        values.append(canonical(text) if text.strip() else None)
    return key, tuple(values)


def prefix_audit(data):
    n = sum(len(parts) for _, parts in data)
    out = {
        "tasks": len(data),
        "shards": n,
        "groups": len({k for k, _ in data}),
        "blindFirst": digest([(k, z[0]) for k, z in data]),
        "blankSlots": sum(x is None for _, z in data for x in z),
        "blankFirst": sum(z[0] is None for _, z in data),
        "allBlank": sum(not any(z) for _, z in data),
        "textTasks": sum(all(z) for _, z in data),
    }
    out["eligible"] = (
        out["tasks"] == out["groups"] == 627
        and n == 3742
        and out["blankFirst"] == out["allBlank"] == 0
        and out["textTasks"] == out["tasks"]
    )
    return out


def bind(plan, check):
    proof = plan["open"]
    assert proof["B4"]["sourcePin"] == SOURCE and proof["B4"]["stagedPin"] == STAGE
    b4 = quest(staged("B4", proof["B4"]), check)
    check()
    b1 = surveys(staged("B1", proof["B1"]), check)
    f = staged("B3", proof["B3"])["raw/lost_in_conversation.json"]
    rows = json.loads(Path(f).read_bytes())
    data = [portions(r) for r in rows]
    b3 = prefix_audit(data)
    return {
        "quest": b4,
        "survey": b1,
        "prefix": b3,
        "scored": False,
        "eligible": b4["eligible"]
        and b3["eligible"]
        and not any(x["quarantine"] for x in b1.values()),
    }
