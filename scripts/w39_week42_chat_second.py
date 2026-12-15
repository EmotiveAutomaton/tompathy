"""TP171's paired-reader repeat of the registered named-loss chat contrast."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_named_loss import adjusted_contrast, intake
from w39_week42_parent_pairs import signed
from w39_week42_q83_pairs import paired_source
from w39_week42_second import paired_controls

PRIMARY = "c8edc9635d3f855d1845da0e49a34466e287052c9dc9e9fb01ad0f6195b52614"


def measure(week, unit, check):
    import op_cell_contrast as op

    parent = week / "cards/TP163-TP102c-chat/result.json"
    require_pin(parent, PRIMARY)
    prior = lane.read(parent)
    require_pin(Path(op.__file__), prior["pins"]["operator"])
    check()
    y, people, anxious, needs, marks, plain, refs, _ = intake(week, "chat")
    if any(prior["pins"][k] != val for k, val in refs.items()):
        raise ValueError("Named-loss source files have changed")
    ids, first, second, pins = paired_source(week, "G55")
    design = np.load(week / "copies/carry/ed-ids.npy", allow_pickle=False)
    order = {key: i for i, key in enumerate(ids)}
    if len(set(design)) != len(ids) or set(design) != set(ids):
        raise ValueError("Chat design differs from the full paired roster")
    idx = [order[key] for key in design]
    if not np.array_equal(signed(first[idx]), plain[:, 1]):
        raise ValueError("The first-reader covariate does not reproduce")
    ratings, agreement, _ = paired_controls(first[idx], second[idx], people)
    pins["parent"] = PRIMARY
    panels = {}
    for reader, pleasant in ratings.items():
        controls = np.column_stack((plain[:, 0], pleasant))
        for label in ("B", "W"):
            left, right, adjusted = adjusted_contrast(
                y, controls, people, needs[label], anxious, marks[label], "TP102c-chat"
            )
            for form, values in (("pleasantness", pleasant), ("adjusted", adjusted)):
                check()
                key = f"{reader}-{label}-{form}"
                side = week / "cards" / unit / (key + ".json")
                binding = {"arm": key, "sources": pins}
                if not side.exists():
                    result = op.run(values, left, right, needs[label], people, B=2000, seed=23)
                    lane.write(side, {"binding": binding, "result": result})
                saved = lane.read(side)
                if saved["binding"] != binding:
                    raise ValueError("Saved named-loss comparison has different sources")
                panels[key] = saved["result"]
                original = prior["comparisons"][label]["forms"]["original"]
                if any(panels[key][k] != original[k] for k in ("n_a", "n_b", "n_clusters", "n_strata_used")):
                    raise ValueError("Named-loss grouping changed")
    return {"unit": unit, "pins": pins, "agreement": agreement, "panels": panels,
            "texts": len(y), "writers": len(set(people)), "anxious": int(anxious.sum()),
            "limit": "Length and original outcome contrasts are retained from the bound parent. This is a descriptive comparison of assigned labels and reader marks."}
