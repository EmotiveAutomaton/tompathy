"""Compare two filed tables with calculations made without their statistical helpers."""

from pathlib import Path

from day_cpu import DAY, differences
from day_land_openness import decisions
from day_story_return import INDEPENDENT, STORY_PLANS, read, returned_files, sha
from rapid_land import PUBLIC, put


def directions(timing):
    def sign(v):
        if v["nearBar"]:
            return "unresolved"
        if v["interval"][0] > 0:
            return "positive"
        if v["interval"][1] < 0:
            return "negative"
        return "unresolved"
    return {k: {out: sign(v) for out, v in x["outputs"].items()} for k, x in timing.items()}


def main():
    transfer = read(DAY / (INDEPENDENT + "-transfer.json"))
    area = Path(transfer["mirror"])
    if not (
        transfer["nativeExited"] and transfer["cpuLeaseReacquired"]
        and transfer["owner"]["registration"] == STORY_PLANS[INDEPENDENT]
        and set(transfer["files"]) == returned_files(INDEPENDENT)
        and all(sha(area / k) == h for k, h in transfer["files"].items())
        and read(area / "complete.json") == {"sourceReceiptPin": transfer["sourceReceiptPin"]}
    ):
        raise ValueError("Unverified independent build")
    comparisons = {}
    for file, card, verdict in (("timing", "tp65-stories", directions), ("openness", "tp76-openness", decisions)):
        path = PUBLIC / ("readers-" + card + "-2026-11.json")
        original = read(path)
        measured = read(area / (file + ".json"))
        delta = differences(original["tables"], measured)
        same = verdict(original["tables"]) == verdict(measured)
        comparisons[card] = {
            "originalAggregatePin": sha(path), "originalReceiptPin": original["sourceReceiptPin"],
            "independentTablePin": sha(area / (file + ".json")), "differences": delta,
            "verdictsAgree": same,
        }
    record = {"sourceReceiptPin": transfer["sourceReceiptPin"], "registrationPin": STORY_PLANS[INDEPENDENT],
              "tolerance": 0.001, "tables": comparisons}
    if any(v["differences"] or not v["verdictsAgree"] for v in comparisons.values()):
        put(DAY / "TP65-76-independent-discrepancies.json", record)
        raise ValueError("Table disagreement. Preserve the private audit and reconcile before reporting.")
    target = PUBLIC / "readers-tp65-76-independent-2026-11.json"
    put(target, record)
    print(sha(target), comparisons)


if __name__ == "__main__":
    main()
