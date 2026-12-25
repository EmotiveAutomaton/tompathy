"""Offline schema and coverage check for the separately cleared SOTOPIA-hard projection.

No raw episodes, histories, persona attributes, free text or outcomes are accepted.
The archive keeps the ordered two-role mapping and supplies only opaque keys.
This pure function cannot release a dataset or turn model ratings into human labels.
"""

from collections import Counter

SPEC = {"scenario_key", "ordered_pair_key"}
OBS = SPEC | {"episode_key"}


def inspect_projection(roster, episodes):
    def key(row, fields):
        if set(row) != fields or any(
            not isinstance(v, str) or not v.strip() for v in row.values()
        ):
            raise ValueError("Projection schema")
        return row["scenario_key"], row["ordered_pair_key"]

    pairs = [key(r, SPEC) for r in roster]
    if (
        len(pairs) != 70
        or len(set(pairs)) != 70
        or sorted(Counter(k for k, _ in pairs).values()) != [5] * 14
    ):
        raise ValueError(
            "Expected the exact hard set and five distinct ordered roles per scenario"
        )
    support = dict.fromkeys(pairs, 0)
    unique = set()
    missed = 0
    for row in episodes:
        k = key(row, OBS)
        if row["episode_key"] in unique:
            raise ValueError("Repeated episode")
        unique.add(row["episode_key"])
        if k in support:
            support[k] += 1
        else:
            missed += 1
    hits = sum(bool(n) for n in support.values())
    return {
        "matched": hits,
        "missing": 70 - hits,
        "extra": missed,
        "matchedEpisodes": sum(support.values()),
        "complete": hits == 70,
        "release": False,
    }


def fixture():
    spec = [
        {"scenario_key": str(s), "ordered_pair_key": str(k) + "-r"}
        for s in range(14)
        for k in range(5)
    ]
    rows = [{**r, "episode_key": str(i)} for i, r in enumerate(spec)]
    full = inspect_projection(spec, rows)
    assert full["complete"] and not full["release"]
    swapped = [*rows[:-1], {**rows[-1], "ordered_pair_key": "r-4"}]
    assert inspect_projection(spec, swapped)["missing"] == 1
    for invalid in (rows + rows[:1], [{**rows[0], "extra_field": "unexpected"}]):
        try:
            inspect_projection(spec, invalid)
        except ValueError:
            continue
        raise AssertionError("Projection guard")
    return full
