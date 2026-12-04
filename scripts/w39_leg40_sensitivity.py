"""TP131 comparisons against the registered primary fit, from saved topic cells."""

from pathlib import Path

import word_table_lane as lane
from w39_leg40 import write

PARENTS = {
    "TP117-waves": 3,
    "TP117-coso": 4,
    "TP118-waves": 3,
    "TP118-support": 3,
    "TP119-waves": 3,
    "TP119-support": 3,
}


def calls(cell, source):
    result = {}
    if cell["result"]["void"]:
        return result
    for test, values in cell["verdicts"].items():
        if "verdict" in values:
            target = (
                "relatedness"
                if source == "foundational-need-support"
                else "separatedfamily"
            )
            result[test, target] = values["verdict"]
        else:
            result.update(
                {(test, target): row["verdict"] for target, row in values.items()}
            )
    return result


def compare(primary, cells, source):
    comparisons = []
    for role, baseline in primary.items():
        fixed = calls(cells[baseline], source)
        for key, cell in sorted(cells.items()):
            variant_role, _, adjustment = key.split("-")
            if key == baseline or adjustment != "adjusted":
                continue
            # Changing reader and topic count together would confound the comparison.
            if variant_role != role and key.split("-")[1] != baseline.split("-")[1]:
                continue
            variant = calls(cell, source)
            if variant and variant.keys() != fixed.keys():
                raise ValueError("The saved topic cells test different endpoints")
            for (test, target), original in sorted(fixed.items()):
                value = variant.get((test, target), "void")
                comparisons.append(
                    [baseline, key, test, target, original, value, value != original]
                )
    return comparisons


def measure(week, check):
    from w39_leg40_topics import publish

    rows, pins = {}, {}
    for parent, block in PARENTS.items():
        check()
        path = week / f"leg40/verified/block-{block:02}/{parent}.json"
        original = lane.read(path)
        if original["card"] != parent:
            raise ValueError("Parent name mismatch")
        released = publish(original)
        rows[parent] = compare(
            released["registeredFits"], original["tables"], original["source"]
        )
        pins[parent] = lane.pin(path)
    write(
        week / "cards/TP131-topics/result.json",
        {
            "card": "TP131-topics",
            "parents": pins,
            "rows": rows,
            "operatorPin": lane.pin(Path(__file__)),
            "scope": "Saved type-adjusted fits only. Each row varies either topic count or reader. TP119 rows refer to the two operator checks separately.",
            "limit": "A verdict that holds in these comparisons has been tried against these variants only.",
        },
    )
    return 0


def matrix_readers(week, check):
    rows, pins = {}, {}
    for parent in ("TP115-events", "TP115-stories", "TP116"):
        check()
        source = week / f"leg40/verified/block-01/{parent}.json"
        saved = lane.read(source)
        if saved["card"] != parent:
            raise ValueError("Unexpected matrix source")
        by_target = {}
        for key, cell in saved["tables"].items():
            left, right = key.split("/")
            target, role = (left, right) if parent == "TP116" else (right, left)
            by_target.setdefault(target, {})[role] = cell["verdicts"]
        comparisons = []
        for target, arms in sorted(by_target.items()):
            if (
                set(arms) != {"B", "W", "agreed"}
                or not arms["B"].keys() == arms["W"].keys() == arms["agreed"].keys()
            ):
                raise ValueError("Incomplete common endpoint")
            for first, second in (("B", "W"), ("B", "agreed"), ("W", "agreed")):
                for test in sorted(arms[first]):
                    a, b = arms[first][test]["word"], arms[second][test]["word"]
                    comparisons.append([first, second, test, target, a, b, a != b])
        rows[parent] = comparisons
        pins[parent] = lane.pin(source)
    write(
        week / "cards/TP131-matrix/result.json",
        {
            "card": "TP131-matrix",
            "rows": rows,
            "parents": pins,
            "scope": "Each unordered reader contrast appears once per endpoint. The agreed subset changes sample composition as well as requiring agreement.",
            "limit": "These calls compare saved reader definitions on the same source. They are sensitivity checks, with no new independent sample.",
        },
    )
    return 0
