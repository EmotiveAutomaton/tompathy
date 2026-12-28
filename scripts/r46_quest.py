"""TP274 B4. Bind menus and sufficient alternatives, never score a reader."""

import ast
import csv
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import r46_archive as archive

UNIT = "TP274-r48-external-bench"
PART = "quest-bind-v1"
DOC = Path("docs/exchange/r46/dec26a/QUEST_BINDING.md")
RULES = "b9501d8e746201e2f350bf47bbe6ed54fc765ca6108f54b120bcd1b340ffffed"
STAGE = "dc1912650b85daff89220f134ec1c9315fb92cf35c17b72aa16b2e4bcfe1e9c4"
SOURCE = "467d83983aa6a968896268412d2343ccfda9117d7196091c800e6bbf0ea99682"
ROWS = {"GSM-Q": 23642, "GSME-Q": 6591, "Logic-Q": 1150, "Planning-Q": 7500}
ARITH = ("GSM-Q", "GSME-Q")
VISIBLE = {
    **{k: ("Rewritten Problem", "Possible Questions") for k in ARITH},
    "Logic-Q": ("known_facts", "known_untrue_facts", "rules", "goal", "all_valid_qs"),
    "Planning-Q": ("conditions", "goals", "all_valid_qs"),
}


class Unresolved(ValueError):
    """The code is a countable exclusion. No raw content in errors."""


def canonical(s):
    if type(s) is not str or not s.strip():
        raise Unresolved("empty")
    return " ".join(unicodedata.normalize("NFC", s).split())


def alternative_strings(s, *, allow_single):
    """Inspect literal nodes without execution, preserving repetitions in sets."""
    if type(s) is not str or not s.strip() or s.strip() == "set()":
        raise Unresolved("empty")
    value = s.strip()
    if value[0] not in "[{":
        if not allow_single:
            raise Unresolved("shape")
        return (canonical(value),)
    try:
        tree = ast.parse(value, mode="eval").body
    except (SyntaxError, ValueError, RecursionError):
        raise Unresolved("shape") from None
    if not isinstance(tree, (ast.Set, ast.List)) or not tree.elts:
        raise Unresolved("shape")
    if any(
        not isinstance(v, ast.Constant) or type(v.value) is not str for v in tree.elts
    ):
        raise Unresolved("joint-or-nontext")
    return tuple(canonical(v.value) for v in tree.elts)


@dataclass(frozen=True, slots=True)
class Blind:
    problem: tuple[str, ...]
    options: tuple[str, ...]


def visible(table, fields):
    names = VISIBLE[table]
    if set(fields) != set(names):
        raise ValueError("Only the problem and menu are permitted")
    context = tuple(canonical(fields[k]) for k in names[:-1])
    choices = alternative_strings(fields[names[-1]], allow_single=False)
    if len(choices) < 2 or len(choices) != len(set(choices)):
        raise Unresolved("ambiguous-menu")
    return Blind(context, tuple(sorted(choices)))


def answers(blind, primary, secondary=""):
    ix = {s: i for i, s in enumerate(blind.options)}
    first = alternative_strings(primary, allow_single=True)
    if any(s not in ix for s in first):
        raise Unresolved("unmatched-key")
    other = (
        alternative_strings(secondary, allow_single=True) if secondary.strip() else ()
    )
    if any(s not in ix for s in other):
        raise Unresolved("unresolved-secondary")
    sufficient = tuple(sorted({ix[s] for s in first + other}))
    if len(sufficient) == len(ix):
        raise Unresolved("all-sufficient")
    return sufficient


def credit(scores, keys):
    """For an eventual frozen reader. Used only on constructed cases in this bind."""
    if len(scores) < 2 or not all(math.isfinite(v) for v in scores):
        raise ValueError("Incomplete menu")
    chosen = set(keys)
    if (
        not chosen
        or not chosen < set(range(len(scores)))
        or any(type(i) is not int for i in chosen)
    ):
        raise ValueError("Invalid target set")
    best = max(scores)
    wins = {i for i, v in enumerate(scores) if v == best}
    return len(chosen & wins) / len(wins), len(chosen) / len(scores)


def digest(x):
    return hashlib.sha256(
        json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


class Groups:
    def __init__(self):
        self.ids = {}
        self.parent = []

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def add(self, table, problem, identifier):
        domain = "arithmetic" if table in ARITH else table
        links = [(domain, digest(problem))]
        if table in ARITH:
            links.append(("arithmetic-id", digest(canonical(identifier))))
        i = len(self.parent)
        self.parent.append(i)
        for k in links:
            a, b = self.find(i), self.find(self.ids.setdefault(k, i))
            self.parent[max(a, b)] = min(a, b)


def inspect_table(table, lines, groups, check):
    reader = csv.reader(lines, strict=True)
    head = next(reader)
    fields = VISIBLE[table]
    cols = {name: head.index(name) for name in fields}
    label = head.index("GT Question" if table in ARITH else "gt_qs")
    extra = head.index("Rewritten Problem Answer") if table in ARITH else None
    id_col = head.index("Question ID") if table in ARITH else None
    if len(set(head)) != len(head):
        raise ValueError("Repeated header")
    c = Counter()
    problems, keys = hashlib.sha256(), hashlib.sha256()
    start = len(groups.parent)
    multi = 0
    for row_id, row in enumerate(reader):
        if row_id % 256 == 0:
            check()
        if len(row) != len(head):
            raise ValueError("Row width changed")
        try:
            menu = visible(table, {k: row[j] for k, j in cols.items()})
        except Unresolved as e:
            c["input-" + str(e)] += 1
            continue
        problems.update(bytes.fromhex(digest([row_id, menu.problem, menu.options])))
        try:
            target = answers(menu, row[label], row[extra] if extra is not None else "")
            identifier = canonical(row[id_col]) if id_col is not None else None
        except Unresolved as e:
            c["key-" + str(e)] += 1
            continue
        groups.add(table, menu.problem, identifier)
        keys.update(bytes.fromhex(digest([row_id, target])))
        multi += int(len(target) > 1)
        c["linked"] += 1
    assert c["linked"] == len(groups.parent) - start
    return {
        "rows": sum(c.values()),
        "counts": dict(c),
        "multiple": multi,
        "visible": problems.hexdigest(),
        "answers": keys.hexdigest(),
    }


def validate(plan, registered):
    receipt = plan.get("quest", {})
    if not (
        plan.get("identity") == "r46/dec26a"
        and re.fullmatch(r"dec26a-b[0-9]{2,}", plan.get("block", ""))
        and plan.get("lane") == "cpu"
        and plan.get("units") == [UNIT]
        and UNIT in registered
        and plan.get("component") == PART
        and receipt.get("rules") == RULES
        and receipt.get("sourcePin") == SOURCE
        and receipt.get("stagedPin") == STAGE
        and receipt.get("slot") == "B4"
        and receipt.get("slug") == archive.SLOTS["B4"]
        and receipt.get("files") == 4
        and receipt.get("terms") == "CC BY 4.0"
        and receipt.get("scientificAdmission") is False
        and not any(
            k in plan
            for k in (
                "ratings",
                "policy",
                "activation",
                "previous",
                "pair",
                "cpuModels",
                "gatePins",
            )
        )
    ):
        raise ValueError("Unregistered QuestBench source or lane")


def run(plan, registered, check):
    validate(plan, registered)
    check()
    files = archive.staged("B4", plan["quest"])
    if {k for k in files if k.endswith(".csv")} != {f"raw/{k}.csv" for k in ROWS}:
        raise ValueError("Unexpected QuestBench table inventory")
    groups = Groups()
    tables = {}
    slices = {}
    for name, size in ROWS.items():
        start = len(groups.parent)
        with files[f"raw/{name}.csv"].open(encoding="utf-8-sig", newline="") as stream:
            row = inspect_table(name, stream, groups, check)
        if row["rows"] != size:
            raise ValueError("Unexpected QuestBench row count")
        tables[name] = row
        slices[name] = slice(start, len(groups.parent))
    roots = [groups.find(i) for i in range(len(groups.parent))]
    for name, idx in slices.items():
        tables[name]["groups"] = len(set(roots[idx]))
    check()
    return {
        "component": PART,
        "eligible": False,
        "primary": False,
        "scored": False,
        "rules": RULES,
        "stage": STAGE,
        "tables": tables,
        "grouping": digest(roots),
        "groups": len(set(roots)),
    }
