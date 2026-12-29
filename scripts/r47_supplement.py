"""Pre-score source reconciliation, then the original constructed controls."""

import hashlib

import r47_inquiry as inquiry
import r47_open
import word_table_lane as lane
from r46_archive import staged
from r47_consistency import simulation_bank


def scale(root, parent, check):
    result = lane.read(parent)["result"]
    if "worlds" not in result:
        return {"held": "No simulations", "parent": lane.pin(parent)}
    out = {}
    for name in ("ten", "fifteen"):
        rows = []
        bank = hashlib.sha256()
        for i in range(200):
            f = root / "rater-controls" / f"{name}-{i:03}.json"
            row = lane.read(f)
            assert row["i"] == i and row["world"] == name
            rows.append(row["row"])
            bank.update(lane.pin(f).encode())
            if i % 25 == 0:
                check()
        assert bank.hexdigest() == result["worlds"][name]["pin"]
        out[name] = {
            "panels": len(rows),
            "changed": sum(r["changed"] for r in rows),
            "people": sum(r["changedMembers"] for r in rows),
            "maxShift": max(r["modeDelta"] for r in rows),
            "retainedNoise": sum(r["retainedNoise"] for r in rows),
        }
    return {"matched": out, "parent": lane.pin(parent)}


def compute(root, plan, unit, check):
    def prior(u):
        return lane.read(root / "results" / (u + ".json"))["result"]

    if unit == "TP275-panels":
        from r47_prism import run

        return run(root, plan, check)
    if unit == "TP279-blind":
        from r47_survey import run

        return run(root, plan, check)
    if unit == "TP279-deep":
        from r47_inquiry_deep import run

        return run(root, plan, check)
    if unit == "TP279-quest":
        from r47_questions import run

        return run(root, plan, check)
    if unit == "TP275-deep":
        from r47_rater_deep import expand

        return expand(root, plan, check)
    if unit == "TP279-cal":
        from r47_clarify import control, support

        calibration = control(root, plan, check)
        return {"control": calibration, "support": support(plan, check)}

    if unit == "TP279-bind":
        old = prior(unit)
        assert not old["scored"] and not old["quest"]["eligible"]
        v = inquiry.quest(staged("B4", plan["open"]["B4"]), check)
        for k in ("Planning-Q", "Logic-Q"):
            for key in ("inputs", "keys", "groups", "pass"):
                assert v["tables"][k][key] == old["quest"]["tables"][k][key]
        return {"quest": v, "first": plan["parents"][unit], "scored": False}
    if unit == "TP275-cal":
        binding = prior("TP275-bind")
        comparison = prior(unit)
        assert "held" in comparison and "worlds" not in comparison
        audit = r47_open.reconcile(binding, check)
        assert all(audit[k] == v for k, v in comparison["censusAudit"].items())
        # Different universes. The full release includes a repeated singleton.
        # No human fit on this path, irrespective of the census.
        if not (
            audit["conflictFree"] == 49588
            and audit["allRepeatedCells"] == 22
            and audit["menus"] == 2928
            and audit["raters"] == 2877
            and all(binding["panels"][k]["matches"] for k in ("prism", "dices"))
        ):
            return {"held": "Population census incomplete", "audit": audit}
        return {
            **simulation_bank(root, check),
            "census": audit,
            "first": plan["parents"][unit],
            "humanTestOpened": False,
        }
    if unit == "TP275-ext-scale":
        return scale(
            root, root / plan["block"] / "components" / "TP275-cal.json", check
        )
    raise ValueError("Unknown supplemental unit")
