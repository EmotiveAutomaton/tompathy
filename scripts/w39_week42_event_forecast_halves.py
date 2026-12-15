"""Repeat eligible primary forecast findings on the two registered writer halves."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week41_topics import event_panel
from w39_week42_blocks import event_writer_halves, writer_halves
from w39_week42_cards import qualified
from w39_week42_forecasts import source_data
from w39_week42_lead import claim_word

PARENTS = {
    "TP168-TP160-support": "fcf9b234b1bf4acc57ef762bba301fa40c8508b21895a4140c1a67da4a03e4fe",
    "TP168-TP160-waves": "140e541f23576e68028d1bf47adbcb688baf82d2d1de3df93b4957ea5e031a60",
    "TP168-TP160-forum": "cb966dd7836ad0147e59e2ef1363653f06bc697520162e31f6550ae4a47aaf69",
    "TP168-TP160-coso": "9ebb62c232662d5e322b55155d10ab6c9cb13f99d57e1d88b8d4efc676e89344",
    "TP168-TP160-negotiation": "14fd39a976f3dd98acfbf737081a27a3379c13555407098651dec513f3866360",
    "TP168-TP160-events": "6bf72281532e98a395866704be4cf8b38978cba4644ffac1b0927069e60a1ab7",
    "TP168-TP160-talk-early": "1bae09948497d54c4ae0ba95bc8b3d27f8f4460741f430521074f9569ea0144e",
    "TP168-TP160-talk": "24a2b5e9479630fa766e987d5a234127ecc6d3826ec920ff327f56fedb3a2368",
}


def talk_halves(first, rest, writer_count):
    keys, counts = np.unique([r["writer"] for r in first], return_counts=True)
    all_keys, groups = np.unique([r["writer"] for r in first + rest], return_inverse=True)
    if len(keys) != writer_count or not np.all(counts == 20) or not np.array_equal(keys, all_keys):
        raise ValueError("The 20-message calibration groups differ from the full speaker roster")
    return writer_halves(keys.tolist()), groups


def run(week, unit, check):
    name = unit.removeprefix("TP168-")
    source = name.removeprefix("TP160-")
    path = week / "cards" / name / "result.json"
    require_pin(path, PARENTS[unit])
    parent = lane.read(path)
    op = qualified(week, "lead")
    historical = source in ("support", "waves")
    if historical:
        from w39_rosters import staged
        from w39_source import SUPPORT, WAVES

        records = staged(week, SUPPORT if source == "support" else WAVES)
        keys, who = np.unique([r["writer"] for r in records], return_inverse=True)
        y, folds, plain, names, panels, main, pins = source_data(week, source, check)
        if len(keys) != len(y):
            raise ValueError("Historical writer order differs from the forecast population")
        eligible = np.isfinite(plain[:, 1]) if source == "waves" else np.ones(len(keys), dtype=bool)
        if int(eligible.sum()) != parent["writers"] or np.isfinite(y[eligible]).sum(axis=0).tolist() != parent["counts"]:
            raise ValueError("Historical overlap differs from the parent")
        halves = np.full(len(keys), -1)
        halves[eligible] = writer_halves(keys[eligible].tolist())
        source_binding = {"writerCount": parent["writers"]}
        method = "Split only the original eligible writers, retaining each writer's records and forecast fold."
    elif source == "events":
        inputs = event_panel(week, check)
        y, folds, plain, names, panels, main, pins = source_data(week, source, check, event_inputs=inputs)
        source_pin = lane.read(week / "copies/events.json")["pin"]
        who = inputs[1]
        halves = event_writer_halves(week, source_pin, who, inputs[5], len(y))
        source_binding = {"eventSource": source_pin}
        method = "The parent procedure reconstructs the held-out 16-topic plus need-tag forecasts and checks all 27 original correlations."
    elif source in ("forum", "coso"):
        if source == "forum":
            from w39_week42_rosters import forum
            records = forum(week, check)
        else:
            from w39_rosters import staged
            from w39_source import COSO
            records = [row for row in staged(week, COSO) if row["kind"] != "cookie"]
        keys, who = np.unique([r["writer"] for r in records], return_inverse=True)
        y, folds, plain, names, panels, main, pins = source_data(week, source, check)
        if len(keys) != len(y):
            raise ValueError("Writer census differs from the forecast")
        halves = writer_halves(keys.tolist())
        source_binding = {"writerCount": len(keys)}
        method = "Split all original writers by the registered hash, preserving their full text histories and original forecast folds."
    elif source == "negotiation":
        from w39_week42_rosters import all_turns

        records = all_turns(week)
        who = np.array([int(row["writer"]) for row in records])
        y, folds, plain, names, panels, main, pins = source_data(week, source, check)
        if not np.array_equal(np.unique(who), np.arange(len(y))):
            raise ValueError("Negotiation role keys differ from the original forecast rows")
        halves = writer_halves([str(k) for k in range(len(y))])
        source_binding = {"turnRoster": lane.pin(week / "leg40/inputs/q62-turns.json")}
        method = "Split the original dialogue-role keys by the registered hash. The parent met its trails and adds rules. Global participant identities are unavailable."
    else:
        from w39_week42_rosters import talk

        inputs = talk(week, check)
        y, folds, plain, names, panels, main, pins = source_data(week, source, check, talk_inputs=inputs)
        halves, who = talk_halves(*inputs, len(y))
        source_binding = {"talkRoster": pins["roster"]}
        method = "The parent procedure reconstructs the held-out 32-topic plus need-tag administrator forecasts and checks the original correlation."
        if source == "talk-early":
            method += " Pleasantness covers 20 selected messages per speaker. The full-message comparison supersedes this provisional result."
        else:
            method += " Pleasantness covers all usable responses on the full Q80 and Q81 roster."
    family = source.removesuffix("-early")
    calibration = week / "cards" / parent["calibrationUnit"] / "result.json"
    pins["operator"] = lane.pin(week / "bundle42/ops/op_lead.py")
    checks = {"negotiation": ("trails", "adds"), "coso": ("adds",), "forum": ("trails",),
              "support": ("trails",), "waves": ("adds",)}.get(source, ())
    primary = parent["panels"][main]
    if historical:
        # Spark holds the measured parent. The numerical calibration was filed on the workstation.
        entry = None
        pins.update(readers=parent["readerAgreement"]["sourcePins"], simulation=lane.pin(week / "bundle42/pf_lead.py"))
        admitted = all(op.verdict(primary["results"]["registered"], k)["verdict"] == "met" for k in checks)
    else:
        pins["calibration"] = lane.pin(calibration)
        entry = lane.read(calibration)["sources"][family]
        admitted = parent["calibration"] == entry and (
            all(primary["verdicts"][k]["verdict"] == "met" for k in checks) if checks else primary["rule"]["forClaim"] == "kept"
        )
    if pins != parent["pins"] or main != parent["primary"] or not admitted:
        raise ValueError("The original eligible comparison and calibration are required")
    if names != parent["scoreNames"] or int((halves >= 0).sum()) != parent["writers"]:
        raise ValueError("Original score names or writer count changed")
    forecast, earlier = panels[main]
    for j, name in enumerate(names):
        valid = np.isfinite(y[:, j])
        if not np.isclose(
            op._spear(forecast[valid, j], y[valid, j]),
            earlier[name]["original"],
            atol=1e-10,
            rtol=0,
        ):
            raise ValueError(
                f"The original held-out forecast did not reproduce for {name}"
            )
    rows = {}
    rel = parent["panels"][main]["results"]["registered"]["rel_b"]
    for half in (0, 1):
        keep = halves == half
        cell = {}
        for form, features, reliability in (
            ("length", plain[:, :1], [1.0]),
            ("registered", plain, rel),
        ):
            check()
            out = week / "cards" / unit / f"half-{half}-{form}.json"
            binding = {
                "parent": PARENTS[unit],
                "half": half,
                "form": form,
                **source_binding,
                "panel": main,
                "pins": pins,
            }
            if out.exists():
                saved = lane.read(out)
                if saved["binding"] != binding:
                    raise ValueError("The saved half or its parent changed")
                cell[form] = saved["result"]
            else:
                cell[form] = op.run(
                    y[keep],
                    None,
                    features[keep],
                    folds=np.asarray(folds)[keep],
                    score_names=names,
                    reading_pred=forecast[keep],
                    rel_b=reliability,
                )
                lane.write(out, {"binding": binding, "result": cell[form]})
        rows[str(half)] = {
            "writers": int(keep.sum()),
            "texts": int(keep[who].sum()),
            "forms": cell,
            **({"rule": claim_word(op, cell["registered"], cell["length"], entry)} if entry is not None else {}),
            **({"parentVerdicts": {k: op.verdict(cell["registered"], k) for k in checks}}
               if checks else {}),
        }
    estimates = [
        x["forms"]["registered"]["mean"]["lead_corrected"]["est"] for x in rows.values()
    ]
    return {
        "unit": unit,
        "parentPin": PARENTS[unit],
        "primary": main,
        "pins": pins,
        **source_binding,
        "halves": rows,
        "oppositeCorrectedLeadSigns": estimates[0] * estimates[1] < 0,
        "method": method + " Each half keeps the original fold assignments and refits the plain comparison using its training writers." + (" The workstation holds the source calibration." if historical else " Both halves use the parent's calibration."),
        "provisionalFor": parent.get("provisionalFor"),
    }


def measure(week, unit, check):
    from w39_cpu import guarded_child

    out = week / "cards" / unit / "operator-result.json"
    cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(week), unit]
    if not out.exists() and guarded_child(cmd, check):
        raise RuntimeError("Forecast halves stopped before saving")
    saved = lane.read(out)
    if saved["unit"] != unit or saved["parentPin"] != PARENTS[unit]:
        raise ValueError("The saved writer halves belong to another forecast")
    return saved


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    week, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(week)
    lane.write(
        week / "cards" / unit / "operator-result.json",
        run(week, unit, lambda: check(week, Path(os.environ["W39_BLOCK_DIR"]))),
    )
