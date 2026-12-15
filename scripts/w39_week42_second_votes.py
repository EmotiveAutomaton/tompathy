"""TP179. Use Q90 and the original qualified finish field, with a separate descriptive contrast."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week42_battles import GATE_PIN
from w39_week42_topup_battles import FIRST
from w39_week42_topup_gpu import inputs
from w39_week42_topup_vote_cal import OPERATOR, margins
from w39_week42_votes import COVARIATES, outcomes, read_arm


def load(week, check):
    root = week / "week42/inputs/arena-second"
    job = week / "jobs/Q90"
    parent = week / "cards/TP179-draw/result.json"
    calibration = week / "cards/TP179-cal/result.json"
    gate = week / "jobs/Q84/first-20000.json"
    cal = lane.read(calibration)
    require_pin(root / "source.json", lane.read(parent)["drawPin"])
    source = lane.read(root / "source.json")
    done = lane.read(job / "done.json")
    previous = lane.read(gate)
    if (
        source["firstDrawPin"] != FIRST
        or source["battles"] != 20000
        or done["sourcePin"] != source["payloadPin"]
        or done["orderPin"] != source["orderPin"]
        or cal["pins"]["drawReceipt"] != lane.pin(parent)
        or cal["pins"]["drawManifest"] != lane.pin(root / "source.json")
        or cal["margins"] != margins(cal["rows"])
        or cal["battles"] != 20000
        or previous["gatePin"] != GATE_PIN
        or previous["answerFields"] != ["finished"]
        or previous["warmCovariate"]
        or previous["promptFields"] != ["wants_to_learn"]
    ):
        raise ValueError("Changed draw, calibration or first-draw gate")
    rows = inputs(
        root / "blind.jsonl", source["payloadPin"], 20000, ("prompt", "a", "b")
    )
    ids = [row["id"] for row in rows]
    if hash_ids(ids) != source["orderPin"]:
        raise ValueError("Changed second draw order")
    sides = [key + "-" + side for key in ids for side in ("a", "b")]

    def arm(kind, keys, field):
        check()
        return read_arm(job / ("B-" + kind), done["arms"][kind], keys, field)

    finish = arm("r42_finished", sides, "finished").reshape(-1, 2)
    back = arm("r43_asks_back", sides, "asks_back").reshape(-1, 2)
    learn = arm("r42_learn", ids, "wants_to_learn")
    pins = {
        "gate": GATE_PIN,
        "gateReference": lane.pin(gate),
        "operator": OPERATOR,
        "Q90": lane.pin(job / "done.json"),
        "draw": lane.pin(parent),
        "source": lane.pin(root / "source.json"),
        "calibration": lane.pin(calibration),
    }
    return finish, back, learn, *outcomes(rows, source, check), cal["margins"], pins


def contrast(finish, back, win, eligible):
    only_finish = (finish == 1) & (back == 0)
    only_back = (finish == 0) & (back == 1)
    left = eligible & only_finish[:, 0] & only_back[:, 1]
    right = eligible & only_finish[:, 1] & only_back[:, 0]
    n = int(left.sum() + right.sum())
    wins = int(win[left].sum() + (1 - win[right]).sum())
    return {"pairs": n, "finishWins": wins, "share": wins / n if n else None}


def share_bounds(finish, win, matched):
    """Sharp extremes on differing marks, treating every unobserved binary mark as free."""
    y = win[matched]
    marks = finish[matched]
    if (
        not np.isin(y, [0, 1]).all()
        or not np.isin(marks[~np.isnan(marks)], [0, 1]).all()
    ):
        raise ValueError("Nonbinary vote or mark in a matched contrast")
    winner = np.where(y == 1, marks[:, 0], marks[:, 1])
    loser = np.where(y == 1, marks[:, 1], marks[:, 0])
    missing = np.isnan(marks).any(axis=1)
    wins = int(((winner == 1) & (loser == 0)).sum())
    losses = int(((winner == 0) & (loser == 1)).sum())
    add_losses = int((missing & (winner != 1) & (loser != 0)).sum())
    add_wins = int((missing & (winner != 0) & (loser != 1)).sum())
    n = wins + losses
    if not n:
        raise ValueError("No observed contrast")
    return {
        "matchedBeforeMarks": len(y),
        "observedContrasts": n,
        "observedWins": wins,
        "observedShare": wins / n,
        "incomplete": int(missing.sum()),
        "possibleAddedLosses": add_losses,
        "possibleAddedWins": add_wins,
        "minimum": wins / (n + add_losses),
        "maximum": (wins + add_wins) / (n + add_wins),
    }


def missing_bounds(week, check):
    parent = week / "cards/TP179-fit/result.json"
    require_pin(
        parent, "1c5e18679c0c4029085bce6b9fd044499b0824faf08f807be9feb6c743450df6"
    )
    previous = lane.read(parent)
    finish, _, _, win, cov, lengths, _, pins = load(week, check)
    if pins != previous["pins"]:
        raise ValueError("Mismatched Arena parent")
    eligible = np.isfinite(win) & np.isfinite(cov).all((1, 2))
    matched = eligible & (np.abs(np.log(lengths[:, 0]) - np.log(lengths[:, 1])) < 0.10)
    result = share_bounds(finish, win, matched)
    panel = previous["tables"]["all"]
    old = panel["result"]["marks"][panel["field"]]
    share = 1 - old["matched"] if panel["field"] == "unfinished" else old["matched"]
    if (
        old["n_matched"] != result["observedContrasts"]
        or abs(share - result["observedShare"]) > 1e-12
    ):
        raise ValueError("Matched vote contrast failed to reproduce")
    return {
        "parentPin": lane.pin(parent),
        "pins": pins,
        "result": result,
        "role": "exploratory",
        "limit": "Fixed matched battles only. No population interval.",
    }


def classify(rule, beta, calibrated):
    if rule == "void" or beta is None:
        return "void"
    if min(0.187, calibrated) < beta <= max(0.187, calibrated):
        return "could not say"
    if rule == "met" and beta <= max(0.187, calibrated):
        return "below margin"
    return rule


def fit(week, name, check):
    import op_votes as op

    test = lane.read(week / "week41/selftests/votes.json")
    if not test["passed"] or test["sha256"] != OPERATOR:
        raise ValueError("Vote operator has no qualifying selftest")
    require_pin(Path(op.__file__), OPERATOR)
    finish, back, learn, win, cov, lengths, rates, pins = load(week, check)
    complete = np.isfinite(win) & np.isfinite(cov).all((1, 2))
    tables = {}
    masks = {"all": np.ones(len(win), bool)}
    if name == "TP179-back":
        primary = lane.read(week / "cards/TP179-fit/result.json")
        if primary["pins"] != pins:
            raise ValueError("TP179 parent bindings differ")
        tables["all"] = primary["tables"]["all"]
        masks = {"learn": learn == 1, "other": learn == 0}
    for label, mask in masks.items():
        check()
        ok = mask & complete & np.isfinite(finish).all(1)
        panel = tables[label] = {
            "eligible": int(ok.sum()),
            "scheduled": int(mask.sum()),
            "ties": int((mask & ~np.isfinite(win)).sum()),
            "direct": contrast(finish, back, win, mask & complete),
        }
        if not ok.any():
            panel["decision"] = "descriptive"
            continue
        rate = float(finish[ok].mean())
        rare = min(rate, 1 - rate)
        cell = "0.05" if rare <= 0.075 else "0.10"
        calibrated = rates[cell]["logOddsMargin"]
        m = max(0.187, calibrated)
        inverse = rate > 0.5
        field = "unfinished" if inverse else "finished"
        panel.update(finishedShare=rate, field=field, calibrated=calibrated, applied=m)
        # op_votes fits each mark with its own complete cases. Only the joint
        # description requires that both marks be present on both sides.
        marks = np.stack([1 - finish if inverse else finish, back], axis=2)
        dest = week / "cards" / name / (label + ".json")
        if not dest.exists():
            result = op.run(
                win[mask],
                marks[mask, 0],
                marks[mask, 1],
                cov[mask, 0],
                cov[mask, 1],
                None,
                lengths[mask, 0],
                lengths[mask, 1],
                m=m,
                names=[field, "asks_back", *COVARIATES],
            )
            lane.write(dest, {"pins": pins, "result": result})
        saved = lane.read(dest)
        if saved["pins"] != pins:
            raise ValueError("Changed panel checkpoint")
        result = saved["result"]
        rule = op.verdict(result, field, "wins_less" if inverse else "wins_more", m)
        beta = rule.get("beta")
        signed = -beta if inverse and beta is not None else beta
        decision = classify(rule["verdict"], signed, calibrated)
        panel.update(
            result=result,
            rule=rule,
            finishedBeta=signed,
            decision=decision if rare >= 0.025 and label == "all" else "descriptive",
        )
        check()
    return {
        "unit": name,
        "pins": pins,
        "tables": tables,
        "battles": len(win),
        "voted": int(np.isfinite(win).sum()),
        "promptMissing": int(np.isnan(learn).sum()),
        "registeredMargin": 0.187,
        "gateBasis": "First draw only. New reader agreement unavailable.",
        "limit": "Warmth omitted after its pilot miss. Only the all-battles finish contrast is primary.",
    }


def measure(week, name, check):
    from w39_cpu import guarded_child

    dest = week / "cards" / name / "operator-result.json"
    if not dest.exists() and guarded_child(
        [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check
    ):
        raise RuntimeError("Second Arena fit stopped before its checkpoint")
    data = lane.read(dest)
    if data["unit"] != name or data["pins"]["Q90"] != lane.pin(
        week / "jobs/Q90/done.json"
    ):
        raise ValueError("Second Arena receipt differs")
    return data


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    week, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(week)
    lane.write(
        week / "cards" / name / "operator-result.json",
        fit(week, name, lambda: check(week, Path(os.environ["W39_BLOCK_DIR"]))),
    )
