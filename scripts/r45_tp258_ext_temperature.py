"""W-only paired confidence check on the held forum forecasts."""

import numpy as np
import word_table_lane as lane
from r45_fixed_confidence import compare, fixture
from r45_tp251 import save

HOST = "W"
UNIT = "TP258-ext-temperature"
NEEDS = ("TP258-ext-awry",)


def run(w, root, check):
    controls = fixture()
    f = root / "results" / (NEEDS[0] + ".json")
    old = lane.read(root / "dec23a-w22-audit.json")
    parent = lane.read(f)["result"]
    assert lane.pin(f) == old["units"][NEEDS[0]]["source"]
    src = root / NEEDS[0] / "held.npz"
    assert lane.pin(src) == parent["heldPin"] == old["held"]
    names = parent["arms"]
    table = {}
    reps = {}
    with np.load(src, allow_pickle=False) as a:
        for direction, n in (("wikiToCmv", 2568), ("cmvToWiki", 1714)):
            z, y = a[direction + "logits"], a[direction + "labels"]
            parts = a["partition"] if direction == "wikiToCmv" else np.zeros(n)
            assert z.shape == (n, 5) and len(parts) == len(y) == n
            results, draws = compare(
                z, y, names, "plain", parts, UNIT + ":" + direction, check
            )
            raw = parent["directions"][direction]["performance"]
            for k in names:
                assert (
                    abs(results[k + "_gain"][0] - (raw[k][1] - raw["plain"][1]))
                    < 1.0e-11
                )
            table[direction] = results
            reps[direction] = draws
    d = root / UNIT
    d.mkdir(exist_ok=True)
    path = d / "draws.npz"
    save(path, **reps, keys=np.asarray(list(table["wikiToCmv"])))
    return {
        "eligible": True,
        "parent": lane.pin(f),
        "held": old["held"],
        "controls": controls,
        "performance": table,
        "draws": 2000,
        "pin": lane.pin(path),
    }
