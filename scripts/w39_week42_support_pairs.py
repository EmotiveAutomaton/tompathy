"""Need-support predictions and reassignment control on the five original study groups."""

import json
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.stats import rankdata, spearmanr
from w39_episodes import GROUPS, group_scores, number
from w39_leg40_topics import source_panel
from w39_source import SUPPORT
from w39_week42_cards import agreement_stats, old_panels, qualified
from w39_week42_event_shuffles import OPERATOR_PIN, donors
from w39_week42_parent_pairs import signed
from w39_week42_wave_pairs import crossfit_wave_adjustment

PARENTS = {
    "TP92a": "2117a3013937f9606a8d3fbd43e58d64ad8c5b0e61b4694abae70d23197ef23a",
    "TP92b": "dc17c9dce5058a299a393946e736b98101744aec0db4fbd18acabad330d9ced7",
    "TP119-support": "8cd0dda2e28f466cd7f08656d1e3347c5b93c90fa5c2ab795c110833680790d2",
}
WRITER_FILE = "63ca4bfe15e7a0e94965a51d86c67bff3ad15e735cc8966dbf3bff05c30b3065"
PAIRS = [(0, 2), (1, 1)]


def marks(week, rows, parent):
    values = {}
    for role, job in (("B", "Q39"), ("W", "G18")):
        folder = week / "jobs" / job / SUPPORT
        require_pin(folder / "done.json", parent["sourcePins"][job])
        require_pin(folder / "rows.jsonl", lane.read(folder / "done.json")["rowsPin"])
        with (folder / "rows.jsonl").open(encoding="utf8") as stream:
            panel = []
            for row, saved in zip(rows, map(json.loads, stream), strict=True):
                if row["id"] != saved["id"]:
                    raise ValueError("Need marks are in a different order")
                fields = saved["values"][role + "-need"]
                panel.append([np.nan if fields is None else
                              {"gain": 1, "loss": -1, "neither": 0}[fields["change"]]
                              if fields["need"] == name else 0 for name in ("belonging", "competence")])
        values[role] = np.asarray(panel)
    return values


def balances(rows):
    def mean3(rec, letter, side):
        return np.mean([number(rec["measures"].get(letter + side + str(i))) for i in (1, 2, 3)])
    return np.array([[mean3(row, k, "s") - mean3(row, k, "f") for k in "acr"] for row in rows])


def partial_rank(x, y, study):
    ok = np.isfinite(x) & np.isfinite(y)
    residuals = []
    for arr in (x, y):
        ranks = rankdata(arr[ok])
        for level in np.unique(study[ok]):
            group = study[ok] == level
            ranks[group] -= ranks[group].mean()
        residuals.append(ranks)
    return float(np.corrcoef(*residuals)[0, 1])


def preparation(week, name, check):
    key = name.split("-", 1)[1]
    folder = week / "cards" / key
    require_pin(folder / "result.json", PARENTS[key])
    parent = lane.read(folder / "result.json")
    records, data, who, _, targets, fields, _ = source_panel(week, SUPPORT, check)
    people, ids, b, w, source_pins = old_panels(week, "support")
    if len(set(people)) != 1104 or ids.tolist() != [r["id"] for r in records] or people.tolist() != [r["writer"] for r in records]:
        raise ValueError("Each original support episode must match one writer and both appraisals")
    pins = {"parent": PARENTS[key], "frozen": lane.pin(week / "jobs/Q37" / SUPPORT / "done.json"),
            "source": lane.pin(week / "sources" / (SUPPORT + ".json")), "appraisal": source_pins}
    length = np.array([len(r["text"].split()) for r in records])
    if (length < 1).any():
        raise ValueError("Empty need-support episode")
    plain = np.column_stack((np.log(length), signed(b)))
    agreement = {"shape": 1104, "sourcePins": source_pins, "agreement": agreement_stats(people, b, w)}
    study = np.array([number(r["measures"].get("study")) for r in records])
    if set(study) != {1, 2, 3, 5, 6}:
        raise ValueError("Need-support study groups differ")
    target = balances(records)
    if not np.allclose(target[:, 1:], targets, equal_nan=True) or fields != ["competence", "relatedness"]:
        raise ValueError("Two independently prepared balances differ")
    readers = marks(week, records, parent) if key == "TP92b" else {}
    if readers:
        pins["marks"] = {k: parent["sourcePins"][k] for k in ("Q39", "G18")}
    if name.startswith("TP164"):
        return parent, readers, target, people, study, pins
    pairs = {}
    if key == "TP119-support":
        saved = folder / "writer-rows/both-k16-adjusted.json"
        require_pin(saved, WRITER_FILE)
        result = parent["tables"]["both-k16-adjusted"]["result"]
        d = lane.read(saved)
        order = np.argsort(who)
        if d["ids"] != list(range(1104)) or d["n_texts"] != [1] * 1104 or not np.array_equal(who[order], np.arange(1104)):
            raise ValueError("Saved topic residuals are not in original writer order")
        j, i = fields.index("relatedness"), result["reading_names"].index("acceptance")
        outcome = targets[order, j]
        expect = result["stage2"]["acceptance"]["relatedness"]
        pins["savedResiduals"] = WRITER_FILE
        for view in ("raw", "resid", "topic"):
            reading = np.asarray(d["pred"][j] if view == "topic" else d[view][i], float)
            replay = float(spearmanr(reading, outcome, nan_policy="omit").statistic)
            pairs[view] = (reading, outcome, expect[view], replay)
        folds = np.asarray(d["fold"], int)
        if set(folds) != set(range(5)):
            raise ValueError("Original topic folds differ")
        return pairs, plain[order], people[order], folds, None, agreement, pins
    if key == "TP92a":
        reading = group_scores(data["tagLogits"])[:, GROUPS.index("Belonging")]
        outcome = target[:, 2]
        pairs["acceptance-relatedness"] = (reading, outcome, parent["tables"]["balance"]["result"]["pairs"][0]["own"], partial_rank(reading, outcome, study))
    else:
        for role, mat in readers.items():
            old = parent["tables"][role + "/balance"]["result"]["pairs"]
            for label, (j, q), expected in zip(("acceptance-relatedness", "competence"), PAIRS, old, strict=True):
                pairs[role + "-" + label] = (mat[:, j], target[:, q], expected["own"], partial_rank(mat[:, j], target[:, q], study))
    folds_by_writer = np.empty(len(people), int)
    folds_by_writer[np.random.default_rng([0, 0]).permutation(len(people))] = np.arange(len(people)) % 5
    return pairs, plain, people, folds_by_writer[who], study, agreement, pins


def fit(week, name, check):
    op = qualified(week, "lead")
    pairs, plain, people, folds, study, agreement, pins = preparation(week, name, check)
    pins.update(operator=lane.pin(Path(op.__file__)), simulation=lane.pin(week / "bundle42/pf_lead.py"))
    reliability = agreement["agreement"]["textPearson"]
    output, replays = {}, {}
    for label, (x, y, old, obs) in pairs.items():
        replay = {"original": old, "reproduced": obs, "matches": bool(np.isclose(obs, old, atol=1e-8, rtol=0))}
        replays[label] = replay
        if label == "topic":
            continue
        ok = np.isfinite(x) & np.isfinite(y)
        a, b, c, d = [z[ok] for z in (x, y, *plain.T)]
        fold, writers = folds[ok], people[ok]
        if study is not None:
            a, b, c, d = [crossfit_wave_adjustment(z, study[ok], fold) for z in (a, b, c, d)]
        forms = {}
        for form, features, rel in (("length", c[:, None], [1.]), ("signed", np.column_stack((c, d)), [1., reliability])):
            check()
            p = week / "cards" / name / (label + "-" + form + ".json")
            binding = {"unit": name, "pins": pins, "pair": label, "form": form}
            if p.exists():
                z = lane.read(p)
                if z["binding"] != binding:
                    raise ValueError("Support checkpoint bindings differ")
                result = z["result"]
            else:
                result = op.run(b, a, features, folds=fold, group=writers, rel_b=rel, score_names=[label])
                lane.write(p, {"binding": binding, "result": result})
            forms[form] = result
        output[label] = {"registered": "signed", "replay": replay, "texts": int(ok.sum()), "writers": len(set(writers)), "forms": forms,
                         "role": "descriptive" if label.endswith("competence") else "primary"}
    return {"unit": name, "source": "support", "calibrationUnit": "TP163-cal", "sourceRows": 1104, "readerAgreement": agreement,
            "pairs": output, "replays": replays, "pins": pins, "studyAdjusted": study is not None,
            "limit": "Each writer supplied one recalled episode. The outcome is the writer's own rating. The 16-column calibration sets the margins for these one-column readings.",
            "method": "Where the original study adjusted for study group, the predictive comparison estimates the marginal rank scales and group means on other writers in each fold. The topic comparison instead reuses the original 16-topic residual and its five writer folds."}


def shuffled(week, name, check):
    import op_own_cross as op

    require_pin(Path(op.__file__), OPERATOR_PIN)
    parent, readers, target, people, study, pins = preparation(week, name, check)
    pins["operator"] = OPERATOR_PIN
    counts = {role + "-" + label: 0 for role in readers for label in ("acceptance", "competence")}
    cov = np.column_stack([study == g for g in np.unique(study)[1:]])
    for i in range(200):
        check()
        p = week / "cards" / name / f"draw-{i:03}.json"
        if p.exists():
            d = lane.read(p)
            if d["pins"] != pins or d["draw"] != i:
                raise ValueError("Support permutation bindings differ")
            words = d["words"]
        else:
            order = donors(np.zeros(len(people), int), i, unit=name)
            words = {}
            for role, values in readers.items():
                z = op.run(values[order], target, PAIRS, people, covariates=cov, B=2000, seed=23)
                for label, pair in zip(("acceptance", "competence"), PAIRS, strict=True):
                    words[role + "-" + label] = op.verdict(z, pair, "above")["verdict"]
            lane.write(p, {"draw": i, "pins": pins, "words": words})
        if words.keys() != counts.keys():
            raise ValueError("Missing reader or comparison in shuffle")
        for k, word in words.items():
            counts[k] += word == "met"
        lane.write(p.parent / "progress.json", {"at": lane.now(), "completeShuffles": i + 1, "totalShuffles": 200})
    return {"unit": name, "pins": pins, "writers": len(people), "draws": 200,
            "rows": {k: {"passed": n, "share": n / 200, "void": n > 20} for k, n in counts.items()},
            "original": {r: parent["tables"][r + "/balance"]["verdicts"] for r in readers},
            "method": "Both readers' acceptance and competence marks move together to another writer. The original study covariates, three balance columns, two contrasts, and 2,000 writer resamples are retained for each draw."}


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check):
        raise RuntimeError("The need-support comparison stopped before its aggregate")
    d = lane.read(out)
    if d["unit"] != name or d["pins"]["parent"] != PARENTS[name.split("-", 1)[1]]:
        raise ValueError("Need-support parent changed")
    return d


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, unit = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    run = shuffled if unit.startswith("TP164") else fit
    lane.write(wk / "cards" / unit / "operator-result.json",
               run(wk, unit, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))))
