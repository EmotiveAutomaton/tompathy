"""Widening the feature set may change discrimination or just confidence."""

import numpy as np
import word_table_lane as lane
from r45_fixed_confidence import compare, fixture

HOST = "B"
UNIT = "TP258-ext-menu-confidence"
PARENT = "254e5c9d1474ca06edb0423df6a866f752d8ca110e1e5a05b798dda1861d5d1d"
NEEDS = ("TP258-ext-menus",)


def run(w, root, check):
    controls = fixture()
    f = root / "results" / (NEEDS[0] + ".json")
    assert lane.pin(f) == PARENT
    parent = lane.read(f)["result"]
    src = root / NEEDS[0] / "held.npz"
    assert lane.pin(src) == parent["heldPin"]
    with np.load(src, allow_pickle=False) as a:
        logits, y = a["logits"], a["targets"]
        assert set(a["folds"]) == set(range(5)) and logits.shape == (350, 2)
    assert parent["clusters"] == len(y) == 350 and parent["raters"] == 700
    table, draws = compare(
        logits, y, ["simple", "augmented"], "simple", np.zeros(len(y)), UNIT, check
    )
    assert abs(table["augmented_gain"][0] - parent["performance"]["gain"]) < 1.0e-11
    d = root / UNIT
    d.mkdir(exist_ok=True)
    f = d / "draws.npz"
    if not f.exists():
        tmp = d / "draws.part"
        with tmp.open("xb") as stream:
            np.savez(stream, draws=draws, keys=np.asarray(list(table)))
        tmp.replace(f)
    with np.load(f, allow_pickle=False) as a:
        assert np.array_equal(draws, a["draws"]) and list(a["keys"]) == list(table)
    return {
        "eligible": True,
        "parent": PARENT,
        "held": parent["heldPin"],
        "controls": controls,
        "clusters": 350,
        "raters": 700,
        "performance": table,
        "draws": 2000,
        "pin": lane.pin(f),
    }
