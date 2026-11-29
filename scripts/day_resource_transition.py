"""Advance an independent CPU card after an exactly verified resource stop."""

from pathlib import Path

from day_cpu_cards import PREVIOUS
from word_table_lane import pin, read, write


def resource_stop(day, card, plan):
    area = day / (card + "-a")
    ctl = day / (card + "-admission")
    if not (area / "exit-verification.json").is_file() or not (ctl / "stopped.json").is_file():
        return None
    reason = read(area / "failed.json")["reason"]
    if not reason.startswith("Resource gate:"):
        return None
    owner = read(area / "owner.json")
    proof = read(area / "exit-verification.json")
    if (
        pin(day / (card + "-plan.json")) != plan
        or read(ctl / "armed.json")["plan"] != plan
        or owner["card"] != "ToMpathy-" + card
        or Path(owner["output"]).resolve() != area.resolve()
        or owner["native"] != read(area / "released.json")["native"]
        or not all(proof.get(k) is True for k in ("nativeExited", "releaseMatches", "localLeaseAbsent", "sharedLeaseAbsent"))
        or (area / "complete.json").exists()
        or (ctl / "complete.json").exists()
    ):
        raise ValueError("Resource stop identity, release or registration differs")
    return {k: pin(area / k) for k in ("owner.json", "failed.json", "released.json", "exit-verification.json")}


def ready_after_stop(day, card, cfg, observing):
    previous = PREVIOUS[card]
    stop = resource_stop(day, previous, cfg["predecessorPlan"])
    if card == "TP84-mark-rosters-late":
        return stop is not None and stop == cfg["releasedPredecessor"]
    if card == "TP84-marks-late" and stop:
        if observing:
            write(day / (card + "-admission/skipped.json"), {"rosterStop": stop, "rosterPlan": cfg["predecessorPlan"]})
        raise RuntimeError("Required TP84 roster is unavailable after its verified resource stop")
    if card != "TP77-event-ratings-late":
        return False
    if stop:
        return True
    ctl = day / (previous + "-admission")
    if not (ctl / "skipped.json").exists() or not (ctl / "stopped.json").exists():
        return False
    prior_plan = day / (previous + "-plan.json")
    roster_plan = read(prior_plan)["predecessorPlan"]
    roster_stop = resource_stop(day, PREVIOUS[previous], roster_plan)
    return (
        roster_stop is not None
        and pin(prior_plan) == cfg["predecessorPlan"]
        and read(ctl / "armed.json")["plan"] == cfg["predecessorPlan"]
        and not (day / (previous + "-a")).exists()
        and read(ctl / "skipped.json") == {"rosterStop": roster_stop, "rosterPlan": roster_plan}
    )
