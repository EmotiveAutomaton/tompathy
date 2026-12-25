"""Check SOTOPIA-hard's role linkage on W without scoring or publishing material."""

import json
import math
from collections import defaultdict

import word_table_lane as lane
from r45_archive25 import CHECKSUMS, SOT, projection
from r45_sotopia_scope import fixture, inspect_projection

HOST = "W"
NEEDS = ()


def run(w, root, check):
    fixture()
    src = projection(SOT, check)
    chosen = lane.read(src / "hard_roles.json")["selection"]
    mapping = defaultdict(set)
    for item in chosen:
        k = item["role_index"]
        assert k in (0, 1) and item["role"] == "AB"[k]
        mapping[item["environment"]].add((item["task"], item["role"]))
    assert len({x["task"] for x in chosen}) == len(chosen) == 20 and len(mapping) == 14
    with (src / "task_episode_join.jsonl").open("rb") as stream:
        links = [
            (j["task"], j["role"], j["environment"], j["combination"], j["episode"])
            for j in map(json.loads, stream)
        ]
    expected = set(links)
    assert len(expected) == len(links) == len({(x[0], x[-1]) for x in links}) == 1600
    pairs = sorted({(t[2], t[3]) for t in expected})
    roster = [{"scenario_key": e, "ordered_pair_key": c} for e, c in pairs]
    support = set()
    episodes = []
    bounds = lane.read(src.parent / "SCHEMA.json")["fields"]["hard_panel.jsonl"][
        "component_bounds"
    ]
    assert len(bounds) == 7 and "goal" in bounds
    expanded = set()
    with (src / "hard_panel.jsonl").open("rb") as stream:
        for i, row in enumerate(map(json.loads, stream)):
            if not i % 50:
                check()
            e, c, u = row["environment"], row["combination"], row["episode"]
            episodes.append(
                {"scenario_key": e, "ordered_pair_key": c, "episode_key": u}
            )
            support.add((e, c, row["condition"]))
            for task, side in mapping[e]:
                expanded.add((task, side, e, c, u))
                values = row["scores_" + side]
                assert set(values) == set(bounds)
                assert all(
                    math.isfinite(values[key]) and lo <= values[key] <= hi
                    for key, (lo, hi) in bounds.items()
                )
    assert expanded == expected
    cover = inspect_projection(roster, episodes)
    assert cover["complete"] and cover["matchedEpisodes"] == 1120 and not cover["extra"]
    assert len(support) == 699 and len({a[-1] for a in support}) == 10
    return {
        "eligible": True,
        "scope": "W intake only",
        "projection": CHECKSUMS[SOT][1],
        "exactRoleJoin": True,
        "taskCount": len(chosen),
        "links": len(expected),
        "environmentCount": len(mapping),
        "verifiedFields": len(bounds),
        "observedCells": len(support),
        "possibleCells": 700,
        "coverage": cover,
    }
