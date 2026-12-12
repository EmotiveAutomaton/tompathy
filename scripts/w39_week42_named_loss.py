"""TP163's plain-feature comparisons for TP102c's original need-matched named-loss groups."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_anxiety_loss import named, outside_tags, standardized
from w39_rosters import OLD
from w39_selected_field import GATE, roster
from w39_week42_cards import agreement_stats, old_panels
from w39_week42_contrasts import adjust
from w39_week42_lead import answer_panel
from w39_week42_parent_pairs import signed

PARENTS = {
    "events": "18d1369458c452045354a11d41772b7c4cd4eaac061aa58c14a3b3c35fe207ef",
    "chat": "df2de13ae3fb2e5bf462a37e3612c71446c23d3ae30e6bdba579f171f06fc324",
}


def adjusted_contrast(y, plain, people, need, anxious, mark, parent):
    """The held-out adjustment is fitted within the two groups of the parent's contrast."""
    eligible = anxious & (need >= 0) & np.isin(mark, (0, 1))
    left, right = eligible & (mark == 1), eligible & (mark == 0)
    adjusted = np.full(len(y), np.nan)
    adjusted[eligible], _ = adjust(
        y[eligible], plain[eligible], left[eligible], people[eligible], parent=parent
    )
    return left, right, adjusted


def intake(week, source, *, with_direction=False):
    panel = {"events": "envent", "chat": "ed"}[source]
    carry = week / "copies/carry"
    manifest = lane.read(carry / "manifest.json")
    files = [panel + "-ids.npy", panel + "-mark.npz"]
    if source == "chat":
        files.append(panel + "-loss.npz")
    for name in files:
        require_pin(carry / name, manifest["files"][name])
    ids = np.load(carry / files[0], allow_pickle=False)
    with np.load(carry / files[1], allow_pickle=False) as d:
        channel = manifest["source"]["panels"][panel]["channels"].index("SADNESS")
        head = outside_tags(d["channels"][[channel]], d["tags"])
        vectors = d["x"]
        y = standardized(vectors @ head.T)[:, 0]
        people, b_need = d["writer"], d["mark"][:, 0]
    refs = {"carry": lane.pin(carry / "manifest.json")}

    def copy_arrays(label):
        meta = week / "copies" / (label + ".json")
        rec = lane.read(meta)
        p = meta.parent / rec["file"]
        require_pin(p, rec["pin"])
        refs[label] = lane.pin(meta)
        return rec, np.load(p, allow_pickle=False)

    _, data = copy_arrays("key-timing")
    with data:
        if not np.array_equal(ids, data[panel + "Ids"]):
            raise ValueError("W marks differ from the parent roster")
        w_need = data[panel + "WNeed"][:, 0]
    records = roster(week, panel)
    texts = {r["id"]: len(r["text"].split()) for r in records}
    if set(texts) != set(ids) or min(texts.values()) < 1:
        raise ValueError("Missing original text for the length comparator")
    refs["textManifest"] = lane.pin(week.parent / OLD / "inputs/inputs.json")
    rel = None
    if source == "events":
        meta, targets = copy_arrays("event-targets")
        with targets:
            anxious_rating = dict(
                zip(
                    targets["id"],
                    targets["values"][:, meta["targets"].index("anxious")],
                    strict=True,
                )
            )
        if set(anxious_rating) != set(ids):
            raise ValueError("The original anxiety ratings have different keys")
        anxious = np.array([anxious_rating[k] >= 6 for k in ids])
        who, keys, b, w, refs["appraisals"] = old_panels(week, "events")
        if set(keys) != set(ids):
            raise ValueError("Recalled event panels do not match")
        by_id = dict(zip(keys, signed(b), strict=True))
        by_person = dict(zip(ids, people, strict=True))
        mapped_people = [by_person[k] for k in keys]
        if len(set(zip(who, mapped_people, strict=True))) != len(set(who)) or len(
            set(people)
        ) != len(set(who)):
            raise ValueError("The two event archives have different writer partitions")
        rel = agreement_stats(who, b, w)
    else:
        labels = manifest["source"]["TP84"]["outcomes"]["panels"][panel]["words"]
        with np.load(carry / files[2], allow_pickle=False) as loss:
            anxious = np.isin(
                np.asarray(labels)[loss["word"]], ("anxious", "apprehensive")
            )
        answers, refs["appraisals"] = answer_panel(week, "G55", 24850)
        if list(answers) != [r["id"] for r in records]:
            raise ValueError("G55 and the parent chat roster differ")
        by_id = dict(
            zip(answers, signed(np.asarray(list(answers.values()), float)), strict=True)
        )
    plain = np.column_stack((np.log([texts[k] for k in ids]), [by_id[k] for k in ids]))
    need = {"B": b_need, "W": w_need}
    marks = {}
    require_pin(week / "cards/TP101/gate/gate.json", GATE)
    refs["fieldGate"] = GATE
    for role, job in (("B", "Q42"), ("W", "G19")):
        marks[role] = named(week, panel, job, role, ids)
        refs[job] = lane.pin(week / "jobs" / job / panel / "done.json")
    panel_inputs = y, people, anxious, need, marks, plain, refs, rel
    return (panel_inputs, vectors, head) if with_direction else panel_inputs


def measure(week, unit, check):
    import op_cell_contrast as op

    source = unit.removeprefix("TP163-TP102c-")
    path = week / "cards" / ("TP102c-" + source) / "result.json"
    require_pin(path, PARENTS[source])
    parent = lane.read(path)
    test = lane.read(week / "week41/selftests/cell_contrast.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("The contrast selftest failed")
    check()
    y, people, anxious, need, marks, plain, pins, rel = intake(week, source)
    pins.update(parent=PARENTS[source], operator=test["sha256"])
    counts = parent["counts"]
    if (len(y), len(set(people)), int(anxious.sum())) != (
        counts["texts"],
        counts["writers"],
        counts["anxious"],
    ):
        raise ValueError("Parent text, writer or anxiety census differs")
    comparisons = {}
    for role in ("B", "W"):
        left, right, adjusted = adjusted_contrast(
            y, plain, people, need[role], anxious, marks[role], "TP102c-" + source
        )
        prior = parent["tables"][role + "/named-loss/SADNESS"]["result"]
        forms = {}
        for name, values in (
            ("original", y),
            ("length", plain[:, 0]),
            ("pleasantness", plain[:, 1]),
            ("adjusted", adjusted),
        ):
            check()
            path = week / "cards" / unit / (role + "-" + name + ".json")
            binding = {"pins": pins, "reader": role, "form": name}
            if path.exists():
                saved = lane.read(path)
                if saved["binding"] != binding:
                    raise ValueError("Saved named-loss form has different inputs")
                forms[name] = saved["result"]
            else:
                forms[name] = op.run(
                    values, left, right, need[role], people, B=2000, seed=23
                )
                lane.write(path, {"binding": binding, "result": forms[name]})
        if any(
            forms["original"][k] != prior[k]
            for k in ("n_a", "n_b", "n_clusters", "n_strata_used")
        ):
            raise ValueError("The parent's matched groups differ")
        corr = []
        for values in plain.T:
            mask = (left | right) & np.isfinite(values)
            corr.append(float(np.corrcoef(values[mask], left[mask])[0, 1]))
        comparisons[role] = {
            "forms": forms,
            "priorContrast": prior["strat"],
            "replayMatches": bool(
                np.isclose(
                    forms["original"]["strat"], prior["strat"], rtol=0, atol=1e-10
                )
            ),
            "plainGroupCorrelations": corr,
        }
    return {
        "unit": unit,
        "pins": pins,
        "texts": len(y),
        "writers": len(set(people)),
        "anxious": int(anxious.sum()),
        "comparisons": comparisons,
        "pairedAgreement": rel,
        "limit": "The channel and loss marks read the same narrative. Writer-disjoint adjustment can leave confounding when pleasantness is measured with error. The source-specific definition of anxiety and the original need strata are retained. This is a descriptive contrast.",
    }
