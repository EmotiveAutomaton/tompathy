"""The CoSoWELL social reading and its original signed comparisons with three survey outcomes."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import spearmanr
from w39_episodes import GROUPS, group_scores
from w39_social import SCORES, marked, means, survey
from w39_source import COSO
from w39_waves import frozen
from w39_week42_cards import qualified
from w39_week42_lead import claim_word
from w39_week42_loss_bands import band_row
from w39_week42_seasons import seasonal_plain

PARENT = "78565ff121a346aa9aba07d2af5dc5e1a5ef660e6b30e0f6a1dff5fe3ff11909"


def fit(week, name, check):
    path = week / "cards/TP97a/result.json"
    require_pin(path, PARENT)
    old = lane.read(path)
    pins = {"parent": PARENT}
    if name.startswith("TP164"):
        table = {}
        for label in SCORES:
            cell = old["tables"]["frozen/" + label]["result"]["pairs"][0]
            if cell["n_rot"] != 200:
                raise ValueError("The original joint 200-direction band is absent")
            table[label] = {**band_row(cell["own"], cell["band_lo"], cell["band_hi"]), "writers": cell["n"]}
        return {"unit": name, "pins": pins, "bands": table, "rotations": 200,
                "counts": old["counts"], "limit": old["limit"],
                "method": "The original source receipt already contains 200 jointly rotated directions for each of the three registered frozen-reading correlations. Report those exact bands on their own matched writer samples."}
    rows, d = frozen(week, COSO, ("tagLogits",), check)
    people, group = np.unique([r["writer"] for r in rows], return_inverse=True)
    personal = np.array([r["kind"] != "cookie" for r in rows])
    y, census = survey(week, rows, people)
    if census["matchedPeople"] != 1264 or len(rows) != 11775 or personal.sum() != 8832:
        raise ValueError("CoSoWELL original source census differs")
    readings = {"frozen": means(group_scores(d["tagLogits"])[personal, GROUPS.index("Belonging")], group[personal], len(people))}
    selected = [row for row, keep in zip(rows, personal, strict=True) if keep]
    for job, role in (("Q39", "B"), ("G18", "W")):
        readings[role] = means(marked(week, job, role, selected), group[personal], len(people))
        pins[job] = lane.pin(week / "jobs" / job / COSO / "done.json")
    columns, bound = seasonal_plain(week, rows)
    plain = np.column_stack([means(z[personal], group[personal], len(people)) for z in columns.T])
    cal_path = week / "cards/TP160-cal-coso/result.json"
    cal = lane.read(cal_path)["sources"]["coso"]
    if bound["G50"] != cal["sourcePins"]["G50"]:
        raise ValueError("CoSoWELL sample uses another first-reader panel")
    pins.update(bound, calibration=lane.pin(cal_path), operator=lane.pin(week / "bundle42/ops/op_lead.py"),
                frozen=lane.pin(week / "jobs/Q37" / COSO / "done.json"))
    op = qualified(week, "lead")
    agreement = cal["agreement"]
    if agreement["writers"] < 100 or not 0 < agreement["writerPearson"] <= 1:
        raise ValueError("The calibrated CoSoWELL agreement is unavailable")
    if name == "TP168-TP163-TP97a":
        from w39_week42_blocks import writer_halves
        parent_path = week / "cards/TP163-TP97a/result.json"
        require_pin(parent_path, "10ae32b40b85e9b90e5dee6ec9ef7220d909c34a9ac054c754d7c55ef253b99c")
        parent = lane.read(parent_path)
        if pins != parent["pins"]:
            raise ValueError("Parent inputs differ for the social halves")
        result = {}
        for label in ("contact", "network"):
            target = y[:, SCORES.index(label)]
            reading = readings["frozen"]
            keep = np.isfinite(target) & np.isfinite(reading)
            pair = parent["pairs"]["frozen-" + label]
            if pair["rule"]["forClaim"] != "kept" or keep.sum() != pair["writers"]:
                raise ValueError("The outcome lacks its original eligible comparison")
            halves = writer_halves(people[keep].tolist())
            for half in (0, 1):
                mask = keep.copy()
                mask[keep] = halves == half
                forms = {}
                for field, cols, rel in (("length", plain[:, :1], [1.]), ("signed", plain, [1., agreement["writerPearson"]])):
                    check()
                    file = week / "cards" / name / f"{label}-{half}-{field}.json"
                    binding = {"parent": lane.pin(parent_path), "pins": pins, "outcome": label, "half": half, "form": field}
                    if file.exists():
                        data = lane.read(file)
                        if data["binding"] != binding:
                            raise ValueError("Social half source changed")
                    else:
                        data = {"binding": binding, "result": op.run(target[mask], reading[mask], cols[mask], group=people[mask], rel_b=rel, score_names=[label])}
                        lane.write(file, data)
                    forms[field] = data["result"]
                result[f"{label}-{half}"] = {"writers": int(mask.sum()), "forms": forms, "rule": claim_word(op, forms["signed"], forms["length"], cal)}
        return {"unit": name, "pins": pins, "parentPin": lane.pin(parent_path), "halves": result, "limit": old["limit"],
                "method": "Split the original eligible writers for each outcome by the registered hash and repeat the same comparisons and calibration."}
    pairs = {}
    for role, reading in readings.items():
        for j, label in enumerate(SCORES):
            key = role + "-" + label
            keep = np.isfinite(reading) & np.isfinite(y[:, j])
            target, x = y[keep, j], reading[keep]
            expected = old["tables"][role + "/" + label]["result"]["pairs"][0]
            if int(keep.sum()) != expected["n"]:
                raise ValueError("Social survey denominator differs")
            observed = float(spearmanr(x, target).statistic)
            replay = {"parent": expected["own"], "reproduced": observed,
                      "matches": bool(np.isclose(expected["own"], observed, rtol=0, atol=1e-8))}
            forms = {}
            for form, features, rel in (("length", plain[:, :1], [1.]), ("signed", plain, [1., agreement["writerPearson"]])):
                check()
                p = week / "cards" / name / (key + "-" + form + ".json")
                binding = {"pins": pins, "pair": key, "form": form}
                if p.exists():
                    rec = lane.read(p)
                    if rec["binding"] != binding:
                        raise ValueError("Social measures checkpoint has different sources")
                    result = rec["result"]
                else:
                    result = op.run(target, x, features[keep], group=people[keep], rel_b=rel, score_names=[label])
                    lane.write(p, {"binding": binding, "result": result})
                forms[form] = result
            decision = claim_word(op, forms["signed"], forms["length"], cal)
            pairs[key] = {"role": "primary" if role == "frozen" else "descriptive", "writers": int(keep.sum()),
                          "replay": replay, "forms": forms, "rule": decision}
    return {"unit": name, "pins": pins, "pairs": pairs, "counts": census, "agreement": agreement,
            "texts": len(rows), "personalTexts": int(personal.sum()), "limit": old["limit"],
            "method": "The social-content reading and plain features average the same personal narratives for each writer. The picture descriptions enter the parent's normalization of the tag heads only. The comparison retains the parent's matched survey composites; the B and W need marks are descriptive."}


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
        raise RuntimeError("CoSoWELL comparison stopped before its aggregate")
    data = lane.read(out)
    if data["unit"] != name or data["pins"]["parent"] != PARENT:
        raise ValueError("Unexpected social reading parent")
    return data


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(wk / "cards" / name / "operator-result.json",
               fit(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
