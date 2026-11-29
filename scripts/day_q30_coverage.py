"""File aggregate Q30 coverage from the Spark listener's verified terminal return."""

import math
from pathlib import Path

from day_archive_audit import REG
from rapid_head_check import bound, read
from rapid_land import PUBLIC, put

PLAN = "2327a7f8bdc5e1006831ce860b0870aa90e4b5e9a1f71a1191df827dd822fc36"


def aggregate(plan, audit):
    q = plan["q30"]
    r = audit["release"]
    if (
        q != audit["owner"]
        or q != r["owner"]
        or q["registration"] != REG
        or audit["job"] != "Q30"
        or audit["sourceArchivePin"] != plan["storyPin"]
        or r["exitCode"] != 0
        or not all(
            r.get(k) is True
            for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
        )
        or (
            audit["stories"],
            audit["sentences"],
            audit["writers"],
            audit["coverage"]["rows"],
        )
        != (2779, 49395, 2662, 49395)
        or not isinstance(audit["files"], int)
        or audit["files"] < 3
    ):
        raise ValueError("Wrong Q30 completion, release or roster")
    arms = {}
    for key, n in (("loss", 2779), ("sentence", 49395)):
        arm = audit["readerArms"][key]
        if (
            arm["rows"] != n
            or type(arm["valid"]) is not int
            or not 0 <= arm["valid"] <= n
            or not math.isfinite(arm["seconds"])
            or arm["seconds"] <= 0
        ):
            raise ValueError("Unexpected reader-arm coverage")
        arms[key] = {
            k: arm[k] for k in ("rows", "valid", "inputPin", "protocolPin", "seconds")
        }
    frozen = audit["coverage"]
    first = frozen["first100"]
    pilot = audit["combinedFirst100"]
    if (
        (first["job"], first["arm"], first["rows"], first["total"])
        != ("Q30", "frozen", 100, frozen["rows"])
        or not all(
            math.isfinite(x) and x > 0
            for x in (
                frozen["seconds"],
                first["seconds"],
                first["projectedHours"],
                pilot["projectedHours"],
            )
        )
        or pilot["packetHours"] != 9.9
        or pilot["overThreeTimes"] is not (pilot["projectedHours"] > 29.7)
    ):
        raise ValueError("Unexpected frozen or combined pilot timing")
    return {
        "job": "Q30",
        "sourceReceiptPin": audit["sourceReceiptPin"],
        "sourceArchivePin": audit["sourceArchivePin"],
        "verifiedFiles": audit["files"],
        "stories": audit["stories"],
        "sentences": audit["sentences"],
        "writers": audit["writers"],
        "readerArms": arms,
        "frozenSentences": {
            "rows": frozen["rows"],
            "seconds": frozen["seconds"],
            "orderedPin": frozen["orderedPin"],
            "first100": {
                k: first[k] for k in ("rows", "total", "seconds", "projectedHours")
            },
        },
        "combinedFirst100": {
            k: pilot[k] for k in ("projectedHours", "packetHours", "overThreeTimes")
        },
        "source": "Hippocorpus V3, recalled stories only. File-specific licence unestablished. R48 aggregate reporting.",
        "limit": "Valid answers measure response format. Prediction, order and reader agreement each require their own comparisons.",
    }


if __name__ == "__main__":
    directory = Path(".local/day-20261128/after-Q30-filler")
    plan = read(bound(directory / "plan.json", PLAN))
    audit = read(directory / "q30-verified.json")
    output = PUBLIC / "readers-q30-recalled-coverage-2026-11.json"
    put(output, aggregate(plan, audit))
    print(output, audit["sourceReceiptPin"])
