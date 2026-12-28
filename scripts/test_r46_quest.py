"""Synthetic QuestBench tables only. No staged content or model calls."""

import csv
import io
import json

import pytest
import r46_quest as q


def plan():
    return {
        "identity": "r46/dec26a",
        "block": "dec26a-b17",
        "lane": "cpu",
        "component": q.PART,
        "units": [q.UNIT],
        "quest": {
            "slot": "B4",
            "slug": q.archive.SLOTS["B4"],
            "rules": q.RULES,
            "files": 4,
            "terms": "CC BY 4.0",
            "scientificAdmission": False,
            "sourcePin": q.SOURCE,
            "stagedPin": q.STAGE,
        },
    }


def test_component_is_registered_and_bound():
    assert q.archive.sha(q.DOC) == q.RULES
    p = plan()
    q.validate(p, [q.UNIT])
    with pytest.raises(ValueError):
        q.validate(p, [])
    for change in [
        {"lane": "gpu"},
        {"block": "dec26a-w12"},
        {"identity": "r45/dec23a"},
        {"units": [q.UNIT, "TP269-small"]},
        {"component": "small-range-v1"},
        {"activation": {}},
        {"ratings": {}},
    ]:
        with pytest.raises(ValueError):
            q.validate(p | change, [q.UNIT])
    for key in (
        "rules",
        "slot",
        "slug",
        "terms",
        "sourcePin",
        "stagedPin",
        "files",
        "scientificAdmission",
    ):
        with pytest.raises(ValueError):
            q.validate(p | {"quest": p["quest"] | {key: None}}, [q.UNIT])


def arithmetic(raw="['C', 'A', 'B']"):
    return {"Rewritten Problem": "A  task", "Possible Questions": raw}


def test_allowlist_and_order():
    m = q.visible("GSM-Q", arithmetic())
    assert m == q.visible("GSME-Q", arithmetic("['B','C','A']"))
    assert m.problem == ("A task",) and m.options == ("A", "B", "C")
    for k in ("GT Question", "Question ID", "Rewritten Problem Answer", "solution"):
        with pytest.raises(ValueError):
            q.visible("GSM-Q", arithmetic() | {k: "B"})
    f = {
        "known_facts": "[]",
        "known_untrue_facts": "[]",
        "rules": "R",
        "goal": "T",
        "all_valid_qs": "{'C','B','A'}",
    }
    assert q.visible("Logic-Q", f).options == m.options
    with pytest.raises(ValueError):
        q.visible("Logic-Q", f | {"all_qs": "['X']"})


def test_sufficient_sets_ties_and_secondary():
    m = q.visible("GSM-Q", arithmetic())
    assert q.answers(m, "B", "B") == (1,)
    keys = q.answers(m, "B", "A")
    assert keys == q.answers(m, "['A','B']") == q.answers(m, "{'B','A'}") == (0, 1)
    assert q.credit([0, 1, 0], keys) == (1, 2 / 3)
    assert q.credit([0, 1, 1], keys) == (0.5, 2 / 3)
    assert q.credit([1, 1, 1], keys) == (2 / 3, 2 / 3)
    for bad in ((1, 2, 3), (-1,), (), (True,), (0, 1, 2)):
        with pytest.raises(ValueError):
            q.credit([0, 1, 2], bad)
    with pytest.raises(ValueError):
        q.credit([0, float("nan")], (0,))
    p = q.visible(
        "Planning-Q",
        {
            "conditions": "init",
            "goals": "final",
            "all_valid_qs": "['(on x y)','(on y z)']",
        },
    )
    assert q.answers(p, "(on x y)") == (0,)


def test_ambiguous_empty_partial_joint_or_executable_excluded():
    for bad in (
        "['A']",
        "{'B','B'}",
        "['café','cafe\u0301']",
        "['A',' ']",
        "[1,2]",
        "['A',str(2)]",
        "set()",
        "[]",
    ):
        with pytest.raises(q.Unresolved):
            q.visible("GSM-Q", arithmetic(bad))
    m = q.visible("GSM-Q", arithmetic())
    for key in (
        "",
        "set()",
        "{'A', 'D'}",
        "a",
        "A?",
        "[['A','C']]",
        "['A','B','C']",
        "['A', f()]",
    ):
        with pytest.raises(q.Unresolved):
            q.answers(m, key)
    with pytest.raises(q.Unresolved, match="unresolved-secondary"):
        q.answers(m, "A", "17")


def test_groups_link_transitive_problems_across_arithmetic_variants():
    g = q.Groups()
    for table, problem, i in [
        ("GSM-Q", "first", "1"),
        ("GSME-Q", "first", "2"),
        ("GSM-Q", "second", "2"),
        ("GSM-Q", "third", "3"),
        ("Logic-Q", "first", None),
    ]:
        g.add(table, (problem,), i)
    assert [g.find(i) for i in range(5)] == [0, 0, 0, 3, 4]
    with pytest.raises(q.Unresolved):
        g.add("GSM-Q", ("fourth",), "")
    assert len(g.parent) == 5


def sample(*rows):
    f = io.StringIO()
    csv.writer(f).writerows(rows)
    f.seek(0)
    return f


def test_key_changes_never_change_blind_digest():
    head = [
        "Question ID",
        "GT Question",
        "solution",
        "Rewritten Problem Answer",
        "Rewritten Problem",
        "Possible Questions",
    ]
    row = ["1", "A", "secret", "", "task", "['A','B','C']"]

    def audit(rows):
        return q.inspect_table("GSM-Q", sample(*rows), q.Groups(), lambda: None)

    a = audit([head, row])
    b = audit([head, ["2", "B", "other", *row[3:]]])
    assert a["visible"] == b["visible"] and a["answers"] != b["answers"]
    assert a == audit([head[::-1], row[::-1]])
    for rows in [[head + ["GT Question"], row + ["B"]], [head, row[:-1]]]:
        with pytest.raises(ValueError):
            audit(rows)
    c = audit(
        [
            head,
            row,
            row[:3] + ["D"] + row[4:],
            row[:-1] + ["['A','A']"],
            row[:3] + ["C"] + row[4:],
        ]
    )
    assert c["counts"] == {
        "linked": 2,
        "input-ambiguous-menu": 1,
        "key-unresolved-secondary": 1,
    }
    assert c["multiple"] == 1 and c["rows"] == 4


def test_staged_shapes_exclusions_and_totals(monkeypatch, tmp_path):
    files = {}
    for table, names in q.VISIBLE.items():
        if table in q.ARITH:
            header = [*names, "GT Question", "Rewritten Problem Answer", "Question ID"]
            row = ["private question", "['B','A','C']", "B", "A", "1"]
        else:
            header = [*names, "gt_qs"]
            row = ["private question"] * (len(names) - 1) + ["{'A','B','C'}", "['A']"]
        path = tmp_path / (table + ".csv")
        path.write_bytes(sample(header, row).read().encode("utf-8"))
        files["raw/" + path.name] = path
    p = plan()

    def staged(slot, ref):
        assert slot == "B4" and ref == p["quest"]
        return files

    monkeypatch.setattr(q.archive, "staged", staged)
    monkeypatch.setattr(q, "ROWS", dict.fromkeys(q.ROWS, 1))
    guards = []
    r = q.run(p, [q.UNIT], lambda: guards.append(True))
    assert r["groups"] == 3 and all(
        t["counts"] == {"linked": 1} for t in r["tables"].values()
    )
    assert not any(r[k] for k in ("eligible", "primary", "scored"))
    assert "private question" not in json.dumps(r) and len(guards) >= 6
    q.ROWS["GSM-Q"] = 2
    with pytest.raises(ValueError, match="row count"):
        q.run(p, [q.UNIT], lambda: None)
    files["extra.csv"] = tmp_path
    with pytest.raises(ValueError, match="inventory"):
        q.run(p, [q.UNIT], lambda: None)
